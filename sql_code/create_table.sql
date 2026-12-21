--DROP TABLE IF EXISTS
--    sales_receipts,
--    stock_movements,
--    order_items,
--    orders,
--    inventory,
--    products,
--    warehouses,
--    users
--CASCADE;

-- 1. Tabel users
CREATE TABLE users (
    user_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    password VARCHAR(255) not null, 
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(40),
    role VARCHAR(25) NOT NULL CHECK (role IN ('customer', 'admin', 'seller', 'supplier')),
    address TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2. Tabel warehouses
CREATE TABLE warehouses (
    warehouse_id VARCHAR(20) PRIMARY KEY,
    supplier_id VARCHAR(20) NOT NULL,
    warehouse_name VARCHAR(40) NOT NULL,
    address TEXT NOT NULL,
    phone VARCHAR(40) UNIQUE NOT NULL,
    capacity NUMERIC(12, 2),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_warehouse_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- 3. Tabel products
CREATE TABLE products (
    product_id VARCHAR(20) PRIMARY KEY
        CHECK (product_id ~ '^PR[0-9]{3,}$'),
    supplier_id VARCHAR(20) NOT NULL,
    sku VARCHAR(60) UNIQUE NOT NULL,
    product_name VARCHAR(150) NOT NULL,
    category_type VARCHAR(30) NOT NULL
        CHECK (category_type IN ('bahan_mentah', 'bahan_jadi', 'lainnya')),
    unit VARCHAR(20) NOT NULL,
    unit_price FLOAT() NOT NULL CHECK (unit_price >= 0),
    critical_stock_threshold NUMERIC(12,2) NOT NULL DEFAULT 0
        CHECK (critical_stock_threshold >= 0),
    expiry_date DATE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_products_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- 4. Tabel inventory
CREATE TABLE inventory (
    inventory_id VARCHAR(20) PRIMARY KEY,
    product_id VARCHAR(20) NOT NULL,
    warehouse_id VARCHAR(20) NOT NULL,
    stock_quantity NUMERIC(12,2) NOT NULL DEFAULT 0
        CHECK (stock_quantity >= 0),
    batch_code VARCHAR(60),
    expiry_date DATE,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (product_id, warehouse_id, batch_code),

    CONSTRAINT fk_inventory_product
        FOREIGN KEY (product_id)
        REFERENCES products(product_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_inventory_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES warehouses(warehouse_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- 5. Tabel orders
CREATE TABLE orders (
    order_id VARCHAR(20) PRIMARY KEY
        CHECK (order_id ~ '^OR[0-9]{3,}$'),
    order_code VARCHAR(60) UNIQUE NOT NULL,
    customer_id VARCHAR(20) NOT NULL,
    supplier_id VARCHAR(20) NOT NULL,
    subtotal_amount NUMERIC(12,2) NOT NULL DEFAULT 0
        CHECK (subtotal_amount >= 0),
    discount_amount NUMERIC(12,2) NOT NULL DEFAULT 0
        CHECK (discount_amount >= 0),
    total_amount NUMERIC(12,2) NOT NULL DEFAULT 0
        CHECK (total_amount >= 0),
    status VARCHAR(20) NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'confirmed', 'completed', 'cancelled')),
    ordered_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_orders_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES users(user_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- 6. Tabel order_items
CREATE TABLE order_items (
    order_item_id VARCHAR(20) PRIMARY KEY,
    order_id VARCHAR(20) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    warehouse_id VARCHAR(20) NOT NULL,
    quantity NUMERIC(12,2) NOT NULL CHECK (quantity > 0),
    unit_price_snapshot NUMERIC(12,2) NOT NULL CHECK (unit_price_snapshot >= 0),
    line_total NUMERIC(12,2) NOT NULL CHECK (line_total >= 0),

    CONSTRAINT fk_order_items_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_order_items_product
        FOREIGN KEY (product_id)
        REFERENCES products(product_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_order_items_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES warehouses(warehouse_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- 7. Tabel stock_movements
CREATE TABLE stock_movements (
    movement_id VARCHAR(20) PRIMARY KEY,
    product_id VARCHAR(20) NOT NULL,
    warehouse_id VARCHAR(20) NOT NULL,
    order_id VARCHAR(20),
    movement_type VARCHAR(25) NOT NULL
        CHECK (movement_type IN ('in_restock', 'out_sale', 'adjustment', 'expired_waste')),
    quantity_change NUMERIC(12,2) NOT NULL,
    balance_after NUMERIC(12,2) NOT NULL CHECK (balance_after >= 0),
    notes TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_stock_movements_product
        FOREIGN KEY (product_id)
        REFERENCES products(product_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_stock_movements_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES warehouses(warehouse_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_stock_movements_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- 8. Tabel sales_receipts
CREATE TABLE sales_receipts (
    receipt_id VARCHAR(20) PRIMARY KEY,
    order_id VARCHAR(20) UNIQUE NOT NULL,
    receipt_number VARCHAR(60) UNIQUE NOT NULL,
    receipt_content TEXT NOT NULL,
    issued_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sales_receipts_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- Saldo Customer
ALTER TABLE users
ADD COLUMN IF NOT EXISTS saldo NUMERIC(12, 2) NOT NULL DEFAULT 0;

-- Alamat pengiriman pada transaksi
ALTER TABLE orders
ADD COLUMN IF NOT EXISTS shipping_address TEXT NOT NULL DEFAULT '';

-- Kunci agar checkout yang terkirim ulang tidak membuat pesanan ganda
ALTER TABLE orders
ADD COLUMN IF NOT EXISTS idempotency_key VARCHAR(64);

CREATE UNIQUE INDEX IF NOT EXISTS uq_orders_customer_idempotency
ON orders (customer_id, idempotency_key)
WHERE idempotency_key IS NOT NULL;

-- 9. Tabel saldo_transactions (riwayat mutasi saldo customer/user)
CREATE TABLE IF NOT EXISTS saldo_transactions (
    transaction_id VARCHAR(30) PRIMARY KEY,
    user_id VARCHAR(20) NOT NULL,
    order_id VARCHAR(20),
    tipe VARCHAR(20) NOT NULL CHECK (tipe IN ('topup', 'payment', 'refund', 'adjustment')),
    jumlah NUMERIC(12, 2) NOT NULL CHECK (jumlah > 0),
    saldo_sebelum NUMERIC(12, 2) NOT NULL CHECK (saldo_sebelum >= 0),
    saldo_sesudah NUMERIC(12, 2) NOT NULL CHECK (saldo_sesudah >= 0),
    keterangan TEXT DEFAULT '',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_saldo_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_saldo_order
        FOREIGN KEY (order_id)
        REFERENCES orders(order_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);
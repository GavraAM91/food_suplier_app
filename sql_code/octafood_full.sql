-- =====================================================================
-- OCTA FOOD - CONSOLIDATED SCHEMA + DATA (final, no conflicts)
-- Generated 2026-12-22
-- =====================================================================

BEGIN;

-- ---------------------------------------------------------------------
-- 1. Tabel users
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.users (
    user_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    password VARCHAR(255),
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(40),
    role VARCHAR(25) NOT NULL CHECK (role IN ('customer', 'admin', 'seller', 'supplier')),
    address TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    saldo NUMERIC(12, 2) NOT NULL DEFAULT 0
);

-- ---------------------------------------------------------------------
-- 2. Tabel warehouses
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.warehouses (
    warehouse_id VARCHAR(20) PRIMARY KEY,
    supplier_id VARCHAR(20) NOT NULL,
    warehouse_name VARCHAR(40) NOT NULL,
    address TEXT NOT NULL,
    phone VARCHAR(40) UNIQUE NOT NULL,
    capacity NUMERIC(12, 2),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_warehouse_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES public.users(user_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- ---------------------------------------------------------------------
-- 3. Tabel products (unit_price -> NUMERIC(12,2), bukan FLOAT)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.products (
    product_id VARCHAR(20) PRIMARY KEY
        CHECK (product_id ~ '^PR[0-9]{3,}$'),
    supplier_id VARCHAR(20) NOT NULL,
    sku VARCHAR(60) UNIQUE NOT NULL,
    product_name VARCHAR(150) NOT NULL,
    category_type VARCHAR(30) NOT NULL
        CHECK (category_type IN ('bahan_mentah', 'bahan_jadi', 'lainnya')),
    unit VARCHAR(20) NOT NULL,
    unit_price NUMERIC(12, 2) NOT NULL CHECK (unit_price >= 0),
    critical_stock_threshold NUMERIC(12,2) NOT NULL DEFAULT 0
        CHECK (critical_stock_threshold >= 0),
    expiry_date DATE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_products_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES public.users(user_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- ---------------------------------------------------------------------
-- 4. Tabel inventory
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.inventory (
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
        REFERENCES public.products(product_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_inventory_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES public.warehouses(warehouse_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ---------------------------------------------------------------------
-- 5. Tabel orders (sudah termasuk shipping_address & idempotency_key)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.orders (
    order_id VARCHAR(20) PRIMARY KEY
        CHECK (order_id ~ '^OR[0-9A-Za-z]{3,}$'),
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
    shipping_address TEXT NOT NULL DEFAULT '',
    idempotency_key VARCHAR(64),

    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES public.users(user_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_orders_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES public.users(user_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_orders_customer_idempotency
    ON public.orders (customer_id, idempotency_key)
    WHERE idempotency_key IS NOT NULL;

-- ---------------------------------------------------------------------
-- 6. Tabel order_items
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.order_items (
    order_item_id VARCHAR(20) PRIMARY KEY,
    order_id VARCHAR(20) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    warehouse_id VARCHAR(20) NOT NULL,
    quantity NUMERIC(12,2) NOT NULL CHECK (quantity > 0),
    unit_price_snapshot NUMERIC(12,2) NOT NULL CHECK (unit_price_snapshot >= 0),
    line_total NUMERIC(12,2) NOT NULL CHECK (line_total >= 0),

    CONSTRAINT fk_order_items_order
        FOREIGN KEY (order_id)
        REFERENCES public.orders(order_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_order_items_product
        FOREIGN KEY (product_id)
        REFERENCES public.products(product_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_order_items_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES public.warehouses(warehouse_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- ---------------------------------------------------------------------
-- 7. Tabel stock_movements
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.stock_movements (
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
        REFERENCES public.products(product_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_stock_movements_warehouse
        FOREIGN KEY (warehouse_id)
        REFERENCES public.warehouses(warehouse_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_stock_movements_order
        FOREIGN KEY (order_id)
        REFERENCES public.orders(order_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- ---------------------------------------------------------------------
-- 8. Tabel sales_receipts
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.sales_receipts (
    receipt_id VARCHAR(20) PRIMARY KEY,
    order_id VARCHAR(20) UNIQUE NOT NULL,
    receipt_number VARCHAR(60) UNIQUE NOT NULL,
    receipt_content TEXT NOT NULL,
    issued_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sales_receipts_order
        FOREIGN KEY (order_id)
        REFERENCES public.orders(order_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ---------------------------------------------------------------------
-- 9. Tabel saldo_transactions
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.saldo_transactions (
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
        REFERENCES public.users(user_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_saldo_order
        FOREIGN KEY (order_id)
        REFERENCES public.orders(order_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- =====================================================================
-- DATA
-- =====================================================================

-- ---------------------------------------------------------------------
-- users
-- ---------------------------------------------------------------------
INSERT INTO public.users (user_id,name,email,phone,role,address,created_at,password,saldo) VALUES
	 ('US001','CV Mitra Pangan Nusantara','supplier1@octafood.id','081234560001','supplier','Jl. Ketintang Baru No. 12, Surabaya','2026-11-30 01:36:30.110636',NULL,0.00),
	 ('US002','UD Segar Abadi Distribusi','seller1@octafood.id','081234560002','seller','Jl. Margomulyo Permai Blok C-4, Surabaya','2026-11-30 01:36:30.110636',NULL,0.00),
	 ('US003','Admin Sistem Octa Food','admin@octafood.id','081234560003','admin','Kantor Operasional Surabaya','2026-11-30 01:36:30.110636',NULL,0.00),
	 ('SUP001','CV Sumber Makan','cs@sumberpangan.com','08111112222222','supplier','Gresik','2026-12-22 05:35:37.241251','supplier123',0.00),
	 ('US010','okta','okta@octa.food','085791234568','seller','Jl. Wonokromo No. 88, Surabaya','2026-12-22 06:41:53.069613','okta123',0.00),
	 ('US004','Warung Makan Bu Tini','customer1@octafood.id','081234560004','customer','Jl. Gayungsari Barat No. 18, Surabaya','2026-11-30 01:36:30.110636',NULL,2000000.00),
	 ('US005','Kedai Kopi & Roti Sinar','customer2@octafood.id','081234560005','customer','Jl. Dharmawangsa No. 45, Surabaya','2026-11-30 01:36:30.110636',NULL,2000000.00),
	 ('USR001','Leo','LeoSukaBapak@gmail.com','081234567891','customer','Jalan Pagesangan no.1','2026-12-22 05:35:37.793342','$2b$12$sxzg6JaAaUQD4QC7GbJpqeVe9dIcBLhbqftLpkvNAmCR7yogFOdZe',2000000.00),
	 ('US009','dika','dika@octa.food','081234567890','customer','Jl. Ketintang Baru No. 14, Surabaya','2026-12-22 06:41:53.069613','dika123',1864000.00)
ON CONFLICT (user_id) DO NOTHING;

-- ---------------------------------------------------------------------
-- warehouses
-- ---------------------------------------------------------------------
INSERT INTO public.warehouses (warehouse_id,supplier_id,warehouse_name,address,phone,capacity,created_at) VALUES
	 ('WH001','US001','Gudang Kering Utama','Jl. Ketintang Baru No. 12, Surabaya','085100010001',5000.00,'2026-11-30 01:36:30.131131'),
	 ('WH002','US001','Cold Storage Segar','Jl. Margomulyo Permai Blok C-4, Surabaya','085100010002',1500.00,'2026-11-30 01:36:30.131131'),
	 ('WH003','US002','Gudang Bahan Jadi','Jl. Rungkut Industri No. 9, Surabaya','085100010003',2500.00,'2026-11-30 01:36:30.131131'),
	 ('G0001','SUP001','Gudang Pusat','Surabaya','081234567890',NULL,'2026-12-22 05:35:37.334645')
ON CONFLICT (warehouse_id) DO NOTHING;

-- ---------------------------------------------------------------------
-- products
-- ---------------------------------------------------------------------
INSERT INTO public.products (product_id,supplier_id,sku,product_name,category_type,unit,unit_price,critical_stock_threshold,expiry_date,created_at) VALUES
	 ('PR001','US001','SKU-BRS-001','Beras Medium 5kg','bahan_mentah','pack',68000.00,15.00,'2027-05-15','2026-11-30 01:36:30.153393'),
	 ('PR002','US001','SKU-AYM-002','Daging Ayam Fillet Segar','bahan_mentah','kg',39000.00,12.00,'2026-12-03','2026-11-30 01:36:30.153393'),
	 ('PR003','US001','SKU-TEL-003','Telur Ayam Negeri','bahan_mentah','kg',28000.00,20.00,'2026-12-07','2026-11-30 01:36:30.153393'),
	 ('PR004','US002','SKU-RMW-004','Bumbu Dasar Kuning Kemasan','bahan_jadi','pack',22000.00,10.00,'2027-02-20','2026-11-30 01:36:30.153393'),
	 ('PR005','US002','SKU-KMS-005','Karton Kemasan Food Grade','lainnya','pack',15000.00,25.00,NULL,'2026-11-30 01:36:30.153393')
ON CONFLICT (product_id) DO NOTHING;

-- ---------------------------------------------------------------------
-- inventory
-- ---------------------------------------------------------------------
INSERT INTO public.inventory (inventory_id,product_id,warehouse_id,stock_quantity,batch_code,expiry_date,updated_at) VALUES
	 ('IV001','PR001','WH001',8.00,'BATCH-BRS-2611A','2027-05-15','2026-12-22 09:56:20.754229'),
	 ('IV002','PR002','WH002',24.00,'BATCH-AYM-2611B','2026-12-03','2026-11-30 01:36:30.178666'),
	 ('IV003','PR003','WH002',8.00,'BATCH-TEL-2611C','2026-12-07','2026-11-30 01:36:30.178666'),
	 ('IV004','PR004','WH003',35.00,'BATCH-RMW-2611D','2027-02-20','2026-11-30 01:36:30.178666'),
	 ('IV005','PR005','WH001',18.00,'BATCH-KMS-2611E',NULL,'2026-11-30 01:36:30.178666')
ON CONFLICT (inventory_id) DO NOTHING;

-- ---------------------------------------------------------------------
-- orders
-- ---------------------------------------------------------------------
INSERT INTO public.orders (order_id,order_code,customer_id,supplier_id,subtotal_amount,discount_amount,total_amount,status,ordered_at,shipping_address,idempotency_key) VALUES
	 ('OR001','ORD-20261128-001','US004','US001',175000.00,5000.00,170000.00,'completed','2026-11-28 09:15:00','Jl. Gayungsari Barat No. 18, Surabaya',NULL),
	 ('OR002','ORD-20261129-001','US005','US002',110000.00,0.00,110000.00,'completed','2026-11-29 11:30:00','Jl. Dharmawangsa No. 45, Surabaya',NULL),
	 ('OR003','ORD-20261129-002','US004','US001',117000.00,0.00,117000.00,'confirmed','2026-11-29 14:45:00','Jl. Gayungsari Barat No. 18, Surabaya',NULL),
	 ('OR2604182820403111','OCTA-45F7261720DC','US009','US001',136000.00,0.00,136000.00,'pending','2026-12-22 09:56:20.754229','Jl. Ketintang Baru No. 14, Surabaya','45f7261720dc48fcbcbd1077a34cdd87')
ON CONFLICT (order_id) DO NOTHING;

-- ---------------------------------------------------------------------
-- order_items
-- ---------------------------------------------------------------------
INSERT INTO public.order_items (order_item_id,order_id,product_id,warehouse_id,quantity,unit_price_snapshot,line_total) VALUES
	 ('OI001','OR001','PR001','WH001',2.00,68000.00,136000.00),
	 ('OI002','OR001','PR002','WH002',1.00,39000.00,39000.00),
	 ('OI003','OR002','PR004','WH003',5.00,22000.00,110000.00),
	 ('OI004','OR003','PR002','WH002',3.00,39000.00,117000.00),
	 ('OI-59B3F7992D854F4E','OR2604182820403111','PR001','WH001',2.00,68000.00,136000.00)
ON CONFLICT (order_item_id) DO NOTHING;

-- ---------------------------------------------------------------------
-- stock_movements
-- ---------------------------------------------------------------------
INSERT INTO public.stock_movements (movement_id,product_id,warehouse_id,order_id,movement_type,quantity_change,balance_after,notes,created_at) VALUES
	 ('SM001','PR001','WH001',NULL,'in_restock',12.00,12.00,'Restok awal beras ke WH001','2026-11-27 08:00:00'),
	 ('SM002','PR001','WH001','OR001','out_sale',-2.00,10.00,'Pengurangan stok dari pesanan OR001','2026-11-28 09:15:00'),
	 ('SM003','PR002','WH002',NULL,'in_restock',28.00,28.00,'Restok awal ayam fillet ke WH002','2026-11-27 08:30:00'),
	 ('SM004','PR002','WH002','OR001','out_sale',-1.00,27.00,'Pengurangan stok dari pesanan OR001','2026-11-28 09:15:00'),
	 ('SM005','PR002','WH002','OR003','out_sale',-3.00,24.00,'Pengurangan stok dari pesanan OR003','2026-11-29 14:45:00'),
	 ('SM006','PR004','WH003','OR002','out_sale',-5.00,35.00,'Pengurangan stok dari pesanan OR002','2026-11-29 11:30:00'),
	 ('MV-C83BCE95114542E0','PR001','WH001','OR2604182820403111','out_sale',-2.00,8.00,'Penjualan pesanan OR2604182820403111','2026-12-22 09:56:20.754229')
ON CONFLICT (movement_id) DO NOTHING;

-- ---------------------------------------------------------------------
-- sales_receipts
-- ---------------------------------------------------------------------
INSERT INTO public.sales_receipts (receipt_id,order_id,receipt_number,receipt_content,issued_at) VALUES
	 ('SR001','OR001','RCP-20261128-001','=== OCTA FOOD ===
No. Pesanan : ORD-20261128-001
Pelanggan  : Warung Makan Bu Tini (US004)
- Beras Medium 5kg x2 @68000 = 136000
- Daging Ayam Fillet Segar x1 @39000 = 39000
Diskon     : Rp5.000
Total Bayar: Rp170.000
Status     : completed','2026-11-28 09:16:00'),
	 ('SR002','OR002','RCP-20261129-001','=== OCTA FOOD ===
No. Pesanan : ORD-20261129-001
Pelanggan  : Kedai Kopi & Roti Sinar (US005)
- Bumbu Dasar Kuning Kemasan x5 @22000 = 110000
Diskon     : Rp0
Total Bayar: Rp110.000
Status     : completed','2026-11-29 11:31:00')
ON CONFLICT (receipt_id) DO NOTHING;

-- ---------------------------------------------------------------------
-- saldo_transactions
-- ---------------------------------------------------------------------
INSERT INTO public.saldo_transactions (transaction_id,user_id,order_id,tipe,jumlah,saldo_sebelum,saldo_sesudah,keterangan,created_at) VALUES
	 ('SLD-DUMMY001','US004',NULL,'topup',2500000.00,0.00,2500000.00,'Top-up saldo awal Warung Makan Bu Tini','2026-12-22 05:25:56.918231'),
	 ('SLD-DUMMY002','US004',NULL,'payment',500000.00,2500000.00,2000000.00,'Pembayaran pesanan bahan makanan','2026-12-22 05:25:56.918231'),
	 ('SLD-DUMMY003','US005',NULL,'topup',1500000.00,0.00,1500000.00,'Top-up saldo awal Kedai Kopi & Roti Sinar','2026-12-22 05:25:56.918231'),
	 ('SLD-DUMMY004','US009',NULL,'topup',2500000.00,0.00,2500000.00,'Top-up saldo awal dika','2026-12-22 05:25:56.918'),
	 ('SLD-E7E4689D89','US009','OR2604182820403111','payment',136000.00,2000000.00,1864000.00,'Pembayaran pesanan OCTA-45F7261720DC','2026-12-22 09:56:20.754229')
ON CONFLICT (transaction_id) DO NOTHING;

COMMIT;

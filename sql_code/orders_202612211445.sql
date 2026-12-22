CREATE TABLE IF NOT EXISTS public.orders (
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
    shipping_address TEXT NOT NULL DEFAULT '',
    idempotency_key VARCHAR(64),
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

CREATE UNIQUE INDEX IF NOT EXISTS ux_orders_customer_idempotency
ON public.orders (customer_id, idempotency_key)
WHERE idempotency_key IS NOT NULL;

INSERT INTO public.orders (order_id,order_code,customer_id,supplier_id,subtotal_amount,discount_amount,total_amount,status,ordered_at) VALUES
	 ('OR001','ORD-20261128-001','US004','US001',175000.00,5000.00,170000.00,'completed','2026-11-28 09:15:00'),
	 ('OR002','ORD-20261129-001','US005','US002',110000.00,0.00,110000.00,'completed','2026-11-29 11:30:00'),
	 ('OR003','ORD-20261129-002','US004','US001',117000.00,0.00,117000.00,'confirmed','2026-11-29 14:45:00');

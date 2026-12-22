-- Tambahkan kolom shipping_address dan idempotency_key pada tabel orders
ALTER TABLE public.orders
    ADD COLUMN IF NOT EXISTS shipping_address TEXT NOT NULL DEFAULT '';

ALTER TABLE public.orders
    ADD COLUMN IF NOT EXISTS idempotency_key VARCHAR(64);

CREATE UNIQUE INDEX IF NOT EXISTS ux_orders_customer_idempotency
    ON public.orders (customer_id, idempotency_key)
    WHERE idempotency_key IS NOT NULL;

-- Isi data shipping_address untuk record lama/dummy dari alamat customer di tabel users
UPDATE public.orders o
SET shipping_address = COALESCE(NULLIF(TRIM(u.address), ''), 'Alamat belum diisi')
FROM public.users u
WHERE o.customer_id = u.user_id
  AND (o.shipping_address IS NULL OR TRIM(o.shipping_address) = '');

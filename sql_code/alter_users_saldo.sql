-- Tambahkan kolom saldo pada tabel users
ALTER TABLE public.users
    ADD COLUMN IF NOT EXISTS saldo NUMERIC(12, 2) NOT NULL DEFAULT 0;

-- Pastikan tabel saldo_transactions tersedia
CREATE TABLE IF NOT EXISTS public.saldo_transactions (
    transaction_id VARCHAR(30) PRIMARY KEY,
    user_id VARCHAR(20) NOT NULL,
    order_id VARCHAR(20),
    tipe VARCHAR(20) NOT NULL CHECK (tipe IN ('topup', 'payment', 'refund')),
    jumlah NUMERIC(12, 2) NOT NULL CHECK (jumlah > 0),
    saldo_sebelum NUMERIC(12, 2) NOT NULL CHECK (saldo_sebelum >= 0),
    saldo_sesudah NUMERIC(12, 2) NOT NULL CHECK (saldo_sesudah >= 0),
    keterangan TEXT DEFAULT '',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_saldo_user
        FOREIGN KEY (user_id)
        REFERENCES public.users(user_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    CONSTRAINT fk_saldo_order
        FOREIGN KEY (order_id)
        REFERENCES public.orders(order_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- Beri saldo awal untuk customer dummy yang saldonya masih 0 agar siap uji transaksi
UPDATE public.users
SET saldo = 2000000.00
WHERE role = 'customer'
  AND (saldo IS NULL OR saldo = 0);

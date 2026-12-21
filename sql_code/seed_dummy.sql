-- Dummy data awal untuk users (supplier & customer) + saldo + riwayat mutasi saldo

INSERT INTO users (user_id, name, password, email, phone, role, address, saldo)
VALUES
    ('US001', 'Supplier Utama', 'supplier123', 'supplier.us001@octafood.local', '081234567890', 'supplier', 'Surabaya', 0),
    ('CU001', 'Budi Santoso', 'customer123', 'budi.cu001@octafood.local', '081298765432', 'customer', 'Jl. Ketintang No. 12, Surabaya', 2000000)
ON CONFLICT (user_id) DO UPDATE
SET saldo = GREATEST(users.saldo, EXCLUDED.saldo);

INSERT INTO warehouses (warehouse_id, supplier_id, warehouse_name, address, phone, capacity)
VALUES
    ('G0001', 'US001', 'Gudang Pusat Surabaya', 'Surabaya', '081234567890', 10000)
ON CONFLICT (warehouse_id) DO NOTHING;

INSERT INTO saldo_transactions (
    transaction_id, user_id, order_id, tipe, jumlah,
    saldo_sebelum, saldo_sesudah, keterangan
)
VALUES
    ('SLD-DUMMY001', 'CU001', NULL, 'topup', 2500000, 0, 2500000, 'Top-up saldo awal'),
    ('SLD-DUMMY002', 'CU001', NULL, 'payment', 500000, 2500000, 2000000, 'Pembayaran pesanan bahan makanan')
ON CONFLICT (transaction_id) DO NOTHING;

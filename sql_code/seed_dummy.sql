-- Dummy saldo & riwayat mutasi saldo disesuaikan dengan data users (US001..US005)

INSERT INTO public.users (user_id, name, email, phone, "role", address, created_at, "password", saldo)
VALUES
    ('US001', 'CV Mitra Pangan Nusantara', 'supplier1@octafood.id', '081234560001', 'supplier', 'Jl. Ketintang Baru No. 12, Surabaya', '2026-11-30 01:36:30.110636', NULL, 0),
    ('US002', 'UD Segar Abadi Distribusi', 'seller1@octafood.id', '081234560002', 'seller', 'Jl. Margomulyo Permai Blok C-4, Surabaya', '2026-11-30 01:36:30.110636', NULL, 0),
    ('US003', 'Admin Sistem Octa Food', 'admin@octafood.id', '081234560003', 'admin', 'Kantor Operasional Surabaya', '2026-11-30 01:36:30.110636', NULL, 0),
    ('US004', 'Warung Makan Bu Tini', 'customer1@octafood.id', '081234560004', 'customer', 'Jl. Gayungsari Barat No. 18, Surabaya', '2026-11-30 01:36:30.110636', NULL, 2000000),
    ('US005', 'Kedai Kopi & Roti Sinar', 'customer2@octafood.id', '081234560005', 'customer', 'Jl. Dharmawangsa No. 45, Surabaya', '2026-11-30 01:36:30.110636', NULL, 1500000)
ON CONFLICT (user_id) DO UPDATE
SET saldo = GREATEST(public.users.saldo, EXCLUDED.saldo);

INSERT INTO public.saldo_transactions (
    transaction_id, user_id, order_id, tipe, jumlah,
    saldo_sebelum, saldo_sesudah, keterangan
)
VALUES
    ('SLD-DUMMY001', 'US004', NULL, 'topup', 2500000, 0, 2500000, 'Top-up saldo awal Warung Makan Bu Tini'),
    ('SLD-DUMMY002', 'US004', NULL, 'payment', 500000, 2500000, 2000000, 'Pembayaran pesanan bahan makanan'),
    ('SLD-DUMMY003', 'US005', NULL, 'topup', 1500000, 0, 1500000, 'Top-up saldo awal Kedai Kopi & Roti Sinar')
ON CONFLICT (transaction_id) DO NOTHING;

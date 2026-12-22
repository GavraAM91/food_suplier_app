INSERT INTO public.orders (order_id,order_code,customer_id,supplier_id,subtotal_amount,discount_amount,total_amount,status,ordered_at,shipping_address,idempotency_key) VALUES
	 ('OR001','ORD-20261128-001','US004','US001',175000.00,5000.00,170000.00,'completed','2026-11-28 09:15:00','Jl. Gayungsari Barat No. 18, Surabaya',NULL),
	 ('OR002','ORD-20261129-001','US005','US002',110000.00,0.00,110000.00,'completed','2026-11-29 11:30:00','Jl. Dharmawangsa No. 45, Surabaya',NULL),
	 ('OR003','ORD-20261129-002','US004','US001',117000.00,0.00,117000.00,'confirmed','2026-11-29 14:45:00','Jl. Gayungsari Barat No. 18, Surabaya',NULL),
	 ('OR2604182820403111','OCTA-45F7261720DC','US009','US001',136000.00,0.00,136000.00,'pending','2026-12-22 09:56:20.754229','Jl. Ketintang Baru No. 14, Surabaya','45f7261720dc48fcbcbd1077a34cdd87');

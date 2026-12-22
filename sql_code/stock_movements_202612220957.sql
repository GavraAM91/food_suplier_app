INSERT INTO public.stock_movements (movement_id,product_id,warehouse_id,order_id,movement_type,quantity_change,balance_after,notes,created_at) VALUES
	 ('SM001','PR001','WH001',NULL,'in_restock',12.00,12.00,'Restok awal beras ke WH001','2026-11-27 08:00:00'),
	 ('SM002','PR001','WH001','OR001','out_sale',-2.00,10.00,'Pengurangan stok dari pesanan OR001','2026-11-28 09:15:00'),
	 ('SM003','PR002','WH002',NULL,'in_restock',28.00,28.00,'Restok awal ayam fillet ke WH002','2026-11-27 08:30:00'),
	 ('SM004','PR002','WH002','OR001','out_sale',-1.00,27.00,'Pengurangan stok dari pesanan OR001','2026-11-28 09:15:00'),
	 ('SM005','PR002','WH002','OR003','out_sale',-3.00,24.00,'Pengurangan stok dari pesanan OR003','2026-11-29 14:45:00'),
	 ('SM006','PR004','WH003','OR002','out_sale',-5.00,35.00,'Pengurangan stok dari pesanan OR002','2026-11-29 11:30:00'),
	 ('MV-C83BCE95114542E0','PR001','WH001','OR2604182820403111','out_sale',-2.00,8.00,'Penjualan pesanan OR2604182820403111','2026-12-22 09:56:20.754229');

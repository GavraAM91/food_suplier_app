from storage.database import Database as DB


class OrderRepository:
    def __init__(self):
        pass

    # buat order baru
    def tambah_order(
        self,
        order_id: str,
        order_code: str,
        customer_id: str,
        supplier_id: str,
        subtotal_amount: float,
        discount_amount: float = 0,
        total_amount: float = 0,
        status: str = "pending",
        shipping_address: str = "",
    ) -> int:
        query = """
            INSERT INTO orders (
                order_id, order_code, customer_id, supplier_id,
                subtotal_amount, discount_amount, total_amount, status, shipping_address
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        try:
            return DB.execute(
                query,
                (
                    order_id,
                    order_code,
                    customer_id,
                    supplier_id,
                    subtotal_amount,
                    discount_amount,
                    total_amount,
                    status,
                    shipping_address,
                ),
            )
        except Exception as exc:
            if "shipping_address" not in str(exc):
                raise
            fallback_query = """
                INSERT INTO orders (
                    order_id, order_code, customer_id, supplier_id,
                    subtotal_amount, discount_amount, total_amount, status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            return DB.execute(
                fallback_query,
                (
                    order_id,
                    order_code,
                    customer_id,
                    supplier_id,
                    subtotal_amount,
                    discount_amount,
                    total_amount,
                    status,
                ),
            )

    # tambah item pesanan
    def tambah_order_item(
        self,
        order_item_id: str,
        order_id: str,
        product_id: str,
        warehouse_id: str,
        quantity: float,
        unit_price_snapshot: float,
        line_total: float,
    ) -> int:
        query = """
            INSERT INTO order_items (
                order_item_id, order_id, product_id, warehouse_id,
                quantity, unit_price_snapshot, line_total
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        return DB.execute(
            query,
            (
                order_item_id,
                order_id,
                product_id,
                warehouse_id,
                quantity,
                unit_price_snapshot,
                line_total,
            ),
        )

    # kurangi stok di tabel inventory
    def kurangi_stok_inventory(self, product_id: str, warehouse_id: str, jumlah: float) -> int:
        query = """
            UPDATE inventory
            SET stock_quantity = stock_quantity - %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE product_id = %s AND warehouse_id = %s AND stock_quantity >= %s
        """
        return DB.execute(query, (jumlah, product_id, warehouse_id, jumlah))

    # catat mutasi stok (out_sale / in_restock / adjustment / expired_waste)
    def catat_stock_movement(
        self,
        movement_id: str,
        product_id: str,
        warehouse_id: str,
        order_id: str | None,
        movement_type: str,
        quantity_change: float,
        balance_after: float,
        notes: str = "",
    ) -> int:
        query = """
            INSERT INTO stock_movements (
                movement_id, product_id, warehouse_id, order_id,
                movement_type, quantity_change, balance_after, notes
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        return DB.execute(
            query,
            (
                movement_id,
                product_id,
                warehouse_id,
                order_id,
                movement_type,
                quantity_change,
                balance_after,
                notes,
            ),
        )

    # simpan struk penjualan
    def simpan_struk(self, receipt_id: str, order_id: str, receipt_number: str, receipt_content: str) -> int:
        query = """
            INSERT INTO sales_receipts (receipt_id, order_id, receipt_number, receipt_content)
            VALUES (%s, %s, %s, %s)
        """
        return DB.execute(query, (receipt_id, order_id, receipt_number, receipt_content))

    # cari order by id
    def cari_order_by_id(self, order_id: str) -> dict | None:
        query = "SELECT * FROM orders WHERE order_id = %s"
        return DB.select_one(query, (order_id,))

    # ambil semua item dalam 1 order
    def ambil_item_order(self, order_id: str) -> list[dict]:
        query = """
            SELECT oi.*, p.product_name, p.unit
            FROM order_items oi
            INNER JOIN products p ON oi.product_id = p.product_id
            WHERE oi.order_id = %s
        """
        return DB.select(query, (order_id,))

    # riwayat pesanan milik customer
    def ambil_order_customer(self, customer_id: str) -> list[dict]:
        query = "SELECT * FROM orders WHERE customer_id = %s ORDER BY ordered_at DESC"
        return DB.select(query, (customer_id,))

    # detail gabungan order + item dengan opsional verifikasi pemilik
    def cari_order_detail(self, order_id: str, customer_id: str | None = None) -> dict | None:
        order = self.cari_order_by_id(order_id)
        if not order:
            return None
        if customer_id and str(order.get("customer_id")) != str(customer_id):
            return None
        items = self.ambil_item_order(order_id)
        return {**order, "items": items}

    # ambil semua order beserta ringkasan customer & item untuk tampilan seller
    def ambil_semua_order(self) -> list[dict]:
        orders = DB.select(
            """
            SELECT
                o.*,
                COALESCE(u.name, o.customer_id) AS nama_customer
            FROM orders o
            LEFT JOIN users u ON o.customer_id = u.user_id
            ORDER BY o.ordered_at DESC
            """
        )
        for o in orders:
            items = self.ambil_item_order(o["order_id"])
            o["items"] = [
                {
                    "kode": it.get("product_id"),
                    "nama": it.get("product_name"),
                    "jumlah": float(it.get("quantity") or 0),
                    "harga": float(it.get("unit_price_snapshot") or 0),
                    "subtotal": float(it.get("line_total") or 0),
                }
                for it in items
            ]
        return orders

    # update status pesanan (mapping status UI ke constraint DB jika perlu)
    def update_status_order(self, order_id: str, status: str) -> int:
        status_norm = str(status).strip().lower()
        db_status_map = {
            "accepted": "confirmed",
            "shipped": "confirmed",
            "processing": "confirmed",
            "paid": "pending",
            "rejected": "cancelled",
        }
        db_status = db_status_map.get(status_norm, status_norm)
        query = "UPDATE orders SET status = %s WHERE order_id = %s"
        return DB.execute(query, (db_status, order_id))

    # total barang terjual per produk (opsional filter N hari terakhir)
    def ambil_total_terjual_per_produk(self, hari: int | None = None) -> dict[str, float]:
        if hari is not None and hari > 0:
            query = """
                SELECT oi.product_id, COALESCE(SUM(oi.quantity), 0) AS total_terjual
                FROM order_items oi
                INNER JOIN orders o ON oi.order_id = o.order_id
                WHERE o.status != 'cancelled'
                  AND o.ordered_at >= CURRENT_TIMESTAMP - (%s * INTERVAL '1 day')
                GROUP BY oi.product_id
            """
            rows = DB.select(query, (hari,))
        else:
            query = """
                SELECT oi.product_id, COALESCE(SUM(oi.quantity), 0) AS total_terjual
                FROM order_items oi
                INNER JOIN orders o ON oi.order_id = o.order_id
                WHERE o.status != 'cancelled'
                GROUP BY oi.product_id
            """
            rows = DB.select(query)

        return {row["product_id"]: float(row["total_terjual"]) for row in rows}

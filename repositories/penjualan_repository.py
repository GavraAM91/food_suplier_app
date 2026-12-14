from storage.csv_storage import CSVStorage
from storage.database import Database


class PenjualanRepository:
    QUERY_RIWAYAT_TRANSAKSI = """
        SELECT 
            o.ordered_at, o.order_code, o.customer_i, o.total_amount, oi.quantity, oi.product_id, p.product_name
            FROM orders o 
            JOIN order_items oi ON o.order_id = oi.order_id
            JOIN products p ON p.product_id = oi.product_id
            ORDER BY o.ordered_at ASC;
    """

    def __init__(self, csv_storage: CSVStorage | None = None):
        self.csv_storage = csv_storage or CSVStorage()

    def ambil_semua_transaksi_db(self) -> list[dict]:
        return Database.select(self.QUERY_RIWAYAT_TRANSAKSI)

    def ambil_semua_transaksi_csv(self) -> list[dict]:
        return self.csv_storage.baca_riwayat_penjualan()
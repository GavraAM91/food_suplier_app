from storage.csv_storage import CSVStorage
from storage.database import Database


class PenjualanRepository:
    """Repository untuk mengambil riwayat penjualan dari PostgreSQL atau CSV."""

    QUERY_RIWAYAT_TRANSAKSI = """
        SELECT
            o.ordered_at          AS tanggal_transaksi,
            oi.product_id         AS kode_barang,
            p.product_name        AS nama_barang,
            oi.quantity           AS jumlah_dipesan,
            oi.line_total         AS subtotal,
            o.status              AS status
        FROM order_items oi
        JOIN orders o   ON oi.order_id = o.order_id
        JOIN products p ON oi.product_id = p.product_id
        ORDER BY o.ordered_at ASC;
    """

    def __init__(self, csv_storage: CSVStorage | None = None):
        self.csv_storage = csv_storage or CSVStorage()

    def ambil_semua_transaksi_db(self) -> list[dict]:
        return Database.select(self.QUERY_RIWAYAT_TRANSAKSI)

    def ambil_semua_transaksi_csv(self) -> list[dict]:
        return self.csv_storage.baca_riwayat_penjualan()

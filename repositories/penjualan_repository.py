from storage.csv_storage import CSVStorage
from storage.database import Database


class PenjualanRepository:
    """SIR INI KABARI YAK KALAU JADI DB NYA BIAR KAK SESUAIKAN QUERY NYA"""
    
    QUERY_RIWAYAT_TRANSAKSI = """
        SELECT
            p.tanggal_transaksi AS tanggal_transaksi,
            ip.kode_barang      AS kode_barang,
            b.nama_barang       AS nama_barang,
            ip.jumlah_dipesan   AS jumlah_dipesan,
            ip.subtotal         AS subtotal
        FROM item_pesanan ip
        JOIN pesanan p ON ip.id_pesanan = p.id_pesanan
        JOIN barang b  ON ip.kode_barang = b.kode_barang
        ORDER BY p.tanggal_transaksi ASC;
    """

    def __init__(self, csv_storage: CSVStorage | None = None):
        self.csv_storage = csv_storage or CSVStorage()

    def ambil_semua_transaksi_db(self) -> list[dict]:
        return Database.select(self.QUERY_RIWAYAT_TRANSAKSI)

    def ambil_semua_transaksi_csv(self) -> list[dict]:
        return self.csv_storage.baca_riwayat_penjualan()
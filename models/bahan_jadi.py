from models.barang import Barang

# bahan jadi turunan barang
class BarangJadi(Barang):
    def __init__(self, kode, nama, harga, stok, tanggal_jadi, tanggal_kadaluarsa):
        super().__init__(kode, nama, harga, stok)
        self.tanggal_jadi = tanggal_jadi
        self.tanggal_kadaluarsa = tanggal_kadaluarsa

    def info(self):
        return f"Bahan jadi: {self.nama}, diproduksi pada {self.tanggal_jadi}, kadaluarsa: {self.tanggal_kadaluarsa}"
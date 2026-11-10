from models.barang import Barang

class BarangMentah():
    def __init__(self, kode, nama, harga, stok, tanggal_kadaluarsa ):
        super.__init__(kode, nama, harga, stok)
        self.tanggal_kadaluarsa = tanggal_kadaluarsa
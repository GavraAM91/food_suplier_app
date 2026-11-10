from models.barang import Barang

class BarangJadi():
    def __init__(self, kode, nama, harga, stok, tanggal_dimasak, tanggal_kadaluarsa):
        super.__init__(kode, nama, harga, stok)
        self.tanggal_dimasak = tanggal_dimasak
        self.tanggal_kadaluarsa = tanggal_kadaluarsa
    
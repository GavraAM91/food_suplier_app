from models.barang import Barang

# barang mentah turunann barang
class BarangMentah(Barang):
    def __init__(self, kode, nama, harga, stok, tanggal_kadaluarsa, satuan):
        super().__init__(kode, nama, harga, stok)
        self.tanggal_kadaluarsa = tanggal_kadaluarsa
        self.satuan = satuan

    def info(self):
        return f"BahanMentah: {self.nama} ({self.stok} {self.satuan}), kadaluarsa: {self.tanggal_kadaluarsa}"
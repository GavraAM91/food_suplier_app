from models.barang import Barang

class ItemBarang(Barang):
    def __init__(self, kode, nama, harga, stok, jumlah_dipesan):
        super().__init__(kode, nama, harga, stok)
        self.jumlah_dipesan = jumlah_dipesan

    def subtotal(self):
        return self.harga * self.jumlah_dipesan

    def info(self):
        return f"ItemPesanan: {self.nama} x {self.jumlah_dipesan} = Rp{self.subtotal():,.0f}"
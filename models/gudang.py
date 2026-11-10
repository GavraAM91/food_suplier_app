class Gudang():
    def __init__(self, id_gudang, nama_gudang):
        self.id_gudang = id_gudang
        self.nama_gudang = nama_gudang
        self.daftar_barang = []

    def tambah_barang(self, barang):
        self.daftar_barang.append(barang)

    def check_barang(self, kode_barang):
        temp = ""

        for n in self.daftar_barang:
            if n.kode_barang == kode_barang:
                temp = n.kode_barang

        return temp

    def kurangi_stok(self, kode_barang, jumlah):
        for n in self.kode_barang:
            if n.kode_barang == kode_barang and n.stok >= jumlah:
                n.kurangi_stok(jumlah)
                return True
        return False

    def check_stok(self, kode_barang):
        for b in self.daftar_barang:
            if b.kode == kode_barang:
                return b.stok
        return 0

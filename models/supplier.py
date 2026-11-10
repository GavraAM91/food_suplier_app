class Supplier:
    def __init__(self, id_supplier, nama, email, kontak, kota):
        self.id_supplier = id_supplier
        self.nama = nama
        self.email = email
        self.kontak = kontak
        self.kota = kota
        self.daftar_barang = []

    def tambah_barang(self, barang):
        self.daftar_barang.append(barang)

    def info_profil(self):
        return f"Supplier: {self.nama} | Email: {self.email} | Kota: {self.kota} | Memasok {len(self.daftar_barang)} item"
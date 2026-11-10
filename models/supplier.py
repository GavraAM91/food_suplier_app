
class Supplier():
    def __init__(self, id_supplier, nama, email,kontak, kota):
        self.id_supplier = id_supplier
        self.nama = nama
        self.email = email
        self.kontak = kontak
        self.kota = kota
        self.daftar_barang = []

    # info profil
    def info_profil(self):
        return f"[{self.role}] {self.nama} | Email: {self._email} | Kota: {self.kota} | Memasok {len(self.daftar_barang)} item"

    
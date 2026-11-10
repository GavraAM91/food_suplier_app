from models.pengguna import Pengguna

class Supplier(Pengguna):
    def __init__(self, nama, email, password, kota):
        super().__init__(nama, email, password)
        self.kota = kota
        self.daftar_barang = []

    # info profil
    def info_profil(self):
        return f"[{self.role}] {self.nama} | Email: {self._email} | Kota: {self.kota} | Memasok {len(self.daftar_barang)} item"

    
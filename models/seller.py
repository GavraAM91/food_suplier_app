from models.pengguna import Pengguna

class Seller(Pengguna):
    def __init__(self, nama, email, password):
        super().__init__(nama, email, password, role="Seller")

    def info_profil(self):
        return f"Pemilik Toko: {self.nama} ({self.email})"



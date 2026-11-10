from models.pengguna import Pengguna
class Admin(Pengguna):
    def __init__(self, nama, email, password):
        super().__init__(nama, email, password, role="admin")

    def info_profil(self):
        return f"Admin: {self.nama} ({self.email})"

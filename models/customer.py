from models.pengguna import Pengguna

class Customer(Pengguna):
    def __init__(self, nama, email, password, alamat, saldo):
        super().__init__(nama, email, password, role="Customer")
        self.alamat = alamat
        self.saldo = saldo

    # info profil
    def info_profil(self):
        return f"[{self.role}] {self.nama} | Email: {self._email} | Alamat: {self.alamat} | Saldo: Rp {self.saldo}"

    # input saldo
    def tambah_saldo(self, jumlah):
        if jumlah > 0:
            self.saldo += jumlah
            print(f"Saldo anda, telah berhasil ditambahkan Total : Rp. {self.saldo}")
    
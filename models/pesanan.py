from datetime import datetime

class Pesanan():
    def __init__(self, id_barang, id_user, jumlah, jenis):
        self.id_barang = id_barang
        self.id_user = id_user
        self.jumlah = jumlah
        self.jenis = jenis
        
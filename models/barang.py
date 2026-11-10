from abc import ABC, abstractmethod

# @abstractmethod
class Barang():
    def __init__(self, kode, nama, harga, stok):
        self.kode = kode
        self.nama = nama
        self.harga = harga
        self.stok = stok

    @abstractmethod
    def info(self):
        pass

    def __repr__(self):
        return f"{self.__class__.__name__}(kode={self.kode}, nama={self.nama}, stok={self.stok})"

    def tambah_stok(self, jumlah):
        if jumlah < 0:
            raise ValueError("Jumlah stok tidak boleh negatif")
        self.stok += jumlah

    def kurangi_stok(self, jumlah):
        if jumlah < 0:
            raise ValueError("Jumlah kurang stok tidak boleh negatif")
        if jumlah > self.stok:
            raise ValueError(f"Stok {self.nama} tidak mencukupi")
        self.stok -= jumlah

    def __repr__(self):
        return f"{self.__class__.__name__}(kode={self.kode}, nama={self.nama}, stok={self.stok})"
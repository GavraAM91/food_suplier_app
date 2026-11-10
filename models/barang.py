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
from models.bahan_mentah import BahanMentah
from models.bahan_jadi import BahanJadi
from repositories.inventaris_repository import InventarisRepository
from utils.validasi_barang import validasi_stok_tidak_negatif, validasi_harga 

class InventarisService:
    def __init__(self, repository: InventarisRepository):
        self.repository = repository

    def tambah_bahan_mentah(self, id_barang, nama, harga, stok, supplier):
        validasi_stok_tidak_negatif(stok)
        validasi_harga(harga)

        bahan_baru = BahanMentah(id_barang, nama, harga, stok, supplier)

        self.repository.tambah_barang(bahan_baru)
        return f"Bahan Mentah '{nama}' dari supplier {supplier} berhasil ditambahkan."

    def tambah_bahan_jadi(self, id_barang, nama, harga, stok, tanggal_produksi):
        validasi_stok_tidak_negatif(stok)
        validasi_harga(harga)

        bahan_baru = BahanJadi(id_barang, nama, harga, stok, tanggal_produksi)

        self.repository.tambah_barang(bahan_baru)
        return f"Bahan Jadi '{nama}' (Produksi: {tanggal_produksi}) berhasil ditambahkan."

    def tambah_stok(self, id_barang, jumlah_tambahan):
        if jumlah_tambahan <= 0:
            raise ValueError("Jumlah tambahan stok harus lebih dari 0.")
            
        barang = self.repository.cari_barang_by_id(id_barang)
        if not barang:
            raise ValueError(f"Gagal menambah stok. Barang ID {id_barang} tidak ditemukan.")

        barang.stok += jumlah_tambahan
        self.repository.update_barang(barang)
        return f"Stok {barang.nama} berhasil ditambah. Total stok sekarang: {barang.stok}"

    def kurangi_stok(self, id_barang, jumlah_pengurangan):
        if jumlah_pengurangan <= 0:
            raise ValueError("Jumlah pengurangan stok harus lebih dari 0.")

        barang = self.repository.cari_barang_by_id(id_barang)
        if not barang:
            raise ValueError(f"Gagal mengurangi stok. Barang ID {id_barang} tidak ditemukan.")

        stok_akhir = barang.stok - jumlah_pengurangan
        validasi_stok_tidak_negatif(stok_akhir) 

        barang.stok = stok_akhir
        self.repository.update_barang(barang)
        return f"Stok {barang.nama} berhasil dikurangi. Sisa stok: {barang.stok}"

    def ambil_semua_barang(self):
        return self.repository.ambil_semua_barang()
from models.bahan_mentah import BarangMentah
from models.bahan_jadi import BarangJadi
from repositories.inventaris_repository import InventarisRepository
from repositories.order_repository import OrderRepository
from utils.validasi_barang import validasi_stok, validasi_harga 

class InventarisService:
    def __init__(self, repository: InventarisRepository, order_repository: OrderRepository | None = None):
        self.order_repository = order_repository or OrderRepository()
        self.repository = repository

    # tambah barang
    def tambah_barang_baru(self, gudang, barang):
        validasi_stok(barang.stok)
        validasi_harga(barang.harga)

        self.repository.tambah_barang(gudang, barang)
        return f"Barang '{barang.nama}' berhasil ditambahkan ke {gudang.nama_gudang}."

    # check jenis mentah 
    def tambah_bahan_mentah(self, gudang, id_barang, nama, harga, stok, tanggal_kadaluarsa, satuan):
        validasi_stok(stok)
        validasi_harga(harga)

        bahan_baru = BarangMentah(id_barang, nama, harga, stok, tanggal_kadaluarsa, satuan)

        self.repository.tambah_barang(gudang, bahan_baru)
        return f"Bahan Mentah '{nama}' berhasil ditambahkan."

    # check jenis barang jadi 
    def tambah_bahan_jadi(self, gudang, id_barang, nama, harga, stok, tanggal_jadi, tanggal_kadaluarsa):
        validasi_stok(stok)
        validasi_harga(harga)

        bahan_baru = BarangJadi(id_barang, nama, harga, stok, tanggal_jadi, tanggal_kadaluarsa)

        self.repository.tambah_barang(gudang, bahan_baru)
        return f"Bahan Jadi '{nama}' berhasil ditambahkan."

    # tambah stok makanan
    def tambah_stok(self, id_barang, jumlah_tambahan):
        if jumlah_tambahan <= 0:
            raise ValueError("Jumlah tambahan stok harus lebih dari 0.")
            
        barang = self.repository.cari_barang_by_id(id_barang)
        if not barang:
            raise ValueError(f"Gagal menambah stok. Barang ID {id_barang} tidak ditemukan.")

        barang.stok += jumlah_tambahan
        self.repository.update_barang(barang)
        return f"Stok {barang.nama} berhasil ditambah. Total stok sekarang: {barang.stok}"

    # kurangi stok makanan
    def kurangi_stok(self, id_barang, jumlah_pengurangan):
        if jumlah_pengurangan <= 0:
            raise ValueError("Jumlah pengurangan stok harus lebih dari 0.")

        barang = self.repository.cari_barang_by_id(id_barang)
        if not barang:
            raise ValueError(f"Gagal mengurangi stok. Barang ID {id_barang} tidak ditemukan.")

        stok_akhir = barang.stok - jumlah_pengurangan
        validasi_stok(stok_akhir) 

        barang.stok = stok_akhir
        self.repository.update_barang(barang)
        return f"Stok {barang.nama} berhasil dikurangi. Sisa stok: {barang.stok}"

    # get semua barang dari toko
    def ambil_semua_barang(self):
        return self.repository.ambil_semua_barang()

    # update barang 
    def update_barang(self, barang):
        validasi_stok(barang.stok)
        validasi_harga(barang.harga)

        berhasil = self.repository.update_barang(barang)
        if not berhasil:
            raise ValueError(f"Barang ID {barang.kode} tidak ditemukan.")
        return f"Barang '{barang.nama}' berhasil diperbarui."

    # hapus barang
    def hapus_barang(self, id_barang):
        berhasil = self.repository.hapus_barang(id_barang)
        if not berhasil:
            raise ValueError(f"Barang ID {id_barang} tidak ditemukan.")
        return f"Barang ID '{id_barang}' berhasil dihapus."

    # check barang terjual
    def barang_terjual(self, id_barang: str | None = None, hari: int | None = None):
        data_terjual = self.order_repository.ambil_total_terjual_per_produk(hari=hari)
        if id_barang is not None:
            return data_terjual.get(id_barang, 0)
        return data_terjual
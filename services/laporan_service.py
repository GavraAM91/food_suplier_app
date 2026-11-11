from repositories.inventaris_repository import InventarisRepository

class LaporanService:
    def __init__(self, repository: InventarisRepository):
        self.repository = repository

    def generate_laporan_stok_kritis(self, batas_minimum=10):
        semua_barang = self.repository.ambil_semua_barang()
        barang_kritis = [b for b in semua_barang if b.stok <= batas_minimum]
        
        return barang_kritis
from repositories.inventaris_repository import InventarisRepository

class LaporanService:
    def __init__(self, repository: InventarisRepository):
        self.repository = repository

    def dapatkan_laporan_semua_stok(self):
        semua_barang = self.repository.ambil_semua_barang()
        if not semua_barang:
            return "Gudang saat ini kosong."

        laporan = []
        for barang in semua_barang:
            tipe = "Bahan Mentah" if hasattr(barang, 'satuan') else "Bahan Jadi"
            laporan.append(f"[{tipe}] {barang.nama} (ID: {barang.kode}) | Stok: {barang.stok} | Harga: Rp{barang.harga}")
        
        return laporan

    def cetak_laporan(self):
        laporan_stok = self.dapatkan_laporan_semua_stok()
        if isinstance(laporan_stok, str):
            print(laporan_stok)
        else:
            for baris in laporan_stok:
                print(baris)

        print()

        laporan_kritis = self.dapatkan_laporan_stok_kritis()
        if isinstance(laporan_kritis, str):
            print(laporan_kritis)
        else:
            for baris in laporan_kritis:
                print(baris)

    #laporan stok yg hampir habis
    def dapatkan_laporan_stok_kritis(self, batas_minimum=10):
        semua_barang = self.repository.ambil_semua_barang()
        barang_kritis = [b for b in semua_barang if b.stok <= batas_minimum]

        if not barang_kritis:
            return f"Semua stok aman (di atas {batas_minimum})."

        laporan = [f"PERINGATAN STOK KRITIS (Batas <= {batas_minimum}):"]
        for b in barang_kritis:
             laporan.append(f"- {b.nama} sisa stok: {b.stok}")
             
        return laporan
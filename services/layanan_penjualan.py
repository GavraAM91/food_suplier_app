from models.pesanan import Pesanan
from repositories.inventaris_repository import InventarisRepository
from utils.validasi_pesanan import validasi_jumlah_pesanan

class LayananPenjualan:
    def __init__(self, repository: InventarisRepository):
        self.repository = repository
        self.riwayat_transaksi = [] 

    def proses_pesanan(self, pesanan: Pesanan):
        customer = pesanan.customer

        # cek ketersediaan stok untuk semua item sebelum ada yang dikurangi
        for item in pesanan.items:
            validasi_jumlah_pesanan(item.jumlah_dipesan)

            barang = self.repository.cari_barang_by_id(item.kode)
            if not barang:
                return False, f"Transaksi dibatalkan: Barang '{item.kode}' tidak ditemukan."
            if barang.stok < item.jumlah_dipesan:
                return False, f"Transaksi dibatalkan: Stok '{barang.nama}' tidak cukup. Permintaan: {item.jumlah_dipesan}, Sisa Gudang: {barang.stok}."

        total_harga = pesanan.total_harga()
        if customer.saldo < total_harga:
            return False, f"Transaksi dibatalkan: Saldo {customer.nama} tidak mencukupi."

        # semua aman, baru kurangi stok dan saldo
        for item in pesanan.items:
            barang = self.repository.cari_barang_by_id(item.kode)
            barang.kurangi_stok(item.jumlah_dipesan)
            self.repository.update_barang(barang)

        customer.saldo -= total_harga
        self.riwayat_transaksi.append(pesanan)

        return True, f"Pesanan {pesanan.id_pesanan} berhasil diproses. Total: Rp{total_harga:,.0f}" 
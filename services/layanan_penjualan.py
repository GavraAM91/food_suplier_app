from models.pesanan import Pesanan
from models.item_pesanan import ItemPesanan
from services.inventaris_service import InventarisService
from utils.validasi_pesanan import validasi_total_pesanan

class LayananPenjualan:
    def __init__(self, inventaris_service: InventarisService):
        self.inventaris_service = inventaris_service
        self.riwayat_transaksi = [] 

    def buat_pesanan(self, id_pesanan, customer, daftar_item_mentah):
        pesanan_baru = Pesanan(id_pesanan, customer)

        for item in daftar_item_mentah:
            barang = self.inventaris_service.repository.cari_barang_by_id(item['id_barang'])
            
            if not barang:
                raise ValueError(f"Transaksi dibatalkan: Barang ID {item['id_barang']} tidak valid.")
            if barang.stok < item['jumlah']:
                raise ValueError(f"Transaksi dibatalkan: Stok '{barang.nama}' tidak cukup. Permintaan: {item['jumlah']}, Sisa Gudang: {barang.stok}.")
            
            item_obj = ItemPesanan(barang, item['jumlah'])
            pesanan_baru.tambah_item(item_obj)

        for item in pesanan_baru.daftar_item:
            self.inventaris_service.kurangi_stok(item.barang.id, item.jumlah)

        total_harga = pesanan_baru.hitung_total()
        validasi_total_pesanan(total_harga) 
        
        pesanan_baru.status = "Selesai"
        self.riwayat_transaksi.append(pesanan_baru)
        
        return pesanan_baru
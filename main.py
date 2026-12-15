from models import Customer, Seller, Admin, Supplier, Pesanan, BarangMentah, BarangJadi, ItemBarang, Gudang
from repositories import InventarisRepository
from services import InventarisService, LayananPenjualan, LaporanService

def main():
    # setup pengguna sistem
    seller = Seller("Budi", "ElBudiSeller@gmail.com", "toko1234")
    admin = Admin("Admin1", "admin1@gmail.com", "admin1234")
    print(seller.info_profil())
    print(admin.info_profil())
    print()

    # Setup repository, gudang, dan supplier
    repo = InventarisRepository()
    gudang = Gudang(
        "G0001",
        "Gudang Pusat",
        supplier_id="SUP001",
        address="Surabaya",
        phone="081234567890",
    )
    repo.tambah_gudang(gudang)

    supplier = Supplier("SUP001", "CV Sumber Makan", "cs@sumberpangan.com", "08111112222222", "Gresik")
    repo.tambah_supplier(supplier)

    # seller input barang
    inventaris_service = InventarisService(repo)
    inventaris_service.tambah_barang_baru(
        gudang, BarangMentah("PR001", "Tepung Terigu", 12000, 50, "2026-12-01", "kg")
    )
    inventaris_service.tambah_barang_baru(
        gudang, BarangMentah("PR002", "Gula Pasir", 14000, 30, "2026-12-15", "kg")
    )
    inventaris_service.tambah_barang_baru(
        gudang, BarangJadi("PR003", "Roti Tawar", 15000, 20, "2026-11-01", "2026-11-05")
    )

    # contoh input salah -> otomatis ditolak validasi
    # inventaris_service.tambah_barang_baru(
    #     gudang, BarangMentah("B9", "", -5000, -10, "2026-12-01", "kg")
    # )
    # print()

    # customer
    customer = Customer("Leo", "LeoSukaBapak@gmail.com", "Sidoarjo", alamat="Jalan Pagesangan no.1", saldo=2000000)
    pesanan = Pesanan("OR001", customer)
    pesanan.tambah_item(ItemBarang("PR001", "Tepung Terigu", 12000, 0, jumlah_dipesan=5))
    pesanan.tambah_item(ItemBarang("PR003", "Roti Tawar", 15000, 0, jumlah_dipesan=2))

    # proses penjualan
    layanan_penjualan = LayananPenjualan(repo)
    berhasil, pesan = layanan_penjualan.proses_pesanan(pesanan)
    print(pesan)
    print(f"Sisa saldo {customer.nama}: Rp{customer.saldo:,.0f}")
    print()

    # 6. Cetak laporan stok akhir
    laporan_service = LaporanService(repo)
    laporan_service.cetak_laporan()


if __name__ == "__main__":
    main()



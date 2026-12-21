from models import (
    Customer, Seller, Admin, Supplier, Pesanan,
    BarangMentah, BarangJadi, ItemBarang, Gudang
)
from repositories import InventarisRepository
from repositories.user_repository import UserRepository
from services import (
    InventarisService, LayananPenjualan, LaporanService
)
from storage.database import Database as DB


def main():
    # Setup pengguna sistem
    seller = Seller("Budi", "ElBudiSeller@gmail.com", "toko1234")
    admin = Admin("Admin1", "admin1@gmail.com", "admin1234")

    print(seller.info_profil())
    print(admin.info_profil())
    print()

    # Setup repository
    repo = InventarisRepository()
    user_repo = UserRepository()

    # Tambahkan supplier terlebih dahulu
    supplier = Supplier(
        "SUP001",
        "CV Sumber Makan",
        "cs@sumberpangan.com",
        "08111112222222",
        "Gresik"
    )
        # Cek supplier sebelum menyimpan
    if not user_repo.cari_dengan_id("SUP001"):
        repo.tambah_supplier(supplier)
        print("Supplier berhasil ditambahkan.")
    else:
        print("Supplier sudah terdaftar.")

    # Tambahkan gudang
    gudang = Gudang(
        "G0001",
        "Gudang Pusat",
        supplier_id="SUP001",
        address="Surabaya",
        phone="081234567890",
    )
        # Cek apakah gudang sudah terdaftar
    query = """
        SELECT warehouse_id
        FROM warehouses
        WHERE warehouse_id = %s
    """

    gudang_ada = DB.select_one(query, ("G0001",))

    if not gudang_ada:
        repo.tambah_gudang(gudang)
        print("Gudang berhasil ditambahkan.")
    else:
        print("Gudang sudah terdaftar.")

        # Seller input barang
    inventaris_service = InventarisService(repo)

    daftar_barang = [
        (
            "PR001",
            BarangMentah(
                "PR001", "Tepung Terigu", 12000, 50,
                "2026-12-01", "kg"
            )
        ),
        (
            "PR002",
            BarangMentah(
                "PR002", "Gula Pasir", 14000, 30,
                "2026-12-15", "kg"
            )
        ),
        (
            "PR003",
            BarangJadi(
                "PR003", "Roti Tawar", 15000, 20,
                "2026-11-01", "2026-11-05"
            )
        )
    ]

    # Cek barang sebelum menyimpan ke database
    for product_id, barang in daftar_barang:
        barang_ada = DB.select_one(
            "SELECT product_id FROM products WHERE product_id = %s",
            (product_id,)
        )

        if not barang_ada:
            inventaris_service.tambah_barang_baru(gudang, barang)
            print(f"Barang {product_id} berhasil ditambahkan.")
        else:
            print(f"Barang {product_id} sudah terdaftar.")

    # Buat objek customer
    customer = Customer(
        "Leo",
        "LeoSukaBapak@gmail.com",
        "Sidoarjo",
        alamat="Jalan Pagesangan no.1",
        saldo=2000000
    )

    # Simpan customer ke database sebelum memproses pesanan
    if not user_repo.cari_dengan_id("USR001"):
        user_repo.tambah_pengguna(
            nama=customer.nama,
            email="LeoSukaBapak@gmail.com",
            password="customer123",
            role="customer",
            address="Jalan Pagesangan no.1",
            phone="081234567891",
            user_id="USR001"
        )
        user_repo.update_saldo("USR001", customer.saldo)
        print("Customer berhasil disimpan.")
    else:
        print("Customer sudah terdaftar.")

    # Buat pesanan
    pesanan = Pesanan("OR001", customer)

    pesanan.tambah_item(
        ItemBarang(
            "PR001", "Tepung Terigu", 12000, 0,
            jumlah_dipesan=5
        )
    )

    pesanan.tambah_item(
        ItemBarang(
            "PR003", "Roti Tawar", 15000, 0,
            jumlah_dipesan=2
        )
    )

    # Proses penjualan
    layanan_penjualan = LayananPenjualan(repo)
    berhasil, pesan = layanan_penjualan.proses_pesanan(pesanan)

    print(pesan)
    print(f"Sisa saldo {customer.nama}: Rp{customer.saldo:,.0f}")
    print()

    # Cetak laporan stok akhir
    laporan_service = LaporanService(repo)
    laporan_service.cetak_laporan()


if __name__ == "__main__":
    main()
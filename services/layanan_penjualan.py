import uuid
from models.pesanan import Pesanan
from repositories.inventaris_repository import InventarisRepository
from repositories.order_repository import OrderRepository
from utils.validasi_pesanan import validasi_jumlah_pesanan


class LayananPenjualan:
    def __init__(
        self,
        repository: InventarisRepository,
        order_repo: OrderRepository | None = None,
    ):
        self.repository = repository
        self.order_repo = order_repo or OrderRepository()
        self.riwayat_transaksi = []

    def proses_pesanan(
        self,
        pesanan: Pesanan,
        supplier_id: str = "SUP001",
        warehouse_id: str = "G0001",
    ):
        customer = pesanan.customer

        # cek ketersediaan stok untuk semua item sebelum ada yang dikurangi
        for item in pesanan.items:
            validasi_jumlah_pesanan(item.jumlah_dipesan)

            barang = self.repository.cari_barang_by_id(item.kode)
            if not barang:
                return False, f"Transaksi dibatalkan: Barang '{item.kode}' tidak ditemukan."
            if barang.stok < item.jumlah_dipesan:
                return False, (
                    f"Transaksi dibatalkan: Stok '{barang.nama}' tidak cukup. "
                    f"Permintaan: {item.jumlah_dipesan}, Sisa Gudang: {barang.stok}."
                )

        total_harga = pesanan.total_harga()
        if customer.saldo < total_harga:
            return False, f"Transaksi dibatalkan: Saldo {customer.nama} tidak mencukupi."

        # Simpan header order ke database
        customer_id = getattr(customer, "id_user", None) or getattr(customer, "user_id", "USR001")
        sup_id = getattr(pesanan, "supplier_id", supplier_id)
        wh_id = getattr(pesanan, "warehouse_id", warehouse_id)

        self.order_repo.tambah_order(
            order_id=pesanan.id_pesanan,
            order_code=pesanan.id_pesanan,
            customer_id=customer_id,
            supplier_id=sup_id,
            subtotal_amount=total_harga,
            discount_amount=0,
            total_amount=total_harga,
            status="completed",
        )

        # Kurangi stok, simpan item pesanan, dan catat mutasi stok ke database
        for item in pesanan.items:
            barang = self.repository.cari_barang_by_id(item.kode)
            barang.kurangi_stok(item.jumlah_dipesan)
            self.repository.update_barang(barang)

            order_item_id = f"OI-{uuid.uuid4().hex[:8].upper()}"
            line_total = item.harga * item.jumlah_dipesan
            self.order_repo.tambah_order_item(
                order_item_id=order_item_id,
                order_id=pesanan.id_pesanan,
                product_id=item.kode,
                warehouse_id=wh_id,
                quantity=item.jumlah_dipesan,
                unit_price_snapshot=item.harga,
                line_total=line_total,
            )

            self.order_repo.kurangi_stok_inventory(
                product_id=item.kode,
                warehouse_id=wh_id,
                jumlah=item.jumlah_dipesan,
            )

            movement_id = f"MOV-{uuid.uuid4().hex[:8].upper()}"
            self.order_repo.catat_stock_movement(
                movement_id=movement_id,
                product_id=item.kode,
                warehouse_id=wh_id,
                order_id=pesanan.id_pesanan,
                movement_type="out_sale",
                quantity_change=-item.jumlah_dipesan,
                balance_after=barang.stok,
                notes=f"Penjualan pesanan {pesanan.id_pesanan}",
            )

        customer.saldo -= total_harga
        self.riwayat_transaksi.append(pesanan)

        return True, f"Pesanan {pesanan.id_pesanan} berhasil diproses. Total: Rp{total_harga:,.0f}"

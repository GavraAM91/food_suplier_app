import uuid
from models.pesanan import Pesanan
from repositories.inventaris_repository import InventarisRepository
from utils.validasi_pesanan import validasi_jumlah_pesanan


class LayananPenjualan:
    def __init__(self, repository: InventarisRepository, order_repository=None):
        self.repository = repository
        self.order_repository = order_repository
        self.riwayat_transaksi = []
        self._processed_idempotency_keys: dict[str, dict] = {}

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

    def proses_checkout_customer(
        self,
        customer_id: str,
        customer_saldo: float,
        shipping_address: str,
        items_payload: list[dict],
        idempotency_key: str | None = None,
        user_repository=None,
    ) -> dict:
        """Validasi ulang harga/stok/saldo di backend dan proses checkout atomik."""
        if idempotency_key and idempotency_key in self._processed_idempotency_keys:
            return self._processed_idempotency_keys[idempotency_key]

        if not items_payload:
            raise ValueError("Keranjang belanja kosong.")
        if not (shipping_address or "").strip():
            raise ValueError("Alamat pengiriman wajib diisi.")

        validated_items = []
        total_amount = 0.0
        for req_item in items_payload:
            kode = req_item.get("kode")
            jumlah = int(req_item.get("jumlah", 0))
            validasi_jumlah_pesanan(jumlah)

            barang = self.repository.cari_barang_by_id(kode)
            if not barang:
                raise ValueError(f"Barang '{kode}' tidak ditemukan.")
            if barang.stok < jumlah:
                raise ValueError(
                    f"Stok '{barang.nama}' tidak mencukupi. Permintaan: {jumlah}, sisa: {int(barang.stok)}."
                )

            line_total = float(barang.harga) * jumlah
            total_amount += line_total
            validated_items.append(
                {
                    "barang": barang,
                    "kode": barang.kode,
                    "nama": barang.nama,
                    "satuan": getattr(barang, "satuan", "pcs"),
                    "jumlah": jumlah,
                    "harga_satuan": float(barang.harga),
                    "subtotal": line_total,
                }
            )

        if float(customer_saldo) < total_amount:
            raise ValueError(
                f"Saldo tidak mencukupi (Saldo: Rp{float(customer_saldo):,.0f}, Total: Rp{total_amount:,.0f})."
            )

        order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        order_code = f"FS-{uuid.uuid4().hex[:6].upper()}"
        sisa_saldo = float(customer_saldo) - total_amount

        # Snapshot stok lama untuk rollback jika update DB/repo gagal di tengah jalan
        rollback_items = []
        try:
            for vi in validated_items:
                barang = vi["barang"]
                old_stok = barang.stok
                barang.kurangi_stok(vi["jumlah"])
                self.repository.update_barang(barang)
                rollback_items.append((barang, old_stok))

            if self.order_repository is not None:
                self.order_repository.tambah_order(
                    order_id=order_id,
                    order_code=order_code,
                    customer_id=customer_id,
                    supplier_id=validated_items[0]["kode"],
                    subtotal_amount=total_amount,
                    discount_amount=0,
                    total_amount=total_amount,
                    status="Diproses",
                    shipping_address=shipping_address.strip(),
                )
                for vi in validated_items:
                    self.order_repository.tambah_order_item(
                        order_item_id=f"OI-{uuid.uuid4().hex[:8].upper()}",
                        order_id=order_id,
                        product_id=vi["kode"],
                        warehouse_id="WH-DEFAULT",
                        quantity=vi["jumlah"],
                        unit_price_snapshot=vi["harga_satuan"],
                        line_total=vi["subtotal"],
                    )

            if user_repository is not None and hasattr(user_repository, "update_saldo"):
                user_repository.update_saldo(customer_id, sisa_saldo)
        except Exception:
            for barang, old_stok in rollback_items:
                barang.stok = old_stok
                try:
                    self.repository.update_barang(barang)
                except Exception:
                    pass
            raise

        result = {
            "order_id": order_id,
            "order_code": order_code,
            "customer_id": customer_id,
            "status": "Diproses",
            "shipping_address": shipping_address.strip(),
            "subtotal_amount": total_amount,
            "total_amount": total_amount,
            "sisa_saldo": sisa_saldo,
            "items": [
                {
                    "kode": vi["kode"],
                    "nama": vi["nama"],
                    "satuan": vi["satuan"],
                    "jumlah": vi["jumlah"],
                    "harga_satuan": vi["harga_satuan"],
                    "subtotal": vi["subtotal"],
                }
                for vi in validated_items
            ],
        }
        if idempotency_key:
            self._processed_idempotency_keys[idempotency_key] = result
        return result 
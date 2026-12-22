import uuid
from models.pesanan import Pesanan
from repositories.inventaris_repository import InventarisRepository
from repositories.order_repository import OrderRepository
from utils.validasi_pesanan import validasi_jumlah_pesanan
from datetime import datetime
from storage.database import Database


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
        supplier_id: str = "US001",
        warehouse_id: str = "WH001",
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

        customer_id = getattr(customer, "id_user", None) or getattr(customer, "user_id", "US004")
        sup_id = getattr(pesanan, "supplier_id", supplier_id)
        wh_id = getattr(pesanan, "warehouse_id", warehouse_id)

        # Simpan header order, item pesanan, kurangi stok, dan catat mutasi stok secara atomik
        with Database.transaction() as (_conn, cursor):
            cursor.execute(
                """
                INSERT INTO orders (
                    order_id, order_code, customer_id, supplier_id,
                    subtotal_amount, discount_amount, total_amount, status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    pesanan.id_pesanan,
                    pesanan.id_pesanan,
                    customer_id,
                    sup_id,
                    total_harga,
                    0,
                    total_harga,
                    "completed",
                ),
            )

            for item in pesanan.items:
                cursor.execute(
                    """
                    SELECT warehouse_id, stock_quantity
                    FROM inventory
                    WHERE product_id = %s
                    ORDER BY (warehouse_id = %s) DESC, stock_quantity DESC
                    LIMIT 1
                    FOR UPDATE
                    """,
                    (item.kode, wh_id),
                )
                inv_row = cursor.fetchone()
                if not inv_row or float(inv_row["stock_quantity"]) < item.jumlah_dipesan:
                    tersedia = float(inv_row["stock_quantity"]) if inv_row else 0
                    raise ValueError(
                        f"Transaksi dibatalkan: Stok '{item.nama}' tidak cukup "
                        f"(tersedia: {tersedia}, diminta: {item.jumlah_dipesan})."
                    )
                item_wh_id = inv_row["warehouse_id"]
                balance_after = float(inv_row["stock_quantity"]) - item.jumlah_dipesan

                order_item_id = f"OI-{uuid.uuid4().hex[:8].upper()}"
                line_total = item.harga * item.jumlah_dipesan
                cursor.execute(
                    """
                    INSERT INTO order_items (
                        order_item_id, order_id, product_id, warehouse_id,
                        quantity, unit_price_snapshot, line_total
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        order_item_id,
                        pesanan.id_pesanan,
                        item.kode,
                        item_wh_id,
                        item.jumlah_dipesan,
                        item.harga,
                        line_total,
                    ),
                )

                cursor.execute(
                    """
                    UPDATE inventory
                    SET stock_quantity = stock_quantity - %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE product_id = %s AND warehouse_id = %s AND stock_quantity >= %s
                    """,
                    (item.jumlah_dipesan, item.kode, item_wh_id, item.jumlah_dipesan),
                )
                if cursor.rowcount == 0:
                    raise ValueError(f"Transaksi dibatalkan: Gagal mengurangi stok '{item.nama}'.")

                movement_id = f"MOV-{uuid.uuid4().hex[:8].upper()}"
                cursor.execute(
                    """
                    INSERT INTO stock_movements (
                        movement_id, product_id, warehouse_id, order_id,
                        movement_type, quantity_change, balance_after, notes
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        movement_id,
                        item.kode,
                        item_wh_id,
                        pesanan.id_pesanan,
                        "out_sale",
                        -item.jumlah_dipesan,
                        balance_after,
                        f"Penjualan pesanan {pesanan.id_pesanan}",
                    ),
                )

        customer.saldo -= total_harga
        self.riwayat_transaksi.append(pesanan)

        return True, f"Pesanan {pesanan.id_pesanan} berhasil diproses. Total: Rp{total_harga:,.0f}"

    
    def proses_checkout_customer(
        self,
        customer_id: str,
        customer_saldo: float,
        shipping_address: str,
        items_payload: list[dict],
        idempotency_key: str,
        user_repository=None,
    ) -> dict:
        """
        Checkout Customer menggunakan transaksi PostgreSQL.
        Harga dan stok selalu diverifikasi dari database.
        """

        if not shipping_address:
            raise ValueError("Alamat pengiriman wajib diisi.")

        if not idempotency_key:
            raise ValueError("Kunci checkout tidak valid.")

        if not items_payload:
            raise ValueError("Keranjang masih kosong.")

        # Gabungkan produk yang memiliki kode sama.
        quantities = {}
        for item in items_payload:
            kode = str(item.get("kode", "")).strip()
            jumlah = float(item.get("jumlah", 0))

            if not kode or jumlah <= 0:
                raise ValueError("Data produk atau jumlah pesanan tidak valid.")

            quantities[kode] = quantities.get(kode, 0) + jumlah

        with Database.transaction() as (_, cursor):

            # Periksa apakah checkout ini pernah diproses.
            cursor.execute(
                """
                SELECT order_id, order_code, customer_id,
                       status, total_amount, shipping_address, ordered_at
                FROM orders
                WHERE customer_id = %s AND idempotency_key = %s
                """,
                (customer_id, idempotency_key),
            )
            existing = cursor.fetchone()

            if existing:
                order = dict(existing)
                cursor.execute(
                    """
                    SELECT oi.*, p.product_name, p.unit
                    FROM order_items oi
                    JOIN products p ON p.product_id = oi.product_id
                    WHERE oi.order_id = %s
                    """,
                    (order["order_id"],),
                )
                order["items"] = [
                    dict(row) for row in cursor.fetchall()
                ]
                order["sisa_saldo"] = None
                return order

            # Kunci saldo Customer selama transaksi.
            cursor.execute(
                """
                SELECT saldo, role
                FROM users
                WHERE user_id = %s
                FOR UPDATE
                """,
                (customer_id,),
            )
            customer = cursor.fetchone()

            if not customer:
                raise ValueError("Akun Customer tidak ditemukan.")

            if customer["role"] != "customer":
                raise ValueError("Akun ini bukan akun Customer.")

            saldo = float(customer["saldo"])

            # Verifikasi produk, harga, dan stok dari database.
            detail_items = []
            supplier_id = None
            total = 0

            for kode, jumlah in quantities.items():
                cursor.execute(
                    """
                    SELECT
                        p.product_id,
                        p.product_name,
                        p.unit_price,
                        p.supplier_id,
                        p.unit,
                        i.warehouse_id,
                        i.stock_quantity
                    FROM products p
                    JOIN inventory i
                        ON i.product_id = p.product_id
                    WHERE p.product_id = %s
                    ORDER BY i.stock_quantity DESC
                    LIMIT 1
                    FOR UPDATE OF i
                    """,
                    (kode,),
                )
                product = cursor.fetchone()

                if not product:
                    raise ValueError(
                        f"Produk dengan kode {kode} tidak ditemukan."
                    )

                stok = float(product["stock_quantity"])

                if stok < jumlah:
                    raise ValueError(
                        f"Stok {product['product_name']} tidak cukup. "
                        f"Stok tersedia: {stok:g}."
                    )

                if supplier_id is None:
                    supplier_id = product["supplier_id"]
                elif supplier_id != product["supplier_id"]:
                    raise ValueError(
                        "Produk dari supplier berbeda belum dapat "
                        "digabung dalam satu transaksi."
                    )

                harga = float(product["unit_price"])
                subtotal = harga * jumlah
                total += subtotal

                detail_items.append({
                    "product_id": kode,
                    "product_name": product["product_name"],
                    "warehouse_id": product["warehouse_id"],
                    "quantity": jumlah,
                    "unit_price": harga,
                    "line_total": subtotal,
                    "unit": product["unit"],
                    "stock_before": stok,
                })

            if saldo < total:
                raise ValueError(
                    f"Saldo tidak mencukupi. "
                    f"Total pesanan Rp{total:,.0f}, "
                    f"saldo tersedia Rp{saldo:,.0f}."
                )

            # Buat ID yang sesuai dengan aturan tabel orders.
            # ID harus tetap mengikuti constraint database:
# OR diikuti angka minimal 3 digit.
            order_id = f"OR{uuid.uuid4().int % (10**16):016d}"

            order_code = "OCTA-" + idempotency_key[:12].upper()

            # Simpan header pesanan.
            cursor.execute(
                """
                INSERT INTO orders (
                    order_id, order_code, customer_id, supplier_id,
                    subtotal_amount, discount_amount, total_amount,
                    status, shipping_address, idempotency_key
                )
                VALUES (%s, %s, %s, %s, %s, 0, %s,
                        'pending', %s, %s)
                """,
                (
                    order_id,
                    order_code,
                    customer_id,
                    supplier_id,
                    total,
                    total,
                    shipping_address,
                    idempotency_key,
                ),
            )

            # Simpan item, kurangi stok, dan catat mutasi.
            saved_items = []

            for item in detail_items:
                product_id = item["product_id"]
                warehouse_id = item["warehouse_id"]
                jumlah = item["quantity"]
                sisa_stok = item["stock_before"] - jumlah

                cursor.execute(
                    """
                    UPDATE inventory
                    SET stock_quantity = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE product_id = %s
                      AND warehouse_id = %s
                      AND stock_quantity >= %s
                    """,
                    (
                        sisa_stok,
                        product_id,
                        warehouse_id,
                        jumlah,
                    ),
                )

                if cursor.rowcount != 1:
                    raise ValueError(
                        f"Stok {item['product_name']} berubah. "
                        "Silakan periksa keranjang."
                    )

                item_id = f"OI-{uuid.uuid4().hex[:16].upper()}"

                cursor.execute(
                    """
                    INSERT INTO order_items (
                        order_item_id, order_id, product_id,
                        warehouse_id, quantity,
                        unit_price_snapshot, line_total
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        item_id,
                        order_id,
                        product_id,
                        warehouse_id,
                        jumlah,
                        item["unit_price"],
                        item["line_total"],
                    ),
                )

                movement_id = f"MV-{uuid.uuid4().hex[:16].upper()}"

                cursor.execute(
                    """
                    INSERT INTO stock_movements (
                        movement_id, product_id, warehouse_id,
                        order_id, movement_type, quantity_change,
                        balance_after, notes
                    )
                    VALUES (%s, %s, %s, %s, 'out_sale', %s, %s, %s)
                    """,
                    (
                        movement_id,
                        product_id,
                        warehouse_id,
                        order_id,
                        -jumlah,
                        sisa_stok,
                        f"Penjualan pesanan {order_id}",
                    ),
                )

                saved_items.append({
                    "kode": product_id,
                    "nama": item["product_name"],
                    "jumlah": jumlah,
                    "harga": item["unit_price"],
                    "subtotal": item["line_total"],
                    "unit": item["unit"],
                })

            # Kurangi saldo Customer dalam transaksi yang sama.
            cursor.execute(
                """
                UPDATE users
                SET saldo = saldo - %s
                WHERE user_id = %s AND saldo >= %s
                """,
                (total, customer_id, total),
            )

            if cursor.rowcount != 1:
                raise ValueError(
                    "Saldo berubah atau tidak mencukupi."
                )

            saldo_sesudah = saldo - total
            cursor.execute(
                """
                INSERT INTO saldo_transactions (
                    transaction_id, user_id, order_id, tipe, jumlah,
                    saldo_sebelum, saldo_sesudah, keterangan
                )
                VALUES (%s, %s, %s, 'payment', %s, %s, %s, %s)
                """,
                (
                    f"SLD-{uuid.uuid4().hex[:10].upper()}",
                    customer_id,
                    order_id,
                    total,
                    saldo,
                    saldo_sesudah,
                    f"Pembayaran pesanan {order_code}",
                ),
            )

            return {
                "order_id": order_id,
                "order_code": order_code,
                "customer_id": customer_id,
                "status": "pending",
                "shipping_address": shipping_address,
                "total_amount": total,
                "sisa_saldo": saldo_sesudah,
                "items": saved_items,
            }
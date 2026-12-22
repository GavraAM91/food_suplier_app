from __future__ import annotations

import datetime
from typing import Any

from models import (
    BarangMentah,
    BarangJadi,
    Customer,
    Gudang,
    ItemBarang,
    Pesanan,
    Supplier,
)

# Services & repos (bisa gagal jika DB tidak ada)
try:
    from repositories.inventaris_repository import InventarisRepository
    from repositories.order_repository import OrderRepository
    from repositories.penjualan_repository import PenjualanRepository
    from services.inventaris_service import InventarisService
    from services.layanan_penjualan import LayananPenjualan
    from services.laporan_service import LaporanService
    _HAS_BACKEND = True
except Exception:
    _HAS_BACKEND = False
    InventarisRepository = None  
    OrderRepository = None
    PenjualanRepository = None  
    InventarisService = None  
    LayananPenjualan = None  
    LaporanService = None  


class BackendBridge:
    def __init__(self, batas_stok_kritis: int = 10):
        self.batas_stok_kritis = batas_stok_kritis
        self.mode = "memory"  

        self.user_aktif = {
            "nama": "Leo",
            "role": "Seller",
            "saldo_customer": 2_000_000,
        }

        # In-memory store (selalu ada sebagai fallback & cache tampilan)
        self._inventaris: list[dict[str, Any]] = []
        self._riwayat: list[dict[str, Any]] = []
        self.gudang = Gudang(
            "WH001",
            "Gudang Kering Utama",
            supplier_id="US001",
            address="Jl. Ketintang Baru No. 12, Surabaya",
            phone="085100010001",
        )

        # Coba inisialisasi backend service
        self.repo = None
        self.order_repo = None
        self.penjualan_repo = None
        self.inventaris_srv = None
        self.penjualan_srv = None
        self.laporan_srv = None

        if _HAS_BACKEND:
            try:
                from storage.database import Database
                if Database.is_available():
                    self.repo = InventarisRepository()
                    self.order_repo = OrderRepository() if OrderRepository else None
                    self.penjualan_repo = PenjualanRepository()
                    self.inventaris_srv = InventarisService(self.repo, self.order_repo)
                    self.penjualan_srv = LayananPenjualan(self.repo, self.order_repo)
                    self.laporan_srv = LaporanService(self.repo)
                    try:
                        ada = Database.select_one(
                            "SELECT warehouse_id FROM warehouses WHERE warehouse_id = %s",
                            (self.gudang.id_gudang,),
                        )
                        if not ada:
                            self.repo.tambah_gudang(self.gudang)
                    except Exception:
                        pass
                    self.mode = "service"
                else:
                    self.mode = "memory"
            except Exception:
                self.mode = "memory"

        if self.mode == "memory":
            self._seed_data_awal()


    def _seed_data_awal(self) -> None:
        if self._inventaris:
            return
        contoh = [
            {"kode": "PR001", "nama": "Tepung Terigu", "jenis": "Bahan Mentah",
             "stok": 50, "harga": 12000, "kadaluarsa": "2026-12-01", "satuan": "kg"},
            {"kode": "PR002", "nama": "Gula Pasir", "jenis": "Bahan Mentah",
             "stok": 30, "harga": 14000, "kadaluarsa": "2026-12-15", "satuan": "kg"},
            {"kode": "PR003", "nama": "Mentega", "jenis": "Bahan Mentah",
             "stok": 8, "harga": 18000, "kadaluarsa": "2026-11-20", "satuan": "kg"},
            {"kode": "PR004", "nama": "Roti Tawar", "jenis": "Bahan Jadi",
             "stok": 20, "harga": 15000, "kadaluarsa": "2026-11-05", "satuan": "pcs"},
            {"kode": "PR005", "nama": "Kue Bolu", "jenis": "Bahan Jadi",
             "stok": 5, "harga": 25000, "kadaluarsa": "2026-11-06", "satuan": "pcs"},
        ]
        self._inventaris = [dict(x) for x in contoh]

        # Jika mode service, coba juga seed ke service (abaikan error)
        if self.mode == "service" and self.inventaris_srv:
            for item in contoh:
                try:
                    if "Mentah" in item["jenis"]:
                        obj = BarangMentah(
                            item["kode"], item["nama"], item["harga"], item["stok"],
                            item["kadaluarsa"], item["satuan"],
                        )
                    else:
                        obj = BarangJadi(
                            item["kode"], item["nama"], item["harga"], item["stok"],
                            "2026-11-01", item["kadaluarsa"],
                        )
                    self.inventaris_srv.tambah_barang_baru(self.gudang, obj)
                except Exception:
                    pass


    def ambil_daftar_inventaris(self) -> list[dict[str, Any]]:
        """Ambil daftar produk & stok langsung dari PostgreSQL jika mode service, fallback ke memory."""
        if self.mode == "service":
            try:
                from storage.database import Database
                rows = Database.select(
                    """
                    SELECT
                        p.product_id AS kode,
                        p.product_name AS nama,
                        CASE
                            WHEN p.category_type = 'bahan_mentah' THEN 'Bahan Mentah'
                            WHEN p.category_type = 'bahan_jadi' THEN 'Bahan Jadi'
                            ELSE 'Lainnya'
                        END AS jenis,
                        COALESCE(SUM(i.stock_quantity), 0) AS stok,
                        p.unit_price AS harga,
                        COALESCE(TO_CHAR(MIN(i.expiry_date), 'YYYY-MM-DD'),
                                 TO_CHAR(p.expiry_date, 'YYYY-MM-DD'), '-') AS kadaluarsa,
                        p.unit AS satuan
                    FROM products p
                    LEFT JOIN inventory i ON p.product_id = i.product_id
                    GROUP BY p.product_id, p.product_name, p.category_type, p.unit_price, p.expiry_date, p.unit
                    ORDER BY p.product_id ASC
                    """
                )
                return [
                    {
                        "kode": r["kode"],
                        "nama": r["nama"],
                        "jenis": r["jenis"],
                        "stok": int(r["stok"] or 0),
                        "harga": int(r["harga"] or 0),
                        "kadaluarsa": r["kadaluarsa"] or "-",
                        "satuan": r["satuan"] or "pcs",
                    }
                    for r in rows
                ]
            except Exception:
                pass
        return [dict(x) for x in self._inventaris]

    def ambil_customer_by_id(self, customer_id: str) -> dict[str, Any] | None:
        """Ambil profil customer dari DB berdasarkan user_id (return None jika tidak ditemukan)."""
        if self.mode != "service" or not customer_id.strip():
            return None
        try:
            from storage.database import Database
            rows = Database.select(
                "SELECT user_id, name, email, phone, address, role FROM users WHERE user_id = %s",
                (customer_id.strip(),),
            )
            return rows[0] if rows else None
        except Exception:
            return None

    def _cari_index(self, kode: str) -> int | None:
        for i, item in enumerate(self._inventaris):
            if item["kode"] == kode:
                return i
        return None

    def _cari_item_aktif(self, kode: str) -> dict[str, Any] | None:
        for item in self.ambil_daftar_inventaris():
            if item["kode"] == kode:
                return item
        return None

    def tambah_barang(
        self,
        kode: str,
        nama: str,
        harga: float,
        stok: int,
        jenis: str,
        tanggal_kadaluarsa: str,
        satuan: str = "kg",
        tanggal_jadi: str | None = None,
    ) -> tuple[bool, str]:
        kode = str(kode or "").strip()
        nama = str(nama or "").strip()
        if not kode or len(kode) < 3:
            return False, "Kode barang minimal 3 karakter."
        if not nama:
            return False, "Nama barang tidak boleh kosong."
        if not isinstance(harga, (int, float)) or harga <= 0:
            return False, "Harga harus angka > 0."
        if not isinstance(stok, int) or stok < 0:
            return False, "Stok harus bilangan bulat ≥ 0."
        if self._cari_item_aktif(kode) is not None:
            return False, f"Kode '{kode}' sudah ada di inventaris."

        item = {
            "kode": kode,
            "nama": nama,
            "jenis": jenis if "Bahan" in jenis else f"Bahan {jenis}",
            "stok": int(stok),
            "harga": float(harga),
            "kadaluarsa": tanggal_kadaluarsa or "-",
            "satuan": satuan or "pcs",
        }

        if self.mode == "service" and self.inventaris_srv:
            try:
                if "Mentah" in item["jenis"]:
                    obj = BarangMentah(kode, nama, harga, stok, tanggal_kadaluarsa, satuan)
                else:
                    tj = tanggal_jadi or datetime.date.today().isoformat()
                    obj = BarangJadi(kode, nama, harga, stok, tj, tanggal_kadaluarsa)
                pesan = self.inventaris_srv.tambah_barang_baru(self.gudang, obj)
                return True, pesan
            except Exception as e:
                return False, f"Gagal menyimpan barang ke database: {e}"

        self._inventaris.append(item)
        return True, f"Barang '{nama}' berhasil ditambahkan ke inventaris."

    def update_stok(self, kode: str, jumlah: int, mode: str = "tambah") -> tuple[bool, str]:
        if jumlah <= 0:
            return False, "Jumlah harus lebih dari 0."

        if self.mode == "service" and self.inventaris_srv:
            try:
                if mode == "tambah":
                    pesan = self.inventaris_srv.tambah_stok(kode, jumlah)
                else:
                    pesan = self.inventaris_srv.kurangi_stok(kode, jumlah)
                return True, pesan
            except Exception as e:
                return False, str(e)

        idx = self._cari_index(kode)
        if idx is None:
            return False, f"Barang ID {kode} tidak ditemukan."

        item = self._inventaris[idx]
        if mode == "tambah":
            item["stok"] = int(item["stok"]) + jumlah
            pesan = f"Stok {item['nama']} berhasil ditambah. Total: {item['stok']}"
        else:
            sisa = int(item["stok"]) - jumlah
            if sisa < 0:
                return False, f"Stok {item['nama']} tidak mencukupi."
            item["stok"] = sisa
            pesan = f"Stok {item['nama']} berhasil dikurangi. Sisa: {item['stok']}"
        return True, pesan

    def proses_pesanan_multi_item(
        self,
        nama_customer: str,
        alamat: str,
        items: list[dict],
        saldo_customer: float | None = None,
    ) -> tuple[bool, str, dict | None]:
        if not nama_customer or not str(nama_customer).strip():
            return False, "Nama Customer wajib diisi.", None
        if not alamat or not str(alamat).strip():
            return False, "Alamat wajib diisi.", None
        if not items:
            return False, "Minimal 1 item pesanan.", None

        customer_id_db = "US004"
        saldo_db = None
        if self.mode == "service":
            try:
                from storage.database import Database
                row_cust = Database.select_one(
                    "SELECT user_id, saldo FROM users WHERE role = 'customer' AND LOWER(name) = LOWER(%s) LIMIT 1",
                    (nama_customer.strip(),),
                )
                if not row_cust:
                    row_cust = Database.select_one(
                        "SELECT user_id, saldo FROM users WHERE user_id = %s LIMIT 1",
                        ("US004",),
                    )
                if row_cust:
                    customer_id_db = row_cust["user_id"]
                    saldo_db = float(row_cust.get("saldo") or 0)
            except Exception:
                pass

        saldo = float(
            saldo_customer if saldo_customer is not None
            else (saldo_db if saldo_db is not None else self.user_aktif.get("saldo_customer", 0))
        )

        daftar_inv = {it["kode"]: it for it in self.ambil_daftar_inventaris()}
        total = 0.0
        detail_items: list[dict] = []

        for it in items:
            kode = it.get("kode", "")
            jumlah = int(it.get("jumlah", 0))
            if jumlah <= 0:
                return False, f"Jumlah item '{it.get('nama', kode)}' harus > 0.", None

            inv = daftar_inv.get(kode)
            if inv is None:
                return False, f"Barang '{kode}' tidak ditemukan di inventaris.", None

            if int(inv["stok"]) < jumlah:
                return False, (
                    f"Stok '{inv['nama']}' tidak cukup "
                    f"(tersedia: {inv['stok']}, diminta: {jumlah})."
                ), None

            subtotal = float(inv["harga"]) * jumlah
            total += subtotal
            detail_items.append({
                "kode": kode,
                "nama": inv["nama"],
                "harga": inv["harga"],
                "jumlah": jumlah,
                "subtotal": subtotal,
            })

        if total > saldo:
            return False, (
                f"Saldo Customer tidak mencukupi. "
                f"Total: {format_rupiah(total)}, Saldo: {format_rupiah(saldo)}"
            ), None

        id_pesanan = f"OR{datetime.datetime.now().strftime('%y%m%d%H%M%S')}"
        tanggal = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Proses lewat service jika mode service
        pesan_service = None
        if self.mode == "service" and self.penjualan_srv:
            try:
                customer = Customer(
                    nama_customer,
                    f"{nama_customer.lower().replace(' ', '')}@email.com",
                    "pass123",
                    alamat,
                    saldo,
                )
                customer.user_id = customer_id_db
                pesanan = Pesanan(id_pesanan, customer)
                for d in detail_items:
                    pesanan.tambah_item(
                        ItemBarang(d["kode"], d["nama"], d["harga"], 0, jumlah_dipesan=d["jumlah"])
                    )
                ok, pesan_service = self.penjualan_srv.proses_pesanan(
                    pesanan,
                    supplier_id=self.gudang.supplier_id or "US001",
                    warehouse_id=self.gudang.id_gudang or "WH001",
                )
                if not ok:
                    return False, pesan_service, None
            except Exception as e:
                return False, f"Gagal memproses pesanan ke database: {e}", None
        else:
            # Update stok di memory
            for d in detail_items:
                idx = self._cari_index(d["kode"])
                if idx is not None:
                    self._inventaris[idx]["stok"] = int(self._inventaris[idx]["stok"]) - d["jumlah"]

        self.user_aktif["saldo_customer"] = max(0.0, saldo - total)

        # Catat riwayat
        for d in detail_items:
            self._riwayat.append({
                "tanggal_transaksi": tanggal,
                "id_pesanan": id_pesanan,
                "nama_customer": nama_customer,
                "kode_barang": d["kode"],
                "nama_barang": d["nama"],
                "harga_satuan": d["harga"],
                "jumlah_dipesan": d["jumlah"],
                "subtotal": d["subtotal"],
                "total_transaksi": total,
            })

        pesan = pesan_service or (
            f"Pesanan {id_pesanan} berhasil diproses. Total: {format_rupiah(total)}"
        )
        bukti = {
            "id_pesanan": id_pesanan,
            "tanggal": tanggal,
            "customer": nama_customer,
            "alamat": alamat,
            "items": detail_items,
            "total": total,
            "sisa_saldo": self.user_aktif["saldo_customer"],
            "pesan": pesan,
        }
        return True, pesan, bukti

    def ambil_riwayat_transaksi(self) -> list[dict]:
        if self.mode == "service":
            try:
                from storage.database import Database
                rows = Database.select(
                    """
                    SELECT
                        o.ordered_at          AS tanggal_transaksi,
                        o.order_id            AS id_pesanan,
                        COALESCE(u.name, o.customer_id) AS nama_customer,
                        oi.product_id         AS kode_barang,
                        p.product_name        AS nama_barang,
                        oi.quantity           AS jumlah_dipesan,
                        oi.line_total         AS subtotal,
                        o.total_amount        AS total_transaksi,
                        o.status              AS status
                    FROM order_items oi
                    JOIN orders o   ON oi.order_id = o.order_id
                    JOIN products p ON oi.product_id = p.product_id
                    LEFT JOIN users u ON o.customer_id = u.user_id
                    WHERE o.status != 'cancelled'
                    ORDER BY o.ordered_at DESC
                    """
                )
                return [
                    {
                        "tanggal_transaksi": str(r.get("tanggal_transaksi") or ""),
                        "id_pesanan": r.get("id_pesanan") or "-",
                        "nama_customer": r.get("nama_customer") or "-",
                        "kode_barang": r.get("kode_barang") or "-",
                        "nama_barang": r.get("nama_barang") or "-",
                        "jumlah_dipesan": float(r.get("jumlah_dipesan") or 0),
                        "subtotal": float(r.get("subtotal") or 0),
                        "total_transaksi": float(r.get("total_transaksi") or 0),
                    }
                    for r in rows
                ]
            except Exception:
                pass

        # Fallback memory + CSV bila mode memory atau DB gagal
        data = list(self._riwayat)
        if self.penjualan_repo:
            try:
                csv_data = self.penjualan_repo.ambil_semua_transaksi_csv()
                if csv_data:
                    data = csv_data + data
            except Exception:
                pass
        return data


    def hitung_kpi(self) -> dict[str, Any]:
        inventaris = self.ambil_daftar_inventaris()
        total_sku = len(inventaris)
        total_stok = sum(int(i["stok"]) for i in inventaris)
        nilai_inventaris = sum(float(i["harga"]) * int(i["stok"]) for i in inventaris)
        kritis = [i for i in inventaris if int(i["stok"]) <= self.batas_stok_kritis]

        pendapatan = 0.0
        for r in self.ambil_riwayat_transaksi():
            try:
                pendapatan += float(r.get("subtotal") or r.get("total_transaksi") or 0)
            except (TypeError, ValueError):
                pass

        return {
            "total_sku": total_sku,
            "total_stok": total_stok,
            "nilai_inventaris": nilai_inventaris,
            "jumlah_kritis": len(kritis),
            "pendapatan": pendapatan,
            "saldo_customer": self.user_aktif.get("saldo_customer", 0),
        }

    def ambil_barang_kritis(self) -> list[dict]:
        return [
            dict(i) for i in self.ambil_daftar_inventaris()
            if int(i["stok"]) <= self.batas_stok_kritis
        ]

    def buat_teks_laporan(self, mode: str = "semua") -> str:
        lines = []
        sekarang = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lines.append("=" * 60)
        lines.append("  LAPORAN STOK — FOOD SUPPLIER APP")
        lines.append(f"  Waktu cetak : {sekarang}")
        lines.append(f"  Mode        : {'Stok Kritis' if mode == 'kritis' else 'Seluruh Stok'}")
        lines.append(f"  Sumber data : {self.mode}")
        lines.append("=" * 60)

        data = self.ambil_barang_kritis() if mode == "kritis" else self.ambil_daftar_inventaris()
        if not data:
            lines.append("\n  (Tidak ada data)")
        else:
            lines.append(f"\n  {'Kode':<8} {'Nama':<22} {'Jenis':<14} {'Stok':>6} {'Harga':>12}")
            lines.append("  " + "-" * 66)
            for i in data:
                lines.append(
                    f"  {i['kode']:<8} {i['nama']:<22} {i['jenis']:<14} "
                    f"{i['stok']:>6} {format_rupiah(i['harga']):>12}"
                )
        lines.append("\n" + "=" * 60)
        return "\n".join(lines)

    def ambil_barang_mendekati_kadaluarsa(self, hari: int = 14) -> list[dict]:
        hari_ini = datetime.date.today()
        hasil = []
        for item in self.ambil_daftar_inventaris():
            tgl_str = item.get("kadaluarsa") or ""
            try:
                tgl = datetime.date.fromisoformat(str(tgl_str)[:10])
                sisa = (tgl - hari_ini).days
                copy = dict(item)
                copy["sisa_hari"] = sisa
                if sisa < 0:
                    copy["status_kadaluarsa"] = "Sudah lewat"
                elif sisa <= 7:
                    copy["status_kadaluarsa"] = "Kritis"
                elif sisa <= hari:
                    copy["status_kadaluarsa"] = "Mendekati"
                else:
                    copy["status_kadaluarsa"] = "Aman"
                if sisa <= hari:
                    hasil.append(copy)
            except (ValueError, TypeError):
                continue
        hasil.sort(key=lambda x: x.get("sisa_hari", 999))
        return hasil

    def ringkasan_pendapatan(self) -> dict[str, Any]:
        riwayat = self.ambil_riwayat_transaksi()
        total = 0.0
        per_hari: dict[str, float] = {}
        seen_id: set[str] = set()
        jumlah_transaksi = 0

        for r in riwayat:
            try:
                sub = float(r.get("subtotal") or 0)
                tgl = str(r.get("tanggal_transaksi") or r.get("tanggal") or "")[:10]
                id_p = str(r.get("id_pesanan") or "")
                total += sub
                per_hari[tgl] = per_hari.get(tgl, 0.0) + sub
                if id_p and id_p not in seen_id:
                    seen_id.add(id_p)
                    jumlah_transaksi += 1
            except (TypeError, ValueError):
                continue

        return {
            "total_pendapatan": total,
            "jumlah_transaksi": jumlah_transaksi or len(riwayat),
            "per_hari": dict(sorted(per_hari.items())),
            "riwayat": riwayat,
        }


    def prediksi_tren_7_hari(self) -> dict[str, Any]:
        ringkasan = self.ringkasan_pendapatan()
        per_hari = list(ringkasan["per_hari"].values())
        rata = sum(per_hari) / len(per_hari) if per_hari else 0.0
        sumber = "postgresql-historis" if self.mode == "service" and per_hari else "fallback-riwayat"

        # Hitung slope sederhana dari data historis harian jika >= 2 hari
        slope = 0.0
        if len(per_hari) >= 2:
            n = len(per_hari)
            x_mean = (n - 1) / 2.0
            y_mean = rata
            denom = sum((i - x_mean) ** 2 for i in range(n))
            if denom > 0:
                slope = sum((i - x_mean) * (y - y_mean) for i, y in enumerate(per_hari)) / denom

        basis = rata if rata > 0 else 150_000.0
        prediksi = []
        hari_ini = datetime.date.today()
        n_hist = len(per_hari)
        for i in range(1, 8):
            tgl = hari_ini + datetime.timedelta(days=i)
            if n_hist >= 2:
                nilai = max(0.0, rata + slope * (n_hist - 1 + i - (n_hist - 1) / 2.0))
            else:
                nilai = basis * (0.92 + 0.02 * i)
            prediksi.append({"tanggal": tgl.isoformat(), "prediksi": round(nilai, 0)})
        return {
            "sumber": sumber,
            "preview_prediksi_7_hari": prediksi,
            "rata_historis": rata,
        }


    def edit_barang(
        self,
        kode: str,
        nama: str | None = None,
        harga: float | None = None,
        stok: int | None = None,
        tanggal_kadaluarsa: str | None = None,
    ) -> tuple[bool, str]:
        """Edit data barang di inventaris (seller)."""
        if harga is not None and float(harga) <= 0:
            return False, "Harga harus > 0."
        if stok is not None and int(stok) < 0:
            return False, "Stok tidak boleh negatif."

        if self.mode == "service" and self.inventaris_srv:
            try:
                barang = self.inventaris_srv.repository.cari_barang_by_id(kode)
                if not barang:
                    return False, f"Barang {kode} tidak ditemukan di database."
                if nama is not None and str(nama).strip():
                    barang.nama = str(nama).strip()
                if harga is not None:
                    barang.harga = float(harga)
                if stok is not None:
                    barang.stok = int(stok)
                if tanggal_kadaluarsa is not None and str(tanggal_kadaluarsa).strip():
                    if hasattr(barang, "tanggal_kadaluarsa"):
                        barang.tanggal_kadaluarsa = str(tanggal_kadaluarsa).strip()
                self.inventaris_srv.update_barang(barang)
                return True, f"Barang '{barang.nama}' berhasil diperbarui."
            except Exception as e:
                return False, f"Gagal memperbarui barang di database: {e}"

        idx = self._cari_index(kode)
        if idx is None:
            return False, f"Barang {kode} tidak ditemukan."
        item = self._inventaris[idx]
        if nama is not None and str(nama).strip():
            item["nama"] = str(nama).strip()
        if harga is not None:
            item["harga"] = float(harga)
        if stok is not None:
            item["stok"] = int(stok)
        if tanggal_kadaluarsa is not None and str(tanggal_kadaluarsa).strip():
            item["kadaluarsa"] = str(tanggal_kadaluarsa).strip()
        return True, f"Barang '{item['nama']}' berhasil diperbarui."

    def ambil_pesanan_masuk(self) -> list[dict]:
        """Pesanan dari customer (gabungan PostgreSQL + shared store)."""
        from gui.order_store import load_orders
        from pathlib import Path
        data_dir = Path(__file__).resolve().parents[2] / "data"
        json_rows = load_orders(data_dir)

        db_rows: list[dict] = []
        if self.mode == "service" and self.order_repo is not None and hasattr(self.order_repo, "ambil_semua_order"):
            try:
                db_rows = self.order_repo.ambil_semua_order() or []
            except Exception:
                db_rows = []

        if not db_rows:
            return json_rows
        if not json_rows:
            return db_rows

        # Gabungkan by order_id: pertahankan status lebih spesifik dari order_store bila ada
        by_id: dict[str, dict] = {}
        for r in db_rows:
            oid = str(r.get("order_id") or r.get("order_code") or "")
            if oid:
                by_id[oid] = dict(r)
        for r in json_rows:
            oid = str(r.get("order_id") or r.get("order_code") or "")
            if oid:
                by_id[oid] = dict(r)
        merged = list(by_id.values())
        merged.sort(key=lambda x: str(x.get("updated_at") or x.get("ordered_at") or ""), reverse=True)
        return merged

    def update_status_pesanan(self, order_id: str, status: str, note: str = "") -> tuple[bool, str]:
        """
        Acc / Pesanan di Antar / Tolak.
        Sinkron: shared JSON (GUI realtime) + PostgreSQL bila ada.
        """
        from gui.order_store import update_status, upsert_order
        from pathlib import Path
        data_dir = Path(__file__).resolve().parents[2] / "data"

        ok, msg, _ = update_status(order_id, status, folder=data_dir, note=note)

        # Jika order berasal dari PostgreSQL dan belum ada di order_store, seed dulu lalu update
        if not ok and self.mode == "service" and self.order_repo is not None:
            try:
                db_order = self.order_repo.cari_order_detail(order_id)
                if db_order:
                    upsert_order(
                        {
                            "order_id": db_order["order_id"],
                            "order_code": db_order.get("order_code") or db_order["order_id"],
                            "customer_id": db_order.get("customer_id"),
                            "status": str(db_order.get("status") or "pending").lower(),
                            "ordered_at": str(db_order.get("ordered_at") or ""),
                            "shipping_address": db_order.get("shipping_address") or "-",
                            "total_amount": float(db_order.get("total_amount") or 0),
                            "items": [
                                {
                                    "kode": it.get("product_id"),
                                    "nama": it.get("product_name"),
                                    "jumlah": float(it.get("quantity") or 0),
                                    "harga": float(it.get("unit_price_snapshot") or 0),
                                    "subtotal": float(it.get("line_total") or 0),
                                }
                                for it in (db_order.get("items") or [])
                            ],
                        },
                        folder=data_dir,
                    )
                    ok, msg, _ = update_status(order_id, status, folder=data_dir, note=note)
            except Exception:
                pass

        # sinkron DB jika repository tersedia
        if ok and self.order_repo is not None and hasattr(self.order_repo, "update_status_order"):
            try:
                self.order_repo.update_status_order(order_id, status)
            except Exception:
                pass

        return ok, msg


def format_rupiah(nominal: int | float) -> str:


    return f"Rp{int(nominal):,}".replace(",", ".")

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
    from repositories.penjualan_repository import PenjualanRepository
    from services.inventaris_service import InventarisService
    from services.layanan_penjualan import LayananPenjualan
    from services.laporan_service import LaporanService
    _HAS_BACKEND = True
except Exception:
    _HAS_BACKEND = False
    InventarisRepository = None  
    PenjualanRepository = None  
    InventarisService = None  
    LayananPenjualan = None  
    LaporanService = None  

try:
    from services.ai_services import AIServices
except Exception:
    AIServices = None  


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
            "G0001",
            "Gudang Pusat",
            supplier_id="SUP001",
            address="Surabaya",
            phone="081234567890",
        )

        # Coba inisialisasi backend service
        self.repo = None
        self.penjualan_repo = None
        self.inventaris_srv = None
        self.penjualan_srv = None
        self.laporan_srv = None
        self.ai_srv = None

        if _HAS_BACKEND:
            try:
                from storage.database import Database
                if Database.is_available():
                    self.repo = InventarisRepository()
                    self.penjualan_repo = PenjualanRepository()
                    self.inventaris_srv = InventarisService(self.repo)
                    self.penjualan_srv = LayananPenjualan(self.repo)
                    self.laporan_srv = LaporanService(self.repo)
                    try:
                        self.repo.tambah_gudang(self.gudang)
                    except Exception:
                        pass
                    self.mode = "service"
                else:
                    self.mode = "memory"
            except Exception:
                self.mode = "memory"

        if AIServices is not None:
            try:
                self.ai_srv = AIServices()
            except Exception:
                self.ai_srv = None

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
        if not kode or len(str(kode).strip()) < 3:
            return False, "Kode barang minimal 3 karakter."
        if not nama or not str(nama).strip():
            return False, "Nama barang tidak boleh kosong."
        if not isinstance(harga, (int, float)) or harga <= 0:
            return False, "Harga harus angka > 0."
        if not isinstance(stok, int) or stok < 0:
            return False, "Stok harus bilangan bulat ≥ 0."
        if self._cari_index(kode) is not None:
            return False, f"Kode '{kode}' sudah ada di inventaris."

        item = {
            "kode": kode.strip(),
            "nama": nama.strip(),
            "jenis": jenis if "Bahan" in jenis else f"Bahan {jenis}",
            "stok": int(stok),
            "harga": float(harga),
            "kadaluarsa": tanggal_kadaluarsa or "-",
            "satuan": satuan or "pcs",
        }

        # Coba lewat service
        if self.mode == "service" and self.inventaris_srv:
            try:
                if "Mentah" in item["jenis"]:
                    obj = BarangMentah(kode, nama, harga, stok, tanggal_kadaluarsa, satuan)
                else:
                    tj = tanggal_jadi or datetime.date.today().isoformat()
                    obj = BarangJadi(kode, nama, harga, stok, tj, tanggal_kadaluarsa)
                pesan = self.inventaris_srv.tambah_barang_baru(self.gudang, obj)
                self._inventaris.append(item)
                return True, pesan
            except Exception as e:
                # Fallback memory
                self._inventaris.append(item)
                return True, f"Barang '{nama}' ditambahkan (mode memory). Catatan: {e}"

        self._inventaris.append(item)
        return True, f"Barang '{nama}' berhasil ditambahkan ke inventaris."

    def update_stok(self, kode: str, jumlah: int, mode: str = "tambah") -> tuple[bool, str]:
        if jumlah <= 0:
            return False, "Jumlah harus lebih dari 0."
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

        # Sinkron ke service jika ada
        if self.mode == "service" and self.inventaris_srv:
            try:
                if mode == "tambah":
                    self.inventaris_srv.tambah_stok(kode, jumlah)
                else:
                    self.inventaris_srv.kurangi_stok(kode, jumlah)
            except Exception:
                pass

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

        saldo = float(
            saldo_customer if saldo_customer is not None
            else self.user_aktif.get("saldo_customer", 0)
        )

        total = 0.0
        detail_items: list[dict] = []

        for it in items:
            kode = it.get("kode", "")
            jumlah = int(it.get("jumlah", 0))
            if jumlah <= 0:
                return False, f"Jumlah item '{it.get('nama', kode)}' harus > 0.", None

            idx = self._cari_index(kode)
            if idx is None:
                return False, f"Barang '{kode}' tidak ditemukan di inventaris.", None

            inv = self._inventaris[idx]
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

        id_pesanan = f"P{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
        tanggal = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Proses lewat service jika memungkinkan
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
                pesanan = Pesanan(id_pesanan, customer)
                for d in detail_items:
                    pesanan.tambah_item(
                        ItemBarang(d["kode"], d["nama"], d["harga"], 0, jumlah_dipesan=d["jumlah"])
                    )
                ok, pesan_service = self.penjualan_srv.proses_pesanan(pesanan)
                if not ok:
                    return False, pesan_service, None
            except Exception as e:
                pesan_service = f"(service: {e})"

        # Update stok di memory (sumber kebenaran tampilan GUI)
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
        # Gabungkan memory + CSV bila ada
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
        if self.ai_srv is not None:
            try:
                return self.ai_srv.prediksi_tren_penjualan_7_hari(gunakan_postgres=False)
            except Exception as e:
                return {"error": str(e), "preview_prediksi_7_hari": []}

        ringkasan = self.ringkasan_pendapatan()
        per_hari = list(ringkasan["per_hari"].values())
        rata = sum(per_hari) / len(per_hari) if per_hari else 150_000.0
        prediksi = []
        hari_ini = datetime.date.today()
        for i in range(1, 8):
            tgl = hari_ini + datetime.timedelta(days=i)
            nilai = rata * (0.92 + 0.02 * i)
            prediksi.append({"tanggal": tgl.isoformat(), "prediksi": round(nilai, 0)})
        return {
            "sumber": "fallback-riwayat",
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
        idx = self._cari_index(kode)
        if idx is None:
            return False, f"Barang {kode} tidak ditemukan."
        item = self._inventaris[idx]
        if nama is not None and str(nama).strip():
            item["nama"] = str(nama).strip()
        if harga is not None:
            if float(harga) <= 0:
                return False, "Harga harus > 0."
            item["harga"] = float(harga)
        if stok is not None:
            if int(stok) < 0:
                return False, "Stok tidak boleh negatif."
            item["stok"] = int(stok)
        if tanggal_kadaluarsa is not None and str(tanggal_kadaluarsa).strip():
            item["kadaluarsa"] = str(tanggal_kadaluarsa).strip()

        # Sinkron ke service/DB jika tersedia
        if self.mode == "service" and self.inventaris_srv:
            try:
                barang = self.inventaris_srv.repository.cari_barang_by_id(kode)
                if barang:
                    barang.nama = item["nama"]
                    barang.harga = item["harga"]
                    barang.stok = item["stok"]
                    if hasattr(barang, "tanggal_kadaluarsa"):
                        barang.tanggal_kadaluarsa = item.get("kadaluarsa")
                    self.inventaris_srv.update_barang(barang)
            except Exception:
                pass
        return True, f"Barang '{item['nama']}' berhasil diperbarui."

    def ambil_pesanan_masuk(self) -> list[dict]:
        """Pesanan dari customer (shared store + fallback DB/API)."""
        from gui.order_store import load_orders
        from pathlib import Path
        data_dir = Path(__file__).resolve().parents[2] / "data"
        rows = load_orders(data_dir)
        if rows:
            return rows
        # fallback PostgreSQL
        try:
            if getattr(self, "order_repo", None) is not None and hasattr(self.order_repo, "ambil_semua_order"):
                return self.order_repo.ambil_semua_order() or []
        except Exception:
            pass
        return []

    def update_status_pesanan(self, order_id: str, status: str, note: str = "") -> tuple[bool, str]:
        """
        Acc / Pesanan di Antar / Tolak.
        Sinkron: shared JSON (GUI realtime) + PostgreSQL bila ada.
        """
        from gui.order_store import update_status
        from pathlib import Path
        data_dir = Path(__file__).resolve().parents[2] / "data"

        ok, msg, _ = update_status(order_id, status, folder=data_dir, note=note)

        # sinkron DB jika repository tersedia
        if ok:
            try:
                repo = getattr(self, "order_repo", None)
                if repo is not None and hasattr(repo, "update_status_order"):
                    repo.update_status_order(order_id, status)
            except Exception:
                pass
            # opsional HTTP API
            try:
                api = getattr(self, "api_base_url", None) or getattr(self, "base_url", None)
                if api:
                    import json
                    import urllib.request
                    payload = json.dumps({"status": status, "note": note, "actor": "seller"}).encode("utf-8")
                    req = urllib.request.Request(
                        f"{str(api).rstrip('/')}/orders/{order_id}/status",
                        data=payload,
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    urllib.request.urlopen(req, timeout=5)
            except Exception:
                pass

        return ok, msg


def format_rupiah(nominal: int | float) -> str:


    return f"Rp{int(nominal):,}".replace(",", ".")

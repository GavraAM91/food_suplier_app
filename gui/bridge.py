import os
from datetime import datetime
import requests

from models.bahan_jadi import BarangJadi
from models.bahan_mentah import BarangMentah
from repositories.inventaris_repository import InventarisRepository
from repositories.order_repository import OrderRepository
from repositories.user_repository import UserRepository
from services.inventaris_service import InventarisService
from services.layanan_penjualan import LayananPenjualan
from storage.csv_storage import CSVStorage
from storage.database import Database
from storage.json_storage import JsonStorage
from utils.formatter import format_tanggal_id
from utils.validasi import validasi_email, validasi_nama_pengguna


class _LocalInventarisAdapter(InventarisRepository):
    """Adapter runtime berbasis JsonStorage saat PostgreSQL offline pada mode standalone."""

    SEED_PRODUCTS = [
        {
            "kode": "B001",
            "nama": "Beras Premium",
            "jenis": "bahan_mentah",
            "harga": 72000,
            "stok": 40,
            "satuan": "5 kg",
            "tanggal_kadaluarsa": "2027-06-01",
        },
        {
            "kode": "B002",
            "nama": "Minyak Goreng",
            "jenis": "bahan_mentah",
            "harga": 36000,
            "stok": 35,
            "satuan": "2 L",
            "tanggal_kadaluarsa": "2027-03-15",
        },
        {
            "kode": "B003",
            "nama": "Telur Ayam",
            "jenis": "bahan_mentah",
            "harga": 28000,
            "stok": 25,
            "satuan": "1 kg",
            "tanggal_kadaluarsa": "2026-12-28",
        },
        {
            "kode": "B004",
            "nama": "Tepung Terigu",
            "jenis": "bahan_mentah",
            "harga": 14000,
            "stok": 50,
            "satuan": "1 kg",
            "tanggal_kadaluarsa": "2027-04-10",
        },
        {
            "kode": "B005",
            "nama": "Gula Pasir",
            "jenis": "bahan_mentah",
            "harga": 17500,
            "stok": 45,
            "satuan": "1 kg",
            "tanggal_kadaluarsa": "2027-09-01",
        },
        {
            "kode": "BJ01",
            "nama": "Roti Tawar",
            "jenis": "bahan_jadi",
            "harga": 15000,
            "stok": 20,
            "satuan": "1 pcs",
            "tanggal_jadi": "2026-12-08",
            "tanggal_kadaluarsa": "2026-12-15",
        },
    ]

    def __init__(self, folder_data: str = "data"):
        super().__init__()
        self.storage = JsonStorage(folder_data=folder_data)
        self.filename = "local_products.json"
        if not self.storage.baca(self.filename, default=self.SEED_PRODUCTS):
            self.storage.simpan(self.filename, self.SEED_PRODUCTS)

    def _rows(self) -> list[dict]:
        rows = self.storage.baca(self.filename, default=self.SEED_PRODUCTS)
        return rows if isinstance(rows, list) else list(self.SEED_PRODUCTS)

    def _to_model(self, row: dict):
        if row.get("jenis") == "bahan_jadi":
            b = BarangJadi(
                kode=row["kode"],
                nama=row["nama"],
                harga=float(row["harga"]),
                stok=float(row["stok"]),
                tanggal_jadi=row.get("tanggal_jadi", ""),
                tanggal_kadaluarsa=row.get("tanggal_kadaluarsa", ""),
            )
            b.satuan = row.get("satuan", "pcs")
            return b
        return BarangMentah(
            kode=row["kode"],
            nama=row["nama"],
            harga=float(row["harga"]),
            stok=float(row["stok"]),
            tanggal_kadaluarsa=row.get("tanggal_kadaluarsa", ""),
            satuan=row.get("satuan", "pcs"),
        )

    def semua_barang(self):
        return [self._to_model(r) for r in self._rows()]

    def ambil_semua_barang(self):
        return self.semua_barang()

    def cari_barang_by_id(self, kode_barang):
        for r in self._rows():
            if r.get("kode") == kode_barang:
                return self._to_model(r)
        return None

    def update_barang(self, barang):
        rows = self._rows()
        for r in rows:
            if r.get("kode") == barang.kode:
                r["nama"] = barang.nama
                r["harga"] = float(barang.harga)
                r["stok"] = float(barang.stok)
                self.storage.simpan(self.filename, rows)
                return True
        return False


class SharedBridge:
    """
    Shared GUI Bridge / API Client.
    Satu-satunya gerbang komunikasi antara gui/customer/ dan backend.
    """

    DEFAULT_PROFILE = {
        "user_id": "US004",
        "nama": "Warung Makan Bu Tini",
        "email": "customer1@octafood.id",
        "phone": "081234560004",
        "address": "Jl. Gayungsari Barat No. 18, Surabaya",
        "role": "Customer",
        "saldo": 2000000.0,
    }

    def __init__(
        self,
        api_base_url: str | None = None,
        customer_id: str | None = None,
        active_user: dict | None = None,
        folder_data: str = "data",
        on_logout_callback=None,
        timeout_sec: float = 6.0,
    ):
        self.api_base_url = (api_base_url or os.getenv("OCTA_API_URL", "")).rstrip("/")
        self.folder_data = folder_data
        self.on_logout_callback = on_logout_callback
        self.timeout_sec = timeout_sec

        self.json_storage = JsonStorage(folder_data=folder_data)
        self.csv_storage = CSVStorage(folder_data=folder_data)

        if active_user:
            self.customer_id = str(active_user.get("user_id") or customer_id or self.DEFAULT_PROFILE["user_id"])
            self._seed_active_profile(active_user)
        else:
            self.customer_id = str(customer_id or self.DEFAULT_PROFILE["user_id"])

        self.mode = "http_api" if self.api_base_url else self._detect_local_or_db_mode()

        if self.mode == "postgresql":
            self.inventaris_repo = InventarisRepository()
            self.user_repo = UserRepository()
            self.order_repo = OrderRepository()
            self.inventaris_service = InventarisService(self.inventaris_repo)
            self.penjualan_service = LayananPenjualan(self.inventaris_repo, self.order_repo)
        else:
            self.inventaris_repo = _LocalInventarisAdapter(folder_data=folder_data)
            self.user_repo = None
            self.order_repo = None
            self.inventaris_service = InventarisService(self.inventaris_repo)
            self.penjualan_service = LayananPenjualan(self.inventaris_repo)

    def _detect_local_or_db_mode(self) -> str:
        # Otomatis gunakan PostgreSQL jika tersedia, kecuali OCTA_FORCE_DB=0/false
        import os as _os
        force_db = _os.getenv("OCTA_FORCE_DB", "").strip().lower()
        if force_db in ("0", "false", "no"):
            return "local_service"
        if Database.is_available():
            try:
                InventarisRepository().ambil_semua_barang()
                return "postgresql"
            except Exception:
                return "local_service"
        return "local_service"

    def _seed_active_profile(self, active_user: dict):
        profile = {
            "user_id": self.customer_id,
            "nama": active_user.get("name") or active_user.get("nama") or self.DEFAULT_PROFILE["nama"],
            "email": active_user.get("email") or self.DEFAULT_PROFILE["email"],
            "phone": active_user.get("phone") or self.DEFAULT_PROFILE["phone"],
            "address": active_user.get("address") or active_user.get("alamat") or self.DEFAULT_PROFILE["address"],
            "role": active_user.get("role") or "Customer",
            "saldo": float(
                active_user["saldo"]
                if active_user.get("saldo") is not None
                else self.DEFAULT_PROFILE["saldo"]
            ),
        }
        self.json_storage.simpan("customer_profile.json", profile)

    def _headers(self) -> dict:
        return {"X-Customer-Id": self.customer_id}

    def _http_request(self, method: str, path: str, json_body: dict | None = None) -> dict:
        url = f"{self.api_base_url}{path}"
        try:
            resp = requests.request(
                method, url, json=json_body, headers=self._headers(), timeout=self.timeout_sec
            )
            payload = resp.json() if resp.content else {}
            if resp.status_code >= 400:
                detail = payload.get("detail") or payload.get("message") or f"Kesalahan server ({resp.status_code})"
                return {"ok": False, "message": str(detail), "data": None}
            return {"ok": True, "message": "OK", "data": payload.get("data", payload)}
        except requests.Timeout:
            return {"ok": False, "message": "Koneksi ke server habis waktu (timeout). Silakan coba lagi.", "data": None}
        except requests.ConnectionError:
            return {"ok": False, "message": "Tidak dapat terhubung ke server backend.", "data": None}
        except ValueError:
            return {"ok": False, "message": "Respons server tidak valid.", "data": None}
        except Exception:
            return {"ok": False, "message": "Terjadi kesalahan saat menghubungi backend.", "data": None}

    # ------------------------------------------------------------------
    # KONTRAK BRIDGE CUSTOMER
    # ------------------------------------------------------------------
    def get_products(self) -> dict:
        if self.mode == "http_api":
            res = self._http_request("GET", "/barang")
            if not res["ok"]:
                return res
            items = res["data"] if isinstance(res["data"], list) else []
            return {"ok": True, "message": "Katalog dimuat.", "data": items}

        try:
            daftar = self.inventaris_service.ambil_semua_barang() or []
            items = [
                {
                    "kode": b.kode,
                    "nama": b.nama,
                    "harga": float(b.harga),
                    "stok": float(b.stok),
                    "unit": getattr(b, "satuan", "pcs") or "pcs",
                    "jenis": "Bahan Mentah" if isinstance(b, BarangMentah) else "Bahan Jadi",
                }
                for b in daftar
            ]
            return {"ok": True, "message": "Katalog dimuat.", "data": items}
        except Exception:
            return {"ok": False, "message": "Gagal memuat daftar produk dari backend.", "data": []}

    def get_customer_profile(self) -> dict:
        if self.mode == "http_api":
            return self._http_request("GET", f"/customer/{self.customer_id}/profile")

        if self.mode == "postgresql" and self.user_repo is not None:
            try:
                user = self.user_repo.cari_dengan_id(self.customer_id)
                if not user:
                    return {"ok": False, "message": "Profil Customer tidak ditemukan.", "data": None}
                return {
                    "ok": True,
                    "message": "OK",
                    "data": {
                        "user_id": user.get("user_id"),
                        "nama": user.get("name", ""),
                        "email": user.get("email", ""),
                        "phone": user.get("phone", ""),
                        "address": user.get("address", ""),
                        "role": str(user.get("role", "Customer")).capitalize(),
                        "saldo": float(
                            user["saldo"]
                            if user.get("saldo") is not None
                            else self.DEFAULT_PROFILE["saldo"]
                        ),
                    },
                }
            except Exception:
                return {"ok": False, "message": "Gagal mengambil profil dari database.", "data": None}

        data = self.json_storage.baca("customer_profile.json", default=self.DEFAULT_PROFILE)
        return {"ok": True, "message": "OK", "data": data}

    def update_customer_profile(self, payload: dict) -> dict:
        if self.mode == "http_api":
            return self._http_request("PUT", f"/customer/{self.customer_id}/profile", json_body=payload)

        nama = (payload.get("nama") or "").strip()
        email = (payload.get("email") or "").strip()
        phone = (payload.get("phone") or "").strip()
        try:
            validasi_nama_pengguna(nama)
            validasi_email(email)
        except ValueError as e:
            return {"ok": False, "message": str(e), "data": None}
        if len(phone) < 8:
            return {"ok": False, "message": "Nomor telepon minimal 8 digit.", "data": None}

        if self.mode == "postgresql" and self.user_repo is not None:
            try:
                self.user_repo.update_profil(self.customer_id, nama, email, phone)
                return self.get_customer_profile()
            except Exception:
                return {"ok": False, "message": "Gagal menyimpan perubahan profil.", "data": None}

        prof = self.json_storage.baca("customer_profile.json", default=self.DEFAULT_PROFILE)
        prof["nama"] = nama
        prof["email"] = email
        prof["phone"] = phone
        self.json_storage.simpan("customer_profile.json", prof)
        return {"ok": True, "message": "Profil berhasil diperbarui.", "data": prof}

    def update_customer_address(self, payload: dict) -> dict:
        if self.mode == "http_api":
            return self._http_request("PUT", f"/customer/{self.customer_id}/address", json_body=payload)

        addr = (payload.get("address") or "").strip()
        if len(addr) < 5:
            return {"ok": False, "message": "Alamat akun minimal 5 karakter.", "data": None}

        if self.mode == "postgresql" and self.user_repo is not None:
            try:
                self.user_repo.update_alamat(self.customer_id, addr)
                return {"ok": True, "message": "Alamat akun diperbarui.", "data": {"address": addr}}
            except Exception:
                return {"ok": False, "message": "Gagal memperbarui alamat akun.", "data": None}

        prof = self.json_storage.baca("customer_profile.json", default=self.DEFAULT_PROFILE)
        prof["address"] = addr
        self.json_storage.simpan("customer_profile.json", prof)
        return {"ok": True, "message": "Alamat akun diperbarui.", "data": {"address": addr}}

    def checkout(self, payload: dict) -> dict:
        body = {
            "customer_id": self.customer_id,
            "shipping_address": (payload.get("shipping_address") or "").strip(),
            "items": payload.get("items", []),
            "idempotency_key": payload.get("idempotency_key"),
        }
        if self.mode == "http_api":
            return self._http_request("POST", "/orders/checkout", json_body=body)


        # Checkout lokal: digunakan ketika PostgreSQL tidak aktif.
        if self.mode != "postgresql":
            prof_res = self.get_customer_profile()

            if not prof_res["ok"] or not prof_res["data"]:
                return {
                    "ok": False,
                    "message": "Profil Customer tidak ditemukan.",
                    "data": None,
                }

            if not body["shipping_address"] or not body["items"]:
                return {
                    "ok": False,
                    "message": "Alamat atau keranjang masih kosong.",
                    "data": None,
                }

            profile = prof_res["data"]
            orders = self.json_storage.baca(
                "customer_orders.json", default=[]
            )

            if not isinstance(orders, list):
                orders = []

            # Cegah transaksi lokal tercatat dua kali.
            for order in orders:
                if (
                    order.get("customer_id") == self.customer_id
                    and order.get("idempotency_key")
                    == body["idempotency_key"]
                ):
                    return {
                        "ok": True,
                        "message": "Pesanan sudah pernah diproses.",
                        "data": order,
                    }

            # Validasi seluruh produk sebelum stok dikurangi.
            detail_items = []
            total = 0

            for item in body["items"]:
                kode = str(item.get("kode", "")).strip()
                jumlah = float(item.get("jumlah", 0))

                if not kode or jumlah <= 0:
                    return {
                        "ok": False,
                        "message": "Jumlah atau kode produk tidak valid.",
                        "data": None,
                    }

                barang = self.inventaris_repo.cari_barang_by_id(kode)

                if not barang:
                    return {
                        "ok": False,
                        "message": f"Produk {kode} tidak ditemukan.",
                        "data": None,
                    }

                if barang.stok < jumlah:
                    return {
                        "ok": False,
                        "message": f"Stok {barang.nama} tidak mencukupi.",
                        "data": None,
                    }

                subtotal = float(barang.harga) * jumlah
                total += subtotal

                detail_items.append({
                    "barang": barang,
                    "kode": kode,
                    "nama": barang.nama,
                    "jumlah": jumlah,
                    "harga": float(barang.harga),
                    "subtotal": subtotal,
                })

            saldo = float(profile.get("saldo", 0) or 0)

            if saldo < total:
                return {
                    "ok": False,
                    "message": "Saldo Customer tidak mencukupi.",
                    "data": None,
                }

            # Semua validasi lolos, baru kurangi stok.
            for item in detail_items:
                barang = item["barang"]
                barang.kurangi_stok(item["jumlah"])
                self.inventaris_repo.update_barang(barang)

            profile["saldo"] = saldo - total
            self.json_storage.simpan(
                "customer_profile.json", profile
            )

            order_record = {
                "order_id": "LOCAL-" + body["idempotency_key"][:12],
                "order_code": "OCTA-" + body["idempotency_key"][:12].upper(),
                "customer_id": self.customer_id,
                "idempotency_key": body["idempotency_key"],
                "status": "pending",
                "ordered_at": format_tanggal_id(datetime.now()),
                "shipping_address": body["shipping_address"],
                "total_amount": total,
                "sisa_saldo": profile["saldo"],
                "items": [
                    {
                        "kode": item["kode"],
                        "nama": item["nama"],
                        "jumlah": item["jumlah"],
                        "harga": item["harga"],
                        "subtotal": item["subtotal"],
                    }
                    for item in detail_items
                ],
            }

            orders.insert(0, order_record)
            self.json_storage.simpan("customer_orders.json", orders)
            self.json_storage.simpan("shared_orders.json", orders)
            try:
                from gui.order_store import upsert_order
                upsert_order(order_record, getattr(self, "folder_data", None))
            except Exception:
                pass

            return {
                "ok": True,
                "message": "Pesanan berhasil dibuat.",
                "data": order_record,
            }
        
        prof_res = self.get_customer_profile()
        if not prof_res["ok"] or not prof_res["data"]:
            return {"ok": False, "message": "Gagal memverifikasi saldo akun Customer.", "data": None}

        saldo_awal = float(prof_res["data"].get("saldo", 0) or 0)
        try:
            hasil = self.penjualan_service.proses_checkout_customer(
                customer_id=self.customer_id,
                customer_saldo=saldo_awal,
                shipping_address=body["shipping_address"],
                items_payload=body["items"],
                idempotency_key=body["idempotency_key"],
                user_repository=self.user_repo,
            )
        except ValueError as e:
            return {"ok": False, "message": str(e), "data": None}
        except Exception as e:
            return {"ok": False, "message": f"Terjadi kegagalan saat memproses transaksi: {e}", "data": None}

        now_str = format_tanggal_id(datetime.now())
        order_record = {
            "order_id": hasil["order_id"],
            "order_code": hasil["order_code"],
            "customer_id": self.customer_id,
            "status": hasil["status"],
            "ordered_at": now_str,
            "shipping_address": hasil["shipping_address"],
            "total_amount": hasil["total_amount"],
            "sisa_saldo": hasil["sisa_saldo"],
            "items": hasil["items"],
        }

        if self.mode == "postgresql":
            try:
                from gui.order_store import upsert_order
                upsert_order(order_record, getattr(self, "folder_data", None))
            except Exception:
                pass
        else:
            prof = prof_res["data"]
            prof["saldo"] = hasil["sisa_saldo"]
            self.json_storage.simpan("customer_profile.json", prof)

            orders = self.json_storage.baca("customer_orders.json", default=[])
            if not isinstance(orders, list):
                orders = []
            orders.insert(0, order_record)
            self.json_storage.simpan("customer_orders.json", orders)
            self.json_storage.simpan("shared_orders.json", orders)
            try:
                from gui.order_store import upsert_order
                upsert_order(order_record, getattr(self, "folder_data", None))
            except Exception:
                pass

        return {"ok": True, "message": "Pesanan berhasil dibuat.", "data": order_record}

    def get_customer_orders(self) -> dict:
        if self.mode == "http_api":
            return self._http_request("GET", f"/orders/customer/{self.customer_id}")
        try:
            from gui.order_store import load_orders
            rows = load_orders(self.folder_data if hasattr(self, "folder_data") else None)
            cid = str(self.customer_id or "")
            mine_json = [r for r in rows if not cid or str(r.get("customer_id", "")) == cid or not r.get("customer_id")]

            if self.mode == "postgresql" and self.order_repo is not None:
                db_rows = self.order_repo.ambil_order_customer(self.customer_id) or []
                by_id: dict[str, dict] = {}
                for r in db_rows:
                    oid = str(r.get("order_id") or r.get("order_code") or "")
                    if oid:
                        row_copy = dict(r)
                        row_copy["ordered_at"] = str(r.get("ordered_at") or "")
                        row_copy["total_amount"] = float(r.get("total_amount") or 0)
                        by_id[oid] = row_copy
                for r in mine_json:
                    oid = str(r.get("order_id") or r.get("order_code") or "")
                    if oid:
                        if oid in by_id:
                            # Pertahankan status spesifik (accepted/shipped/rejected) dari order_store
                            by_id[oid]["status"] = r.get("status") or by_id[oid].get("status")
                            by_id[oid]["updated_at"] = r.get("updated_at") or by_id[oid].get("ordered_at")
                        else:
                            by_id[oid] = dict(r)
                merged = list(by_id.values())
                merged.sort(key=lambda x: str(x.get("updated_at") or x.get("ordered_at") or ""), reverse=True)
                return {"ok": True, "message": "ok", "data": merged}

            return {"ok": True, "message": "ok", "data": mine_json}
        except Exception as e:
            return {"ok": False, "message": str(e), "data": []}

    
    def get_order_detail(self, order_id: str) -> dict:
        if self.mode == "http_api":
            return self._http_request("GET", f"/orders/{order_id}/detail?customer_id={self.customer_id}")

        if self.mode == "postgresql" and self.order_repo is not None:
            try:
                detail = self.order_repo.cari_order_detail(order_id, customer_id=self.customer_id)
                if detail:
                    from gui.order_store import load_orders
                    for o in load_orders(getattr(self, "folder_data", None)):
                        if o.get("order_id") == order_id or o.get("order_code") == order_id:
                            if o.get("status"):
                                detail["status"] = o["status"]
                            break
                    return {"ok": True, "message": "OK", "data": detail}
            except Exception:
                return {"ok": False, "message": "Gagal memuat detail pesanan.", "data": None}

        from gui.order_store import load_orders
        orders = load_orders(getattr(self, "folder_data", None))
        for o in (orders if isinstance(orders, list) else []):
            if (o.get("order_id") == order_id or o.get("order_code") == order_id) and str(o.get("customer_id")) == self.customer_id:
                return {"ok": True, "message": "OK", "data": o}
        return {"ok": False, "message": "Detail pesanan tidak ditemukan.", "data": None}


    def confirm_order_received(self, order_id: str) -> dict:
        """Customer menandai paket sudah diterima (shipped -> completed)."""
        if self.mode == "http_api":
            return self._http_request(
                "POST",
                f"/orders/{order_id}/confirm-received",
                json_body={"customer_id": self.customer_id, "note": "Customer — Paket Diterima"},
            )
        try:
            from gui.order_store import update_status
            ok, msg, data = update_status(
                order_id,
                "completed",
                folder=getattr(self, "folder_data", None),
                note="Customer — Paket Diterima",
            )
            # sinkron PostgreSQL (tetap update DB jika order berasal dari PostgreSQL meski belum ada di JSON)
            if self.mode == "postgresql" and getattr(self, "order_repo", None) is not None:
                try:
                    affected = self.order_repo.update_status_order(order_id, "completed")
                    if not ok and affected > 0:
                        ok = True
                        msg = "Status pesanan menjadi Paket Diterima."
                except Exception:
                    pass
            return {"ok": ok, "message": msg, "data": data}
        except Exception as e:
            return {"ok": False, "message": str(e), "data": None}

    def logout(self) -> dict:
        if self.on_logout_callback:
            self.on_logout_callback()
        return {"ok": True, "message": "Berhasil keluar dari sesi."}

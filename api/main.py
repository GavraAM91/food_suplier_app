import os
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

load_dotenv()

from models import BarangMentah, BarangJadi, Gudang
from repositories import InventarisRepository, UserRepository, OrderRepository
from services import (
    InventarisService,
    LaporanService,
    LayananPenjualan,
    Authentication,
    AiServices,
)
from utils.validasi import validasi_email, validasi_nama_pengguna

app = FastAPI(title="Food Supplier API")

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "")

# Inisialisasi repository & service
inventaris_repo = InventarisRepository()
user_repo = UserRepository()
order_repo = OrderRepository()

inventaris_service = InventarisService(inventaris_repo)
laporan_service = LaporanService(inventaris_repo)
penjualan_service = LayananPenjualan(inventaris_repo, order_repo)
auth_service = Authentication(user_repo)
ai_service = AiServices(inventaris_service, laporan_service, n8n_webhook_url=N8N_WEBHOOK_URL)


# ==============================================================
# SCHEMAS (Pydantic)
# ==============================================================
class SignupRequest(BaseModel):
    nama: str
    email: str
    password: str
    phone: str
    role: str
    address: str


class LoginRequest(BaseModel):
    email: str
    password: str


class BarangBaruRequest(BaseModel):
    kode: str
    nama: str
    harga: float
    stok: float
    jenis: str = "bahan_mentah"  # bahan_mentah | bahan_jadi
    satuan: str = "pcs"
    tanggal_jadi: str = ""
    tanggal_kadaluarsa: str = ""
    warehouse_id: str
    supplier_id: str


class UpdateBarangRequest(BaseModel):
    nama: str
    harga: float
    stok: float


class RekomendasiMasuk(BaseModel):
    ringkasan: str = ""
    rekomendasi: str
    prioritas_restock: list[str] = []


class TriggerN8nRequest(BaseModel):
    pertanyaan: str = "Analisis stok saat ini dan beri rekomendasi restock."
    batas_minimum: int = 10


class UpdateCustomerProfileRequest(BaseModel):
    nama: str
    email: str
    phone: str


class UpdateCustomerAddressRequest(BaseModel):
    address: str


class CheckoutItemRequest(BaseModel):
    kode: str
    jumlah: int


class CheckoutRequest(BaseModel):
    customer_id: str
    shipping_address: str
    items: list[CheckoutItemRequest]
    idempotency_key: str | None = None


@app.get("/")
def root():
    return {"status": "ok", "message": "Food Supplier API berjalan"}


# ==============================================================
# AUTH (LOGIN & SIGNUP)
# ==============================================================
@app.post("/auth/signup")
def signup(body: SignupRequest):
    try:
        user = auth_service.signup(
            nama=body.nama,
            email=body.email,
            password=body.password,
            phone=body.phone,
            role=body.role,
            address=body.address,
        )
        return {"status": "ok", "data": {k: v for k, v in user.items() if k != "password"}}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/auth/login")
def login(body: LoginRequest):
    try:
        user = auth_service.login(body.email, body.password)
        return {"status": "ok", "data": user}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


# ==============================================================
# BARANG (CRUD)
# ==============================================================
@app.get("/barang")
def get_semua_barang():
    daftar = inventaris_service.ambil_semua_barang()
    return [
        {
            "kode": b.kode,
            "nama": b.nama,
            "harga": b.harga,
            "stok": b.stok,
            "unit": getattr(b, "satuan", "pcs"),
            "jenis": "bahan_mentah" if isinstance(b, BarangMentah) else "bahan_jadi",
        }
        for b in daftar
    ]


@app.post("/barang")
def tambah_barang(body: BarangBaruRequest):
    try:
        gudang = Gudang(body.warehouse_id, "Gudang", supplier_id=body.supplier_id)
        if body.jenis == "bahan_jadi":
            barang = BarangJadi(
                body.kode, body.nama, body.harga, body.stok, body.tanggal_jadi, body.tanggal_kadaluarsa
            )
        else:
            barang = BarangMentah(
                body.kode, body.nama, body.harga, body.stok, body.tanggal_kadaluarsa, body.satuan
            )
        inventaris_repo.tambah_barang(gudang, barang, supplier_id=body.supplier_id)
        return {"status": "ok", "message": f"Barang '{body.nama}' berhasil ditambahkan."}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/barang/{kode}")
def update_barang(kode: str, body: UpdateBarangRequest):
    try:
        barang = inventaris_repo.cari_barang_by_id(kode)
        if not barang:
            raise HTTPException(status_code=404, detail=f"Barang '{kode}' tidak ditemukan.")
        barang.nama = body.nama
        barang.harga = body.harga
        barang.stok = body.stok
        pesan = inventaris_service.update_barang(barang)
        return {"status": "ok", "message": pesan}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/barang/{kode}")
def hapus_barang(kode: str):
    try:
        pesan = inventaris_service.hapus_barang(kode)
        return {"status": "ok", "message": pesan}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# ==============================================================
# CUSTOMER PROFILE, ADDRESS & CHECKOUT
# ==============================================================
@app.get("/customer/{customer_id}/profile")
def get_customer_profile(customer_id: str, x_customer_id: str | None = Header(default=None)):
    if x_customer_id and x_customer_id != customer_id:
        raise HTTPException(status_code=403, detail="Akses ditolak: identitas Customer tidak cocok.")
    user = user_repo.cari_dengan_id(customer_id)
    if not user:
        raise HTTPException(status_code=404, detail="Profil Customer tidak ditemukan.")
    return {
        "status": "ok",
        "data": {
            "user_id": user.get("user_id"),
            "nama": user.get("name", ""),
            "email": user.get("email", ""),
            "phone": user.get("phone", ""),
            "address": user.get("address", ""),
            "role": user.get("role", "customer"),
            "saldo": float(user.get("saldo", 0) or 0),
        },
    }


@app.put("/customer/{customer_id}/profile")
def update_customer_profile(
    customer_id: str,
    body: UpdateCustomerProfileRequest,
    x_customer_id: str | None = Header(default=None),
):
    if x_customer_id and x_customer_id != customer_id:
        raise HTTPException(status_code=403, detail="Akses ditolak: identitas Customer tidak cocok.")
    try:
        validasi_nama_pengguna(body.nama)
        validasi_email(body.email)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    user = user_repo.cari_dengan_id(customer_id)
    if not user:
        raise HTTPException(status_code=404, detail="Customer tidak ditemukan.")

    existing_email = user_repo.cari_dengan_email(body.email.strip())
    if existing_email and str(existing_email.get("user_id")) != str(customer_id):
        raise HTTPException(status_code=400, detail="Email sudah digunakan oleh akun lain.")

    user_repo.update_profil(
        id_user=customer_id,
        nama=body.nama.strip(),
        email=body.email.strip(),
        phone=body.phone.strip(),
    )
    updated = user_repo.cari_dengan_id(customer_id) or {}
    return {
        "status": "ok",
        "message": "Profil berhasil diperbarui.",
        "data": {
            "user_id": updated.get("user_id", customer_id),
            "nama": updated.get("name", body.nama.strip()),
            "email": updated.get("email", body.email.strip()),
            "phone": updated.get("phone", body.phone.strip()),
            "address": updated.get("address", user.get("address", "")),
            "role": updated.get("role", "customer"),
            "saldo": float(updated.get("saldo", user.get("saldo", 0)) or 0),
        },
    }


@app.put("/customer/{customer_id}/address")
def update_customer_address(
    customer_id: str,
    body: UpdateCustomerAddressRequest,
    x_customer_id: str | None = Header(default=None),
):
    if x_customer_id and x_customer_id != customer_id:
        raise HTTPException(status_code=403, detail="Akses ditolak: identitas Customer tidak cocok.")
    addr = (body.address or "").strip()
    if len(addr) < 5:
        raise HTTPException(status_code=400, detail="Alamat minimal 5 karakter.")

    user = user_repo.cari_dengan_id(customer_id)
    if not user:
        raise HTTPException(status_code=404, detail="Customer tidak ditemukan.")

    user_repo.update_alamat(customer_id, addr)
    return {"status": "ok", "message": "Alamat akun berhasil diperbarui.", "data": {"address": addr}}


@app.post("/orders/checkout")
def checkout_customer(body: CheckoutRequest, x_customer_id: str | None = Header(default=None)):
    if x_customer_id and x_customer_id != body.customer_id:
        raise HTTPException(status_code=403, detail="Akses ditolak: identitas Customer tidak cocok.")
    user = user_repo.cari_dengan_id(body.customer_id)
    if not user:
        raise HTTPException(status_code=404, detail="Customer tidak ditemukan.")

    try:
        hasil = penjualan_service.proses_checkout_customer(
            customer_id=body.customer_id,
            customer_saldo=float(user.get("saldo", 0) or 0),
            shipping_address=body.shipping_address,
            items_payload=[item.model_dump() for item in body.items],
            idempotency_key=body.idempotency_key,
            user_repository=user_repo,
        )
        return {"status": "ok", "data": hasil}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal memproses checkout: {e}")


# ==============================================================
# ORDER / CUSTOMER HISTORY
# ==============================================================
@app.get("/orders/customer/{customer_id}")
def get_order_customer(customer_id: str, x_customer_id: str | None = Header(default=None)):
    if x_customer_id and x_customer_id != customer_id:
        raise HTTPException(status_code=403, detail="Akses ditolak: tidak dapat melihat pesanan Customer lain.")
    return {"data": order_repo.ambil_order_customer(customer_id)}


@app.get("/orders/{order_id}/detail")
def get_order_detail(order_id: str, customer_id: str | None = None, x_customer_id: str | None = Header(default=None)):
    owner_id = x_customer_id or customer_id
    detail = order_repo.cari_order_detail(order_id, customer_id=owner_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Pesanan tidak ditemukan atau bukan milik Anda.")
    return {"status": "ok", "data": detail}


@app.get("/orders/{order_id}/items")
def get_order_items(order_id: str):
    return {"data": order_repo.ambil_item_order(order_id)}


# ==============================================================
# LAPORAN & n8n AI BRIDGE
# ==============================================================
@app.get("/laporan/stok-kritis")
def get_stok_kritis(batas_minimum: int = 10):
    data = ai_service.siapkan_data_untuk_n8n(batas_minimum=batas_minimum)
    return {
        "batas_minimum": data["batas_minimum"],
        "total_stok_kritis": data["total_stok_kritis"],
        "stok_kritis": data["stok_kritis"],
    }


@app.get("/ai/context")
def get_context_untuk_n8n(batas_minimum: int = 10):
    return ai_service.siapkan_data_untuk_n8n(batas_minimum=batas_minimum)


@app.post("/ai/rekomendasi")
def terima_rekomendasi_dari_n8n(body: RekomendasiMasuk):
    tersimpan = ai_service.simpan_rekomendasi(body.model_dump())
    return {"status": "diterima", "data": tersimpan}


@app.get("/ai/rekomendasi")
def get_rekomendasi_terakhir():
    hasil = ai_service.ambil_rekomendasi_terakhir()
    if not hasil:
        return {"status": "kosong", "data": None}
    return {"status": "ok", "data": hasil}


@app.post("/ai/kirim-ke-n8n")
def trigger_webhook_n8n(body: TriggerN8nRequest):
    try:
        hasil = ai_service.kirim_ke_n8n(
            pertanyaan=body.pertanyaan,
            batas_minimum=body.batas_minimum,
        )
        return {"status": "ok", "data": hasil}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Gagal menghubungi n8n: {e}")

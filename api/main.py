import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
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
# ORDER / CUSTOMER HISTORY
# ==============================================================
@app.get("/orders/customer/{customer_id}")
def get_order_customer(customer_id: str):
    return {"data": order_repo.ambil_order_customer(customer_id)}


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

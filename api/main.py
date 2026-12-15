import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

load_dotenv()

from api.customer_routes import create_customer_router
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
    batas_minimum: int = 10


@app.get("/")
def root():
    return {"status": "ok", "message": "Food Supplier API berjalan"}


from api.auth_routes import create_auth_router
from api.barang_routes import create_barang_router
from api.order_routes import create_order_router
from api.n8n_routes import create_n8n_router
app.include_router(create_auth_router(auth_service, SignupRequest, LoginRequest))
app.include_router(create_barang_router(inventaris_service, inventaris_repo, BarangBaruRequest, UpdateBarangRequest))
app.include_router(create_order_router(order_repo, penjualan_service))
app.include_router(create_n8n_router(ai_service, RekomendasiMasuk, TriggerN8nRequest))
app.include_router(create_customer_router(user_repo))
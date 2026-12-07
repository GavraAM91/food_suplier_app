from fastapi import FastAPI
from pydantic import BaseModel

from repositories.inventaris_repository import InventarisRepository
from services.ai_services import AiServices
from services.inventaris_service import InventarisService
from services.laporan_service import LaporanService

app = FastAPI(title="Food Supplier API")

N8N_WEBHOOK_URL = ""

repo = InventarisRepository()
inventaris_service = InventarisService(repo)
laporan_service = LaporanService(repo)
ai_services = AiServices(inventaris_service, laporan_service, n8n_webhook_url=N8N_WEBHOOK_URL)

class RekomendasiMasuk(BaseModel):
    # TODO: definisikan field JSON yang dikirim n8n
    ringkasan: str = ""
    rekomendasi: str
    prioritas_restock: list[str] = []
    pass


class TriggerN8nRequest(BaseModel):
    # TODO: definisikan field JSON untuk trigger n8n
    pertanyaan: str="Analisis stok saat ini dan beri rekomendasi restock."
    batas_mininum: int = 10
    pass


# TODO: buat endpoint GET (melempar data ke n8n) dan POST/GET (menerima & mengambil rekomendasi)

@app.get('/')
def root():
    return {"status": "ok", "message": "Food Supplier API Working"}

@app.get("/")
def get_semua_barang():
    daftar = inventaris_service.ambil_semua_barang()
    hasil = []

    for b in daftar:
        hasil.append({
            "kode": b.kode,
            "nama": b.nama,
            "harga": b.harga,
            "stok": b.stok,
        })

    return hasil

@app.get("/laporan/stok-kritis")
def get_stok_kritis(batas_minimum: int = 10):
    data = ai_services.siapkan_data_untuk_n8n(batas_minimum=batas_minimum)
    return {
        "batas_minimum": data["batas_minimum"],
        "total_stok_kritis": data["total_stok_kritis"],
        "stok_kritis": data["stok_kritis"]
    }

# context for n8n
@app.get("/ai/context")
def get_context_n8n(batas_minimum: int = 10):
    return ai_services.siapkan_data_untuk_n8n(batas_minimum=batas_minimum)

@app.post("/ai/rekomendasi")
def post_rekomendasi_n8n(body: RekomendasiMasuk):
    saved = ai_services.simpan_rekomendasi(body.model_dump())
    return {
        "status": "diterima",
        "data": "tersimpan"
    }

@app.get("/ai/rekomendasi")
def get_rekomendasi_n8n():
    result = ai_services.rekomendasi_terakhir()

    if not result:
          return {"status": "kosong", "data": None}
    return {"status": "ok", "data": result}

@app.post("/ai/kirim-n8n")
def trigger_webhook_n8n(body: TriggerN8nRequest):
    try:
        result = ai_services.kirim_ke_n8n(batas_minimum=body.batas_mininum)
        return {"status": "ok", "data": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Gagal menghubungi n8n: {e}")
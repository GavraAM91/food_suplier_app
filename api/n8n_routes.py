# import library
from fastapi import APIRouter, HTTPException

# api for n8n
def create_n8n_router(ai_service, RekomendasiMasuk, TriggerN8nRequest) -> APIRouter:
    router = APIRouter(tags=["n8n AI Bridge"])

    # get stok kritis - Prepare data 
    @router.get("/laporan/stok-kritis")
    def get_stok_kritis(batas_minimum: int = 10):
        data = ai_service.siapkan_data_untuk_n8n(batas_minimum=batas_minimum)
        return {
            "batas_minimum": data["batas_minimum"],
            "total_stok_kritis": len(data["stok_kritis"]),
            "stok_kritis": data["stok_kritis"],
        }   

    @router.get("/ai/context")
    def get_context_untuk_n8n(batas_minimum: int = 10):
        return ai_service.siapkan_data_untuk_n8n(batas_minimum=batas_minimum)

    # terima data -> 
    @router.post("/ai/rekomendasi")
    def terima_rekomendasi_dari_n8n(body: RekomendasiMasuk):
        tersimpan = ai_service.simpan_rekomendasi(body.model_dump())
        return {"status": "diterima", "data": tersimpan}

    # get rekomendasi terakhir 
    @router.get("/ai/rekomendasi")
    def get_rekomendasi_terakhir():
        hasil = ai_service.ambil_rekomendasi_terakhir()
        if not hasil:
            return {"status": "kosong", "data": None}
        return {"status": "ok", "data": hasil}

    # trigger n8n 
    @router.post("/ai/kirim-ke-n8n")
    def trigger_webhook_n8n(body: TriggerN8nRequest):
        try:
            hasil = ai_service.kirim_ke_n8n(
                pertanyaan=body.pertanyaan,
                batas_minimum=body.batas_minimum,
            )
            return {"status": "ok", "data": hasil}
        # kalau error http code nya apa 
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Gagal menghubungi n8n: {e}")
 
    return router

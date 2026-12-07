import os
import requests
from datetime import datetime
from services.laporan_service import LaporanService
from services.inventaris_service import InventarisService

class AiServices:
    def __init__(self, inventaris_service, laporan_service, n8n_webhook_url: str = ""):
        # TODO: inisialisasi service & state rekomendasi terakhir
        self.inventaris_service = inventaris_service
        self.laporan_service = laporan_service
        self.n8n_webhook_url = n8n_webhook_url
        self.rekomendasi_terakhir: dict | None = None
        self.daftar_barang = []
        self.stok_kritis = []
        pass

    def siapkan_data_untuk_n8n(self, batas_minimum: int = 10) -> dict:
        # TODO: ambil data barang & stok kritis lalu format jadi dict/JSON
        all_stuff = InventarisService.ambil_semua_barang()

        for b in all_stuff:
            self.daftar_barang.append({
                "kode": b.kode,
                "nama": b.nama,
                "harga": b.harga,
                "stok": b.stok,
                "kritis" : b.stok <= batas_minimum
            })

        # check barang kritis
        for item in b:
            if item["kritis"]:
                self.stok_kritis.append(item)

        return {
            "timestamp": datetime.now().isoformat(),
            "batas_minimum": batas_minimum,
            "total_barang": len(self.daftar_barang),
            "total_stok_krits": len(self.stok_kritis),
            "daftar_barang": self.daftar_barang,
            "stok_kritis": self.stok_kritis
        }
            
        

    def kirim_ke_n8n(self, pertanyaan: str = "", batas_minimum: int = 10) -> dict:
        # TODO: kirim payload ke webhook n8n dan terima responsnya
        if not self.n8n_webhook_url:
            raise ValueError("Webhook N8N belum diatur! Silahkan diatur")

        payload = self.siapkan_data_untuk_n8n()
        # payload["pertanyaa"]
        
        # kirim ke n8n
        response = requests.post(self.n8n_webhook_url, json=payload, timeout=100)
        response.raise_for_status()

        # terima json
        hasil = response.json()
        self.simpan_rekomendasi(hasil)

        return hasil

    def simpan_rekomendasi(self, data_rekomendasi: dict) -> dict:
        # TODO: simpan hasil rekomendasi yang diterima dari n8n
        self.rekomendasi_terakhir = {
            "diterima_pada": datetime.now().isoformat(),
            **data_rekomendasi
        }

        return self.rekomendasi_terakhir

    def ambil_rekomendasi_terakhir(self) -> dict | None:
        # TODO: kembalikan rekomendasi terakhir
        return self.rekomendasi_terakhir

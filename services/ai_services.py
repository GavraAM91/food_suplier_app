import requests
from datetime import datetime


class AiServices:
    def __init__(self, inventaris_service, laporan_service, n8n_webhook_url: str = ""):
        self.inventaris_service = inventaris_service
        self.laporan_service = laporan_service
        self.n8n_webhook_url = n8n_webhook_url
        self.rekomendasi_terakhir: dict | None = None
        self.daftar_barang = []
        self.stok_kritis = []

    def siapkan_data_untuk_n8n(
        self,
        batas_minimum: int = 10,
        nama_toko: str = "Food Supplier App",
        kota: str = "Surabaya",
        periode_hari: int = 7,
        catatan: str = "",
    ) -> dict:
        all_stuff = self.inventaris_service.ambil_semua_barang()
        data_terjual = self.inventaris_service.barang_terjual(hari=periode_hari)

        self.daftar_barang = []
        self.stok_kritis = []

        for b in all_stuff:
            kategori = "Bahan Mentah" if hasattr(b, "satuan") else "Bahan Jadi"
            terjual = data_terjual.get(b.kode, 0)
            item_data = {
                "nama_barang": b.nama,
                "kategori": kategori,
                "stok": b.stok,
                "terjual": terjual,
                "harga": b.harga,
                "modal": getattr(b, "modal", 0),
            }
            self.daftar_barang.append(item_data)

            if b.stok <= batas_minimum:
                self.stok_kritis.append({
                    "nama_barang": b.nama,
                    "stok": b.stok,
                    "terjual": terjual,
                })

        return {
            "nama_toko": nama_toko,
            "kota": kota,
            "timestamp": datetime.now().isoformat(),
            "periode_hari": periode_hari,
            "batas_minimum": batas_minimum,
            "total_barang": len(self.daftar_barang),
            "stok_kritis": self.stok_kritis,
            "daftar_barang": self.daftar_barang,
            "catatan": catatan,
        }

    def kirim_ke_n8n(self, batas_minimum: int = 10) -> dict:
        if not self.n8n_webhook_url:
            raise ValueError("Webhook N8N belum diatur! Silahkan diatur")

        payload = self.siapkan_data_untuk_n8n(
            batas_minimum=batas_minimum,
        )

        response = requests.post(self.n8n_webhook_url, json=payload, timeout=100)
        response.raise_for_status()

        hasil = response.json()
        self.simpan_rekomendasi(hasil)
        return hasil

    def simpan_rekomendasi(self, data_rekomendasi: dict) -> dict:
        self.rekomendasi_terakhir = {
            "diterima_pada": datetime.now().isoformat(),
            **data_rekomendasi,
        }
        return self.rekomendasi_terakhir

    def ambil_rekomendasi_terakhir(self) -> dict | None:
        return self.rekomendasi_terakhir

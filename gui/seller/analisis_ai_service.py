from __future__ import annotations

import json
import os
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()


def get_n8n_webhook_url() -> str:
    """Ambil URL webhook n8n dari environment variable (bersihkan spasi & tanda kutip)."""
    return os.getenv("N8N_WEBHOOK_URL", "").strip().strip('"').strip("'").strip()


def is_webhook_configured(url: str | None = None) -> bool:
    """Cek apakah URL webhook valid dan bukan placeholder."""
    target = (url if url is not None else get_n8n_webhook_url()).strip()
    if not target:
        return False
    if "your-n8n-instance" in target or "your-webhook-id" in target:
        return False
    return target.startswith(("http://", "https://"))


SEED_PAYLOAD: dict[str, Any] = {
    "toko": {
        "nama": "Warung Makan & Pedas Nusantara",
        "area": "Surabaya",
        "tanggal_laporan": "2026-12-11",
        "periode_label": "7 Hari Terakhir (per 11 Desember 2026)",
        "omzet_7_hari": 3_444_000,
        "status_toko": "Gawat Stok",
        "urgensi": "Sangat Tinggi",
    },
    "stok_kritis": [
        {
            "nama": "Ayam Geprek Sambal Korek",
            "sisa_stok": 6,
            "rata_rata_harian": 12,
            "estimasi_habis": "< 1 hari (0.5 hari)",
        },
        {
            "nama": "Bakmi Kuah Pedas",
            "sisa_stok": 8,
            "rata_rata_harian": 9,
            "estimasi_habis": "< 1 hari (0.9 hari)",
        },
    ],
    "performa_menu": {
        "star": [
            {
                "nama": "Ayam Geprek Sambal Korek",
                "omzet": 1_500_000,
                "catatan": "Kontributor omzet terbesar",
            },
            {
                "nama": "Es Teh Manis Jumbo",
                "margin_persen": 66.7,
                "catatan": "Margin tertinggi",
            },
        ],
        "slow_moving": [
            {
                "nama": "Tahu Tek Telur",
                "penjualan_7_hari": 0,
                "sisa_stok": 18,
                "modal_terkunci": 162_000,
            }
        ],
    },
    "profil_pelanggan": None,
    "konteks_eksternal": {
        "cuaca": "Puncak musim hujan Surabaya (BMKG/Prakiraan Cuaca Lokal)",
        "harga_pasar": "Kenaikan harga cabai rawit & ayam jelang Nataru (Siskaperbapo Jatim)",
    },
}


MOCK_MARKDOWN_OUTPUT = """### 1. Ringkasan Kondisi Toko (TL;DR)
- **Status Umum**: **Solid namun Berisiko** — Omzet 7 hari mencapai **Rp3.444.000**, namun kondisi operasional berada pada level **Gawat Stok** dengan urgensi **Sangat Tinggi**.
- **Risiko Utama**: Dua menu terlaris terancam habis dalam waktu kurang dari 24 jam, sementara `profil_pelanggan` masih `null` sehingga analisis retensi belum dapat dipetakan.

### 2. Analisis Stok Kritis & Risiko Kehabisan
1. **Ayam Geprek Sambal Korek**: Sisa **6 porsi** dengan rata-rata penjualan **12/hari** (estimasi habis dalam **0.5 hari**).
2. **Bakmi Kuah Pedas**: Sisa **8 porsi** dengan rata-rata penjualan **9/hari** (estimasi habis dalam **0.9 hari**).
- *Catatan*: Segera lakukan pengadaan bahan baku hari ini sebelum jam operasional puncak.

### 3. Performa Menu & Modal Terkunci
- **Menu Star**: **Ayam Geprek** menyumbang **Rp1,5 jt** omzet mingguan. **Es Teh Manis Jumbo** mencatat margin tertinggi sebesar **66.7%**.
- **Slow-Moving**: **Tahu Tek Telur** mencatat **0 penjualan** dengan **18 stok** tersisa (modal terkunci **Rp162.000**). Pertimbangkan paket bundling dengan menu pedas.

### 4. Konteks Eksternal & Prediksi 7 Hari
- **Cuaca (*BMKG/Prakiraan Cuaca Lokal*)**: Puncak musim hujan di Surabaya berpotensi meningkatkan permintaan menu hangat/berkuah seperti **Bakmi Kuah Pedas** sebesar **15%–20%**.
- **Harga Bahan (*Siskaperbapo Jatim*)**: Kenaikan harga cabai rawit & ayam menjelang Nataru perlu diantisipasi dengan penguncian stok 3–5 hari ke depan.

### 5. Rekomendasi Aksi Mingguan (3 Langkah Prioritas)
1. **Restock Darurat Hari Ini**: Tambah stok bahan **Ayam Geprek Sambal Korek** dan **Bakmi Kuah Pedas** minimal untuk kebutuhan 3 hari ke depan.
2. **Cairkan Modal Terkunci**: Buat promo bundling *Tahu Tek Telur + Es Teh Manis Jumbo* untuk mengurangi 18 stok yang mengendap (**Rp162.000**).
3. **Lengkapi Data Pelanggan**: Mulai catat data pelanggan (`profil_pelanggan` saat ini `null`) untuk mengaktifkan strategi repeat order.
"""


def extract_ai_output(raw_response: Any) -> tuple[str, dict[str, Any]]:
    """
    Ekstrak string Markdown dari respons JSON AI (n8n / webhook) dengan fallback aman.
    Mengembalikan tuple (markdown_text, normalized_raw_dict).
    """
    if isinstance(raw_response, list) and raw_response:
        first = raw_response[0]
        if isinstance(first, dict):
            raw_response = first

    if isinstance(raw_response, dict):
        for key in ("output", "text", "message", "result", "report", "content"):
            val = raw_response.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip(), raw_response
        return (
            "Respons diterima dari server, tetapi field `output` kosong atau belum tersedia.",
            raw_response,
        )

    if isinstance(raw_response, str) and raw_response.strip():
        return raw_response.strip(), {"output": raw_response.strip()}

    return (
        "Format respons tidak dikenali. Silakan periksa Raw JSON untuk detail.",
        {"raw": str(raw_response)},
    )


def kirim_analisis_ai(
    payload: dict[str, Any],
    use_mock: bool = False,
    timeout: int = 45,
) -> tuple[str, dict[str, Any]]:
    """
    Kirim payload analitik ke endpoint n8n atau kembalikan mock preview jika use_mock=True.
    """
    if use_mock:
        raw = {
            "status": "ok",
            "mode": "preview_seed",
            "output": MOCK_MARKDOWN_OUTPUT,
        }
        return MOCK_MARKDOWN_OUTPUT, raw

    url = get_n8n_webhook_url()
    if not is_webhook_configured(url):
        raise ValueError(
            "N8N_WEBHOOK_URL belum dikonfigurasi di file .env. "
            "Aktifkan Mode Preview atau isi N8N_WEBHOOK_URL terlebih dahulu."
        )

    resp = requests.post(url, json=payload, timeout=timeout)
    if resp.status_code == 404 and "/webhook-test/" in url:
        raise ValueError(
            "404 Not Found pada /webhook-test/. Di n8n, URL /webhook-test/ hanya aktif "
          -  "saat tombol 'Listen for test event' ditekan di editor n8n. "
            "Untuk pemakaian normal, aktifkan workflow (Active) dan gunakan URL /webhook/ di .env."
        )
    resp.raise_for_status()

    try:
        data = resp.json()
    except ValueError:
        text = resp.text.strip()
        return extract_ai_output(text)

    return extract_ai_output(data)

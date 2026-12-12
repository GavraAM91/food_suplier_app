# Food Supplier App

Aplikasi manajemen rantai pasok (*Supply Chain Management*) berbasis Object-Oriented Programming (Python) dengan database PostgreSQL, REST API (FastAPI + integrasi n8n), dan antarmuka desktop (CustomTkinter).

---

## Struktur Folder

| Folder / File | Fungsi |
| :--- | :--- |
| `models/` | Cetak biru entitas OOP (`Barang`, `BarangMentah`, `BarangJadi`, `Pengguna`, `Customer`, `Seller`, `Admin`, `Supplier`, `Gudang`, `Pesanan`, `ItemBarang`). |
| `storage/` | Koneksi PostgreSQL (`database.py` via `.env`) dan penyimpanan file lokal (`csv_storage.py`, `json_storage.py`, `txt_storage.py`). |
| `repositories/` | Layer akses data / query SQL (`InventarisRepository`, `UserRepository`, `OrderRepository`) untuk operasi CRUD ke PostgreSQL. |
| `services/` | Logika & aturan bisnis (`InventarisService`, `LayananPenjualan`, `LaporanService`, `Authentication`, `AiServices`). |
| `utils/` | Fungsi validasi input (validasi email, password, nama pengguna, stok, harga, dan jumlah pesanan). |
| `api/` | Endpoint REST API menggunakan FastAPI (`api/main.py`) untuk menghubungkan backend dengan client atau workflow **n8n**. |
| `tests/` | Unit test (`pytest` / `unittest`) untuk menguji model, validasi, storage, dan service. |
| `GUI.py` | Antarmuka desktop aplikasi menggunakan `customtkinter`. |
| `main.py` | Entry point versi terminal (CLI) untuk simulasi/testing cepat. |
| `.env` | File konfigurasi rahasia (kredensial PostgreSQL & URL webhook n8n). **Tidak di-commit ke Git** (diabaikan oleh `.gitignore`). |
| `.env.example` | Template variabel environment untuk setup awal. |

---

## Persiapan & Konfigurasi (`.env`)

1. **Install semua dependensi:**
   ```powershell
   pip install -r requirements.txt
   ```

2. **Buat file `.env`** di folder utama proyek (salin dari `.env.example`):
   ```powershell
   copy .env.example .env
   ```
   Lalu isi kredensial PostgreSQL dan URL webhook n8n kamu di `.env`:
   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=db_octa_food
   DB_USER=postgres
   DB_PASSWORD=password_kamu

   N8N_WEBHOOK_URL=https://url-webhook-n8n-kamu
   ```

---

## Cara Menjalankan Aplikasi

### 1. Menjalankan REST API (FastAPI)
```powershell
uvicorn api.main:app --reload
```
Setelah berjalan, buka dokumentasi interaktif API di browser:
`http://127.0.0.1:8000/docs`

### 2. Menjalankan Aplikasi Desktop (GUI)
```powershell
python GUI.py
```

### 3. Menjalankan Simulasi Terminal (CLI)
```powershell
python main.py
```

### 4. Menjalankan Unit Test
```powershell
pytest
```

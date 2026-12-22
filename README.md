# Octa Food — Food Supplier App

Aplikasi manajemen rantai pasok (*Supply Chain Management*) dan pemesanan bahan pangan berbasis **Object-Oriented Programming (OOP)** menggunakan Python, dengan dukungan database **PostgreSQL**, **REST API (FastAPI + integrasi n8n)**, **Machine Learning** (prediksi tren penjualan), serta antarmuka desktop **CustomTkinter** untuk **Customer** dan **Seller**.

---

## Arsitektur & Penjelasan Kode

Proyek ini menggunakan pendekatan **Layered Architecture** agar logika bisnis, akses data, antarmuka pengguna, dan API terpisah dengan rapi:

1. **`models/` (Domain & OOP Entities)**
   Berisi cetak biru entitas sistem menggunakan konsep OOP (inheritance, encapsulation, polymorphism):
   - `Pengguna`, `Customer`, `Seller`, `Admin`, `Supplier`: hierarki pengguna dan peran di sistem.
   - `Barang`, `BarangMentah`, `BarangJadi`: hierarki produk (bahan mentah dengan satuan/kadaluarsa dan barang jadi dengan tanggal produksi/kadaluarsa).
   - `Gudang`, `Pesanan`, `ItemBarang`: entitas penyimpanan stok dan transaksi pesanan.

2. **`storage/` (Database & File Storage)**
   Menangani koneksi database PostgreSQL (`database.py` yang membaca konfigurasi dari `.env` melalui `psycopg2`) serta penyimpanan file lokal (`csv_storage.py`, `json_storage.py`, `txt_storage.py`, dan `base_storage.py`).

3. **`repositories/` (Data Access Layer)**
   Berisi query SQL untuk operasi CRUD ke PostgreSQL:
   - `InventarisRepository`, `UserRepository`, `OrderRepository`, `PenjualanRepository`, `SaldoRepository`.

4. **`services/` (Business Logic Layer)**
   Menghubungkan repository dengan aturan bisnis aplikasi:
   - `InventarisService`: manajemen stok masuk/keluar, pengecekan stok menipis, dan kadaluarsa.
   - `LayananPenjualan`: pemrosesan pesanan, perhitungan total, dan pembuatan struk penjualan.
   - `LaporanService`: rekapitulasi laporan stok dan pendapatan.
   - `Authentication`: registrasi, login, dan hashing password (`bcrypt`).
   - `AiServices`: integrasi analisis AI / webhook n8n.

5. **`api/` (REST API — FastAPI)**
   Menyediakan endpoint HTTP (`api/main.py`) untuk menghubungkan backend dengan client eksternal maupun workflow **n8n**, mencakup route autentikasi, barang, customer, order, dan n8n (`auth_routes.py`, `barang_routes.py`, `customer_routes.py`, `order_routes.py`, `n8n_routes.py`).

6. **`gui/` (Desktop UI — CustomTkinter)**
   Antarmuka desktop terpadu dengan sistem login berbasis role:
   - `auth/`: halaman Login (`login_frame.py`), Signup (`signup_frame.py`), dan fallback/local auth (`local_auth.py`).
   - `customer/`: dashboard, katalog produk, detail barang, keranjang, checkout, riwayat pesanan, saldo, dan profil customer.
   - `seller/`: dashboard seller, manajemen inventaris, manajemen kadaluarsa, pesanan masuk, ringkasan pendapatan, grafik tren, dan analisis AI.
   - `components/`, `controllers/`, `dialogs/`, `styles/`: komponen UI reusable, controller state, dialog modal, dan tema warna/font.

7. **`ml/` (Machine Learning)**
   Modul prediksi penjualan harian dan tren item menggunakan Linear Regression (`daily_sales_lr.py`, `item_trend_lr.py`, dan ekstraksi fitur waktu di `time_features.py`).

8. **`utils/` (Validasi & Formatter)**
   Kumpulan fungsi helper untuk validasi input (`validasi.py`, `validasi_barang.py`, `validasi_pesanan.py`, `validasi_dataset_ml.py`) dan pemformatan teks/angka (`formatter.py`).

---

## Struktur Folder & File Penting

| Folder / File | Fungsi |
| :--- | :--- |
| `models/` | Class entitas OOP (`Barang`, `Pengguna`, `Gudang`, `Pesanan`, dll.). |
| `storage/` | Koneksi PostgreSQL (`database.py`) dan storage file lokal (CSV, JSON, TXT). |
| `repositories/` | Layer akses data / query SQL ke PostgreSQL. |
| `services/` | Logika bisnis (inventaris, penjualan, laporan, autentikasi, AI). |
| `api/` | Endpoint REST API FastAPI (`api/main.py`) & schema Pydantic (`schemas.py`). |
| `gui/` | Antarmuka desktop CustomTkinter (modul `auth`, `customer`, `seller`, `components`, `controllers`, `styles`). |
| `ml/` | Model Machine Learning untuk prediksi penjualan & tren barang. |
| `utils/` | Fungsi validasi input dan formatter. |
| `data/` | Data lokal JSON (`users.json`, `local_products.json`, `customer_orders.json`, dll.) & dataset retraining CSV. |
| `sql_code/` | Kumpulan skrip SQL untuk membuat tabel (`create_table.sql`), dump database (`octafood_full.sql`), dan data dummy (`seed_dummy.sql`). |
| `tests/` | Unit test menggunakan `pytest` (`test_barang.py`, `test_inventaris_service.py`, `test_validasi.py`, `test_save_file.py`, `test_ai_service.py`). |
| `ai_agents_backup/` | Backup konfigurasi workflow AI Agent untuk **n8n** (`UAS_OOP_Seller_Agent_v2.json`). |
| `GUI.py` | **Entry point utama GUI terpadu** (login sekali, otomatis masuk ke dashboard Customer atau Seller sesuai role). |
| `customer_gui.py` | Entry point alternatif untuk langsung membuka tampilan GUI Customer. |
| `main.py` | Entry point versi terminal (CLI) untuk simulasi/testing cepat alur inventaris & penjualan. |
| `laporan_stok.py` | Skrip utilitas terkait laporan stok. |
| `.env` | File konfigurasi rahasia (kredensial PostgreSQL & URL webhook n8n). **Jangan di-commit ke Git.** |
| `.env.example` | Template variabel environment untuk setup awal. |
| `requirements.txt` | Daftar seluruh library Python yang dibutuhkan proyek. |

---

## Persiapan & Konfigurasi

1. **Aktifkan Virtual Environment (opsional tapi disarankan):**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install semua dependensi:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Siapkan file `.env`:**
   Salin `.env.example` menjadi `.env`:
   ```powershell
   copy .env.example .env
   ```
   Lalu sesuaikan isi `.env` dengan kredensial PostgreSQL dan URL webhook n8n kamu:
   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=db_octa_food
   DB_USER=postgres
   DB_PASSWORD=password_kamu

   N8N_WEBHOOK_URL=https://url-webhook-n8n-kamu
   ```

4. **Siapkan Database PostgreSQL:**
   Pastikan service PostgreSQL berjalan dan database `db_octa_food` sudah dibuat. Import struktur tabel atau dump database dari folder `sql_code/` (misalnya `sql_code/create_table.sql` atau `sql_code/octafood_full.sql`).

---

## Cara Menjalankan Aplikasi

### 1. Menjalankan Aplikasi Desktop (GUI Terpadu — Direkomendasikan)
```powershell
python GUI.py
```
Login sekali, lalu aplikasi akan mengarahkan ke dashboard **Customer** atau **Seller** sesuai role akun.

*(Opsional)* Untuk langsung membuka tampilan Customer tanpa melalui entry point utama:
```powershell
python customer_gui.py
```

### 2. Menjalankan REST API (FastAPI)
```powershell
uvicorn api.main:app --reload
```
Setelah server berjalan, buka dokumentasi interaktif Swagger UI di browser:
`http://127.0.0.1:8000/docs`

### 3. Menjalankan Simulasi Terminal (CLI)
```powershell
python main.py
```

### 4. Menjalankan Unit Test
```powershell
pytest
```

---

## Hal-Hal Penting

- **Keamanan `.env`**: Jangan pernah meng-commit file `.env` ke repository Git karena berisi password database dan URL webhook. Gunakan `.env.example` sebagai template.
- **Database vs Data Lokal**: Aplikasi terhubung ke PostgreSQL melalui `storage/database.py`. Pastikan PostgreSQL aktif sebelum menjalankan `GUI.py`, `main.py`, atau `uvicorn api.main:app --reload`.
- **Integrasi n8n**: Fitur analisis AI pada dashboard seller dan endpoint di `api/n8n_routes.py` membutuhkan `N8N_WEBHOOK_URL` yang valid di `.env`. Backup workflow n8n tersedia di `ai_agents_backup/`.
- **Struk Penjualan**: Simulasi transaksi dan pencetakan struk lokal dapat menghasilkan/menggunakan file `struck dan hasil penjualan.txt` di root proyek.

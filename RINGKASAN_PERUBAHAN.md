# Ringkasan Perubahan & Penambahan (Seller & Customer)

Dokumen ini merangkum seluruh perbaikan (*patch*) yang diterapkan pada proyek `food_suplier_app` (OctaFood) agar alur **Seller** dan **Customer** tersambung end-to-end dengan **PostgreSQL (`db_octa_food`)** serta saling tersinkronisasi.

---

## 1. Perbaikan Sisi Seller

### A. `utils/validasi_barang.py`
- **Diubah — `validasi_stok(stok_barang)`**
  - Menerima nilai `float` yang bernilai bulat (contoh `50.0` hasil konversi `NUMERIC(12,2)` dari PostgreSQL) dengan mengonversinya ke `int`, sambil tetap menolak pecahan (`1.5`), `bool`, dan `str`.

### B. `repositories/inventaris_repository.py`
- **Diubah — `InventarisRepository._row_to_barang(row)`**
  - Mengonversi `stock_quantity` yang bernilai bulat ke `int` agar konsisten dengan model `Barang` dan validasi stok.
- **Diubah — `InventarisRepository.update_barang(barang)`**
  - Memperbarui kolom `expiry_date` pada tabel `products` dan `inventory` apabila atribut `tanggal_kadaluarsa` diisi (bukan kosong/`"-"`).

### C. `repositories/order_repository.py`
- **Ditambahkan — `OrderRepository.ambil_semua_order()`**
  - Mengambil seluruh pesanan dari tabel `orders` (join `users` untuk `nama_customer` dan `order_items` + `products` untuk daftar item) agar **Pesanan Masuk** Seller dapat membaca order Customer langsung dari PostgreSQL.
- **Diubah — `OrderRepository.update_status_order(order_id, status)`**
  - Menambahkan pemetaan status UI (`accepted` / `shipped` / `processing` → `confirmed`, `paid` → `pending`, `rejected` → `cancelled`) agar sesuai dengan `CHECK` constraint `orders.status` di PostgreSQL (`pending`, `confirmed`, `completed`, `cancelled`).

### D. `services/layanan_penjualan.py`
- **Diubah — `LayananPenjualan.proses_pesanan(...)`**
  - Mengubah nilai default `supplier_id="US001"`, `warehouse_id="WH001"`, dan fallback `customer_id="US004"` agar sesuai dengan data seed PostgreSQL (`users` & `warehouses`).
  - Menambahkan kunci baris `SELECT ... FROM inventory ... FOR UPDATE` di dalam `Database.transaction()` dan pengurangan stok atomik (`WHERE product_id = %s AND warehouse_id = %s AND stock_quantity >= %s`) serta pencatatan `stock_movements` berdasarkan `balance_after` dari database.

### E. `gui/seller/bridge.py` (`BackendBridge`)
- **Dibersihkan & Ditambahkan di `__init__`:**
  - Menghapus import mati `AIServices` (tidak sesuai nama kelas `AiServices`).
  - Menginisialisasi `self.order_repo = OrderRepository()` pada `mode == "service"`.
  - Menggunakan gudang default `WH001` (`supplier_id="US001"`) dan mengecek keberadaannya di DB sebelum `tambah_gudang()`.
- **Diubah — `tambah_barang()`, `update_stok()`, `edit_barang()`:**
  - Pada `mode == "service"`, seluruh operasi membaca/menulis langsung ke PostgreSQL melalui `InventarisService` (tanpa bergantung pada cache `self._inventaris` yang kosong) dan mengembalikan `(False, pesan_error)` bila gagal di DB (tidak menelan exception).
  - Menambahkan helper `_cari_item_aktif(kode)` untuk mengecek duplikasi kode dari daftar inventaris aktif.
- **Diubah — `proses_pesanan_multi_item()`:**
  - Validasi stok membaca `ambil_daftar_inventaris()` (langsung dari PostgreSQL di `mode == "service"`).
  - Mengambil `user_id` dan `saldo` customer dari tabel `users` berdasarkan nama customer (fallback ke `US004`).
  - Menghasilkan format `id_pesanan` `OR{YYMMDDHHMMSS}` agar lolos `CHECK (order_id ~ '^OR[0-9]{3,}$')`.
- **Diubah — `ambil_riwayat_transaksi()` & `prediksi_tren_7_hari()`:**
  - `ambil_riwayat_transaksi()` membaca transaksi langsung dari PostgreSQL (`orders`, `order_items`, `products`, `users`) pada `mode == "service"`, dengan fallback CSV + memory jika mode memory.
  - `prediksi_tren_7_hari()` menghitung proyeksi 7 hari dengan regresi linier sederhana dari data historis harian PostgreSQL (`postgresql-historis`).
- **Diubah — `ambil_pesanan_masuk()` & `update_status_pesanan()`:**
  - Menggabungkan data pesanan dari PostgreSQL (`OrderRepository.ambil_semua_order()`) dan `gui/order_store.py` (`shared_orders.json`), serta menyinkronkan perubahan status ke keduanya.

### F. `gui/seller/manajemen_inventaris.py` & `gui/seller/analisis_ai.py`
- **Diubah — `manajemen_inventaris.py`:**
  - Mengubah placeholder kode barang dari `"B003"` menjadi `"PR006"` agar sesuai dengan constraint `^PR[0-9]{3,}$`.
- **Diubah — `analisis_ai.py` (`_build_payload`):**
  - Mengambil jumlah `terjual` 7 hari terakhir per produk dari `inventaris_srv.barang_terjual(hari=7)` untuk mengisi `rata_rata_harian` dan `omzet_7_hari` saat mode live Analisis AI.

---

## 2. Perbaikan Sisi Customer

### A. `gui/bridge.py` (`SharedBridge`)
- **Diubah — `DEFAULT_PROFILE`:**
  - Mengubah `user_id` default dari `"USR-CUST-001"` menjadi `"US004"` (`Warung Makan Bu Tini`) agar mode standalone (`customer_gui.py`) tetap cocok dengan tabel `users` di PostgreSQL.
- **Diubah — `checkout()`:**
  - Pada `mode == "postgresql"`, selain menyimpan transaksi ke PostgreSQL, kini juga memanggil `order_store.upsert_order()` agar pesanan Customer langsung muncul di **Pesanan Masuk** Seller secara realtime.
- **Diubah — `get_customer_orders()` & `get_order_detail()`:**
  - Pada `mode == "postgresql"`, membaca riwayat & detail pesanan dari `OrderRepository` (`ambil_order_customer`, `cari_order_detail`) lalu menggabungkan status spesifik dari `order_store` (`accepted`, `shipped`, `rejected`) sehingga tombol **"Pesanan Diterima"** muncul saat status `shipped`.
- **Diubah — `confirm_order_received()`:**
  - Tetap memperbarui `orders.status = 'completed'` di PostgreSQL meskipun pesanan belum tercatat di `order_store` JSON.

### B. `services/layanan_penjualan.py`
- **Diubah — `LayananPenjualan.proses_checkout_customer()`**
  - Menambahkan pencatatan mutasi pembayaran ke tabel `saldo_transactions` (`tipe = 'payment'`, `saldo_sebelum`, `saldo_sesudah`) di dalam transaksi PostgreSQL yang sama saat saldo Customer dipotong.

### C. `gui/customer/pages/order_history_page.py`
- **Diubah — `OrderHistoryPage`:**
  - Menambahkan binding `<Destroy>` (`_on_destroy`) dan pengecekan `self.winfo_ismapped()` pada `_tick()` agar auto-refresh 3 detik berhenti otomatis ketika halaman tidak terlihat atau dihancurkan.

---

## 3. Verifikasi yang Telah Dijalankan
- **Syntax Check (`py_compile`)**: Semua file yang diubah lulus kompilasi tanpa error.
- **Unit Test Validasi (`tests/test_validasi.py`)**: `24/24` test lulus (`OK`).
- **Smoke Check PostgreSQL**:
  - `BackendBridge()` (Seller): `mode: service`, `inventaris_count: 6`, `pesanan_masuk: 7`, `tren_sumber: postgresql-historis`.
  - `SharedBridge()` (Customer): `mode: postgresql`, `products: 7`, `profile_ok: True`, `orders: 2`.

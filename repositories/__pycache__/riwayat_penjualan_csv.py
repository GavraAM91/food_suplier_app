import csv
from datetime import datetime
from pathlib import Path

from models.pesanan import Pesanan

# lokasi default: <root project>/data/riwayat_penjualan.csv
# (dihitung dari lokasi file ini, jadi tidak tergantung folder tempat program dijalankan)
LOKASI_DEFAULT = Path(__file__).resolve().parent.parent / "data" / "riwayat_penjualan.csv"

KOLOM = [
    "id_pesanan",
    "tanggal_transaksi",
    "nama_customer",
    "email_customer",
    "alamat_customer",
    "kode_barang",
    "nama_barang",
    "jumlah_dibeli",
    "harga_satuan",
    "subtotal",
    "total_transaksi",
]

FORMAT_TANGGAL = "%Y-%m-%d %H:%M:%S"


class RiwayatPenjualanError(Exception):
    """Gagal membaca/menulis file riwayat penjualan atau isi file tidak sesuai format."""


class RiwayatPenjualanCSV:
    """Menyimpan riwayat transaksi yang berhasil ke file CSV.

    Class ini hanya mengurus penyimpanan. Validasi stok, saldo, dan pemrosesan
    pesanan tetap menjadi tanggung jawab LayananPenjualan.
    """

    def __init__(self, path_file=LOKASI_DEFAULT):
        self.path_file = Path(path_file)
        self._pastikan_file_siap()

    def _pastikan_file_siap(self):
        """Buat folder + file + header bila belum ada; bila sudah ada, pastikan headernya cocok."""
        try:
            self.path_file.parent.mkdir(parents=True, exist_ok=True)

            if not self.path_file.exists() or self.path_file.stat().st_size == 0:
                # mode "a": tidak pernah menimpa isi file
                with open(self.path_file, "a", newline="", encoding="utf-8") as f:
                    csv.DictWriter(f, fieldnames=KOLOM).writeheader()
                return

            # utf-8-sig hanya untuk membaca: tetap aman bila file pernah disimpan ulang oleh Excel (BOM)
            with open(self.path_file, "r", newline="", encoding="utf-8-sig") as f:
                header = next(csv.reader(f), [])
        except OSError as e:
            raise RiwayatPenjualanError(f"File '{self.path_file}' tidak dapat diakses: {e}") from e

        if header != KOLOM:
            raise RiwayatPenjualanError(
                f"Header file '{self.path_file}' tidak sesuai. Diharapkan: {KOLOM}"
            )

    def _baca_semua_id(self):
        self._pastikan_file_siap()
        try:
            with open(self.path_file, "r", newline="", encoding="utf-8-sig") as f:
                return {baris["id_pesanan"] for baris in csv.DictReader(f)}
        except OSError as e:
            raise RiwayatPenjualanError(f"File '{self.path_file}' tidak dapat dibaca: {e}") from e

    def id_sudah_tercatat(self, id_pesanan):
        return str(id_pesanan) in self._baca_semua_id()

    def buat_id_pesanan_berikutnya(self, awalan="P", panjang_angka=4):
        """Buat ID pesanan berurutan (P0001, P0002, ...) berdasarkan ID terbesar di file."""
        terbesar = 0
        for id_pesanan in self._baca_semua_id():
            angka = id_pesanan[len(awalan):]
            if id_pesanan.startswith(awalan) and angka.isdigit():
                terbesar = max(terbesar, int(angka))
        return f"{awalan}{terbesar + 1:0{panjang_angka}d}"

    def simpan_pesanan(self, pesanan: Pesanan, tanggal_transaksi=None):
        """Tambahkan satu pesanan ke CSV: satu baris per jenis barang.

        Semua baris memakai id_pesanan, tanggal_transaksi, dan total_transaksi yang sama.
        Mengembalikan jumlah baris yang ditulis.
        """
        if self.id_sudah_tercatat(pesanan.id_pesanan):
            raise RiwayatPenjualanError(f"Pesanan '{pesanan.id_pesanan}' sudah tercatat di riwayat penjualan.")

        tanggal = (tanggal_transaksi or datetime.now()).strftime(FORMAT_TANGGAL)
        customer = pesanan.customer
        total = pesanan.total_harga()

        baris_baru = [
            {
                "id_pesanan": pesanan.id_pesanan,
                "tanggal_transaksi": tanggal,
                "nama_customer": customer.nama,
                "email_customer": customer.email,
                "alamat_customer": customer.alamat,
                "kode_barang": item.kode,
                "nama_barang": item.nama,
                "jumlah_dibeli": item.jumlah_dipesan,
                "harga_satuan": item.harga,
                "subtotal": item.subtotal(),
                "total_transaksi": total,
            }
            for item in pesanan.items
        ]

        try:
            with open(self.path_file, "a", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, fieldnames=KOLOM).writerows(baris_baru)
        except OSError as e:
            raise RiwayatPenjualanError(f"Gagal menulis ke '{self.path_file}': {e}") from e

        return len(baris_baru) 
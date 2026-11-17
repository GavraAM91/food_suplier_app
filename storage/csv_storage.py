import csv
import os
from datetime import datetime

from storage.base_storage import BaseStorage
from storage.execptions import StorageError, FormatFileError

NAMA_FILE_RIWAYAT = "history_penjualan.csv"

KOLOM_RIWAYAT = [
    "tanggal_transaksi",
    "id_pesanan",
    "nama_customer",
    "kode_barang",
    "nama_barang",
    "harga_satuan",
    "jumlah_dipesan",
    "subtotal",
    "total_transaksi",
]

FORMAT_TANGGAL = "%Y-%m-%d %H:%M:%S"

ENCODING = "utf-8-sig"


class CSVStorage(BaseStorage):
    """Menyimpan dan membaca history penjualan di file CSV."""

    def simpan_riwayat_penjualan(self, pesanan):
        if not pesanan.items:
            raise ValueError(
                f"Pesanan '{pesanan.id_pesanan}' tidak memiliki item, tidak ada yang dicatat."
            )

        # semua baris disiapkan lebih dulu, supaya kalau ada data yang bermasalah
        # tidak ada baris setengah jadi yang sempat tertulis ke file
        tanggal = datetime.now().strftime(FORMAT_TANGGAL)
        total = pesanan.total_harga()
        nama_customer = pesanan.customer.nama

        baris_baru = [
            {
                "tanggal_transaksi": tanggal,
                "id_pesanan": pesanan.id_pesanan,
                "nama_customer": nama_customer,
                "kode_barang": item.kode,
                "nama_barang": item.nama,
                "harga_satuan": item.harga,
                "jumlah_dipesan": item.jumlah_dipesan,
                "subtotal": item.subtotal(),
                "total_transaksi": total,
            }
            for item in pesanan.items
        ]

        path_file = self._path(NAMA_FILE_RIWAYAT)
        perlu_header = self._perlu_tulis_header(path_file)

        try:
            with open(path_file, "a", newline="", encoding=ENCODING) as f:
                writer = csv.DictWriter(f, fieldnames=KOLOM_RIWAYAT)
                if perlu_header:
                    writer.writeheader()
                writer.writerows(baris_baru)
        except OSError as e:
            raise StorageError(f"Gagal menulis ke '{path_file}': {e}") from e

        return len(baris_baru)

    def baca_riwayat_penjualan(self):
        path_file = self._path(NAMA_FILE_RIWAYAT)

        if not os.path.exists(path_file):
            return []

        try:
            with open(path_file, "r", newline="", encoding=ENCODING) as f:
                reader = csv.DictReader(f)

                if reader.fieldnames is None:  # file ada tapi kosong
                    return []
                if reader.fieldnames != KOLOM_RIWAYAT:
                    raise FormatFileError(
                        f"Header '{path_file}' tidak sesuai. Diharapkan: {KOLOM_RIWAYAT}"
                    )

                data = []
                for baris in reader:
                    # kolom berlebih ditampung DictReader di key None, kolom kurang bernilai None
                    if None in baris or None in baris.values():
                        raise FormatFileError(
                            f"Baris {reader.line_num} di '{path_file}' memiliki jumlah kolom yang tidak konsisten."
                        )
                    data.append(baris)
                return data
        except OSError as e:
            raise StorageError(f"Gagal membaca '{path_file}': {e}") from e
        except (csv.Error, UnicodeDecodeError) as e:
            raise FormatFileError(f"Isi '{path_file}' tidak dapat dibaca sebagai CSV: {e}") from e

    def _perlu_tulis_header(self, path_file):
        if not os.path.exists(path_file):
            return True

        try:
            with open(path_file, "r", newline="", encoding=ENCODING) as f:
                header = next(csv.reader(f), [])
        except OSError as e:
            raise StorageError(f"Gagal membaca '{path_file}': {e}") from e
        except (csv.Error, UnicodeDecodeError) as e:
            raise FormatFileError(f"Isi '{path_file}' tidak dapat dibaca sebagai CSV: {e}") from e

        if not header:
            return True
        if header != KOLOM_RIWAYAT:
            raise FormatFileError(
                f"Header '{path_file}' tidak sesuai. Diharapkan: {KOLOM_RIWAYAT}"
            )
        return False
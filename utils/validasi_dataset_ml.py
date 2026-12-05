import csv
import os
from datetime import datetime
from storage.csv_storage import ENCODING, FORMAT_TANGGAL, KOLOM_RIWAYAT
from storage.exceptions import FormatFileError, StorageError


def validasi_csv_retraining(path_file: str, min_hari: int = 7) -> list[dict]:
    if not os.path.exists(path_file):
        raise FileNotFoundError(f"File dataset CSV tidak ditemukan: '{path_file}'")

    try:
        with open(path_file, "r", newline="", encoding=ENCODING) as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                raise FormatFileError(f"File CSV '{path_file}' kosong.")

            if reader.fieldnames != KOLOM_RIWAYAT:
                raise FormatFileError(
                    f"Header CSV tidak sesuai standar. Diharapkan: {KOLOM_RIWAYAT}, "
                    f"ditemukan: {reader.fieldnames}"
                )

            data_valid = []
            tanggal_unik = set()

            for baris in reader:
                if None in baris or None in baris.values():
                    raise FormatFileError(
                        f"Baris {reader.line_num} memiliki jumlah kolom yang tidak konsisten."
                    )

                try:
                    dt = datetime.strptime(baris["tanggal_transaksi"].strip(), FORMAT_TANGGAL)
                    tanggal_unik.add(dt.date())
                except ValueError as e:
                    raise FormatFileError(
                        f"Format tanggal salah pada baris {reader.line_num}: "
                        f"'{baris['tanggal_transaksi']}'. Gunakan format '{FORMAT_TANGGAL}'."
                    ) from e

                try:
                    subtotal = float(baris["subtotal"])
                    qty = float(baris["jumlah_dipesan"])
                    if subtotal < 0 or qty < 0:
                        raise ValueError("Nilai tidak boleh negatif.")
                except ValueError as e:
                    raise FormatFileError(
                        f"Nilai numerik tidak valid pada baris {reader.line_num} "
                        f"(subtotal/jumlah_dipesan)."
                    ) from e

                data_valid.append(baris)

    except OSError as e:
        raise StorageError(f"Gagal membaca file '{path_file}': {e}") from e

    if len(tanggal_unik) < min_hari:
        raise ValueError(
            f"Data historis minimal membutuhkan {min_hari} hari berbeda untuk pelatihan "
            f"(ditemukan {len(tanggal_unik)} hari)."
        )

    return data_valid
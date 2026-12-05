import csv
import os
from datetime import datetime
import pandas as pd
from storage.csv_storage import ENCODING, FORMAT_TANGGAL, KOLOM_RIWAYAT
from storage.exceptions import FormatFileError, StorageError

KOLOM_EKSTERNAL = {
    "TransactionNo",
    "Date",
    "ProductNo",
    "ProductName",
    "Price",
    "Quantity",
    "CustomerNo",
    "Country",
}


def _konversi_format_eksternal(path_file: str, min_hari: int) -> list[dict]:
    
    try:
        df_raw = pd.read_csv(path_file)
    except Exception as e:
        raise FormatFileError(f"Gagal membaca dataset eksternal '{path_file}': {e}") from e

    if df_raw.empty:
        raise FormatFileError(f"File CSV '{path_file}' kosong.")

    df = df_raw.copy()
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df = df.dropna(subset=["Date", "Price", "Quantity"])

    # Abaikan baris retur/pembatalan (Quantity <= 0 atau Price < 0)
    df = df[(df["Quantity"] > 0) & (df["Price"] >= 0)].copy()

    tanggal_dt = pd.to_datetime(df["Date"], errors="coerce")
    df = df[tanggal_dt.notna()].copy()
    tanggal_dt = tanggal_dt[tanggal_dt.notna()]

    jumlah_hari = int(tanggal_dt.dt.date.nunique())
    if jumlah_hari < min_hari:
        raise ValueError(
            f"Data historis minimal membutuhkan {min_hari} hari berbeda untuk pelatihan "
            f"(ditemukan {jumlah_hari} hari)."
        )

    subtotal = df["Price"] * df["Quantity"]
    df_standar = pd.DataFrame(
        {
            "tanggal_transaksi": tanggal_dt.dt.strftime("%Y-%m-%d 00:00:00"),
            "id_pesanan": df["TransactionNo"].astype(str).str.strip(),
            "nama_customer": df["CustomerNo"].fillna("GUEST").astype(str).str.strip(),
            "kode_barang": df["ProductNo"].astype(str).str.strip(),
            "nama_barang": df["ProductName"].astype(str).str.strip(),
            "harga_satuan": df["Price"].astype(float),
            "jumlah_dipesan": df["Quantity"].astype(float),
            "subtotal": subtotal.astype(float),
            "total_transaksi": subtotal.astype(float),
        }
    )
    return df_standar.to_dict(orient="records")


def validasi_csv_retraining(path_file: str, min_hari: int = 7) -> list[dict]:
    """
    Memvalidasi dan menormalisasi file CSV untuk re-training model.
    Mendukung format internal CSVStorage (KOLOM_RIWAYAT) maupun format eksternal
    seperti Sales Transaction v.4a _2.csv.
    """
    if not os.path.exists(path_file):
        raise FileNotFoundError(f"File dataset CSV tidak ditemukan: '{path_file}'")

    try:
        with open(path_file, "r", newline="", encoding=ENCODING) as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                raise FormatFileError(f"File CSV '{path_file}' kosong.")
            header_bersih = [h.strip() for h in reader.fieldnames]
    except OSError as e:
        raise StorageError(f"Gagal membaca file '{path_file}': {e}") from e
    except (csv.Error, UnicodeDecodeError) as e:
        raise FormatFileError(f"Isi '{path_file}' tidak dapat dibaca sebagai CSV: {e}") from e

    # Jalur 1: Format dataset eksternal (Sales Transaction v.4a _2.csv)
    if KOLOM_EKSTERNAL.issubset(set(header_bersih)):
        return _konversi_format_eksternal(path_file, min_hari=min_hari)

    # Jalur 2: Format internal CSVStorage (KOLOM_RIWAYAT)
    if header_bersih != KOLOM_RIWAYAT:
        raise FormatFileError(
            f"Header CSV tidak sesuai standar. Diharapkan: {KOLOM_RIWAYAT} "
            f"atau format transaksi eksternal {sorted(KOLOM_EKSTERNAL)}, ditemukan: {header_bersih}"
        )

    try:
        with open(path_file, "r", newline="", encoding=ENCODING) as f:
            reader = csv.DictReader(f)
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
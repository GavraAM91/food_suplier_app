import pandas as pd


def siapkan_dataframe_transaksi(records: list[dict]) -> pd.DataFrame:
    
    if not records:
        raise ValueError("Dataset transaksi kosong, tidak dapat diproses.")

    df = pd.DataFrame(records)
    kolom_wajib = {"tanggal_transaksi", "kode_barang", "jumlah_dipesan", "subtotal"}
    kurang = kolom_wajib - set(df.columns)
    if kurang:
        raise ValueError(f"Kolom wajib tidak ditemukan pada dataset: {sorted(kurang)}")

    df["tanggal"] = pd.to_datetime(df["tanggal_transaksi"], errors="coerce").dt.normalize()
    df = df.dropna(subset=["tanggal"]).copy()
    if df.empty:
        raise ValueError("Tidak ada baris dengan format tanggal_transaksi yang valid.")

    df["subtotal"] = pd.to_numeric(df["subtotal"], errors="coerce").fillna(0.0).astype(float)
    df["jumlah_dipesan"] = (
        pd.to_numeric(df["jumlah_dipesan"], errors="coerce").fillna(0.0).astype(float)
    )
    df["kode_barang"] = df["kode_barang"].astype(str).str.strip()

    if "nama_barang" in df.columns:
        df["nama_barang"] = df["nama_barang"].astype(str).str.strip()
    else:
        df["nama_barang"] = df["kode_barang"]

    return df


def agregasi_pemasukan_harian(df: pd.DataFrame) -> pd.DataFrame:
    
    harian = (
        df.groupby("tanggal", as_index=False)["subtotal"]
        .sum()
        .rename(columns={"subtotal": "total_pemasukan"})
    )

    rentang_penuh = pd.date_range(harian["tanggal"].min(), harian["tanggal"].max(), freq="D")
    harian = (
        harian.set_index("tanggal")
        .reindex(rentang_penuh, fill_value=0.0)
        .rename_axis("tanggal")
        .reset_index()
    )
    return harian


def agregasi_qty_barang_harian(df: pd.DataFrame, kode_barang: str) -> tuple[pd.DataFrame, str]:
    
    kode_target = str(kode_barang).strip()
    df_barang = df[df["kode_barang"] == kode_target]

    if df_barang.empty:
        raise ValueError(f"Data penjualan untuk kode barang '{kode_target}' tidak ditemukan.")

    nama_barang = df_barang["nama_barang"].iloc[-1]
    harian = df_barang.groupby("tanggal", as_index=False)["jumlah_dipesan"].sum()

    # Gunakan rentang tanggal global dataset agar hari tanpa penjualan barang tercatat 0
    rentang_penuh = pd.date_range(df["tanggal"].min(), df["tanggal"].max(), freq="D")
    harian = (
        harian.set_index("tanggal")
        .reindex(rentang_penuh, fill_value=0.0)
        .rename_axis("tanggal")
        .reset_index()
    )
    return harian, nama_barang


def bangun_fitur_waktu(
    tanggal_series: pd.Series,
    tanggal_awal: pd.Timestamp,
    pakai_day_of_week: bool = True,
) -> pd.DataFrame:
    
    X = pd.DataFrame()
    X["day_index"] = (tanggal_series - tanggal_awal).dt.days.astype(float)

    if pakai_day_of_week:
        dow = pd.get_dummies(tanggal_series.dt.dayofweek, prefix="dow", dtype=float)
        for i in range(7):
            col = f"dow_{i}"
            X[col] = dow[col] if col in dow.columns else 0.0

    return X

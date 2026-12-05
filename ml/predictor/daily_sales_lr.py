from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

from ml.features.time_features import agregasi_pemasukan_harian, bangun_fitur_waktu

DEFAULT_MODEL_PATH = Path(__file__).resolve().parents[1] / "artifacts" / "sales_trend_lr.joblib"

HARI_INDONESIA = {
    0: "Senin",
    1: "Selasa",
    2: "Rabu",
    3: "Kamis",
    4: "Jumat",
    5: "Sabtu",
    6: "Minggu",
}


class DailySalesLinearPredictor:
    """
    Model 1: Regresi Linier untuk memprediksi tren total uang masuk (harga) harian
    selama 7 hari ke depan.
    """

    def __init__(self, pakai_day_of_week: bool = True, threshold_persen: float = 2.0):
        self.model = LinearRegression()
        self.pakai_day_of_week = pakai_day_of_week
        self.threshold_persen = threshold_persen
        self.tanggal_awal: pd.Timestamp | None = None
        self.tanggal_akhir: pd.Timestamp | None = None
        self.rata_rata_7_hari_terakhir: float = 0.0
        self.metrik_evaluasi: dict = {}

    def latih(self, df_transaksi: pd.DataFrame) -> dict:
        harian = agregasi_pemasukan_harian(df_transaksi)
        if len(harian) < 2:
            raise ValueError("Minimal dibutuhkan 2 hari data untuk melatih model regresi linier.")

        self.tanggal_awal = harian["tanggal"].min()
        self.tanggal_akhir = harian["tanggal"].max()
        self.rata_rata_7_hari_terakhir = float(harian["total_pemasukan"].tail(7).mean())

        X = bangun_fitur_waktu(
            harian["tanggal"],
            tanggal_awal=self.tanggal_awal,
            pakai_day_of_week=self.pakai_day_of_week,
        )
        y = harian["total_pemasukan"].values

        self.model.fit(X, y)
        y_pred = np.maximum(0.0, self.model.predict(X))

        self.metrik_evaluasi = {
            "jumlah_hari_latih": int(len(harian)),
            "tanggal_mulai": self.tanggal_awal.strftime("%Y-%m-%d"),
            "tanggal_akhir": self.tanggal_akhir.strftime("%Y-%m-%d"),
            "slope_harian": round(float(self.model.coef_[0]), 2),
            "mae": round(float(mean_absolute_error(y, y_pred)), 2),
            "rmse": round(float(np.sqrt(mean_squared_error(y, y_pred))), 2),
        }
        return self.metrik_evaluasi

    def prediksi_7_hari(self) -> dict:
        if self.tanggal_awal is None or self.tanggal_akhir is None:
            raise RuntimeError("Model belum dilatih. Panggil method latih() terlebih dahulu.")

        tanggal_depan = pd.date_range(
            self.tanggal_akhir + pd.Timedelta(days=1), periods=7, freq="D"
        )
        X_depan = bangun_fitur_waktu(
            pd.Series(tanggal_depan),
            tanggal_awal=self.tanggal_awal,
            pakai_day_of_week=self.pakai_day_of_week,
        )

        prediksi = np.maximum(0.0, self.model.predict(X_depan))
        rata_prediksi = float(prediksi.mean())
        slope = float(self.model.coef_[0])

        if self.rata_rata_7_hari_terakhir > 0:
            persen_perubahan = (
                (rata_prediksi - self.rata_rata_7_hari_terakhir)
                / self.rata_rata_7_hari_terakhir
                * 100.0
            )
        else:
            persen_perubahan = 100.0 if rata_prediksi > 0 else 0.0

        if slope > 0 and persen_perubahan > self.threshold_persen:
            status_tren = "Naik"
        elif slope < 0 and persen_perubahan < -self.threshold_persen:
            status_tren = "Turun"
        else:
            status_tren = "Stabil"

        return {
            "status_tren": status_tren,
            "slope_per_hari": round(slope, 2),
            "rata_rata_7_hari_terakhir": round(self.rata_rata_7_hari_terakhir, 2),
            "rata_rata_prediksi_7_hari": round(rata_prediksi, 2),
            "total_prediksi_7_hari": round(float(prediksi.sum()), 2),
            "proyeksi_perubahan_persen": round(persen_perubahan, 2),
            "evaluasi_model": self.metrik_evaluasi,
            "rincian_7_hari": [
                {
                    "tanggal": tgl.strftime("%Y-%m-%d"),
                    "hari": HARI_INDONESIA[tgl.dayofweek],
                    "prediksi_pemasukan": round(float(val), 2),
                }
                for tgl, val in zip(tanggal_depan, prediksi)
            ],
        }

    def simpan_model(self, path_file: Path | str = DEFAULT_MODEL_PATH) -> str:
        path = Path(path_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, path)
        return str(path)

    @classmethod
    def muat_model(cls, path_file: Path | str = DEFAULT_MODEL_PATH) -> "DailySalesLinearPredictor":
        path = Path(path_file)
        if not path.exists():
            raise FileNotFoundError(f"Artefak model belum tersedia di '{path}'.")
        return joblib.load(path)
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

from ml.features.time_features import agregasi_qty_barang_harian, bangun_fitur_waktu
from ml.predictors.daily_sales_lr import HARI_INDONESIA


class ItemTrendLinearPredictor:
    """
    Model 2: Regresi Linier untuk memprediksi kenaikan penjualan (qty) barang tertentu
    selama 7 hari ke depan.
    """

    def __init__(self, pakai_day_of_week: bool = False, threshold_persen: float = 2.0):
        self.model = LinearRegression()
        self.pakai_day_of_week = pakai_day_of_week
        self.threshold_persen = threshold_persen

    def analisis_dan_prediksi(self, df_transaksi: pd.DataFrame, kode_barang: str) -> dict:
        harian, nama_barang = agregasi_qty_barang_harian(df_transaksi, kode_barang)
        if len(harian) < 2:
            raise ValueError("Minimal dibutuhkan 2 hari data untuk memprediksi tren barang.")

        tanggal_awal = harian["tanggal"].min()
        tanggal_akhir = harian["tanggal"].max()

        X = bangun_fitur_waktu(
            harian["tanggal"],
            tanggal_awal=tanggal_awal,
            pakai_day_of_week=self.pakai_day_of_week,
        )
        y = harian["jumlah_dipesan"].values

        self.model.fit(X, y)
        y_pred_latih = np.maximum(0.0, self.model.predict(X))

        # Proyeksi 7 hari ke depan
        tanggal_depan = pd.date_range(tanggal_akhir + pd.Timedelta(days=1), periods=7, freq="D")
        X_depan = bangun_fitur_waktu(
            pd.Series(tanggal_depan),
            tanggal_awal=tanggal_awal,
            pakai_day_of_week=self.pakai_day_of_week,
        )
        prediksi_qty = np.maximum(0.0, self.model.predict(X_depan))

        slope = float(self.model.coef_[0])
        rata_7_terakhir = float(harian["jumlah_dipesan"].tail(7).mean())
        rata_7_depan = float(prediksi_qty.mean())

        if rata_7_terakhir > 0:
            persen_kenaikan = (rata_7_depan - rata_7_terakhir) / rata_7_terakhir * 100.0
        else:
            persen_kenaikan = 100.0 if rata_7_depan > 0 else 0.0

        if slope > 0 and persen_kenaikan > self.threshold_persen:
            status_tren = "Tren Naik"
        elif slope < 0 and persen_kenaikan < -self.threshold_persen:
            status_tren = "Tren Turun"
        else:
            status_tren = "Stabil"

        return {
            "kode_barang": str(kode_barang).strip(),
            "nama_barang": nama_barang,
            "status_tren": status_tren,
            "slope_qty_per_hari": round(slope, 4),
            "rata_rata_qty_7_hari_terakhir": round(rata_7_terakhir, 2),
            "rata_rata_prediksi_qty_7_hari": round(rata_7_depan, 2),
            "total_prediksi_qty_7_hari": round(float(prediksi_qty.sum()), 2),
            "proyeksi_kenaikan_persen": round(persen_kenaikan, 2),
            "evaluasi_model": {
                "mae": round(float(mean_absolute_error(y, y_pred_latih)), 2),
                "rmse": round(float(np.sqrt(mean_squared_error(y, y_pred_latih))), 2),
            },
            "rincian_7_hari": [
                {
                    "tanggal": tgl.strftime("%Y-%m-%d"),
                    "hari": HARI_INDONESIA[tgl.dayofweek],
                    "prediksi_qty": round(float(qty), 2),
                }
                for tgl, qty in zip(tanggal_depan, prediksi_qty)
            ],
        }
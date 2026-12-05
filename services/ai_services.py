from pathlib import Path
from ml.features.time_features import siapkan_dataframe_transaksi
from ml.predictor.daily_sales_lr import DEFAULT_MODEL_PATH, DailySalesLinearPredictor
from ml.predictor.item_trend_lr import ItemTrendLinearPredictor
from repositories.penjualan_repository import PenjualanRepository
from utils.validasi_dataset_ml import validasi_csv_retraining


class AIService:
    
    def __init__(
        self,
        penjualan_repo: PenjualanRepository | None = None,
        model_path: Path | str = DEFAULT_MODEL_PATH,
    ):
        self.penjualan_repo = penjualan_repo or PenjualanRepository()
        self.model_path = Path(model_path)

    def _muat_dataframe(self, gunakan_postgres: bool = True):
        if gunakan_postgres:
            records = self.penjualan_repo.ambil_semua_transaksi_db()
        else:
            records = self.penjualan_repo.ambil_semua_transaksi_csv()
        return siapkan_dataframe_transaksi(records)

    def retrain_dari_csv(self, path_csv_kustom: str | None = None) -> dict:
        
        if path_csv_kustom:
            records = validasi_csv_retraining(path_csv_kustom, min_hari=7)
        else:
            records = self.penjualan_repo.ambil_semua_transaksi_csv()

        df = siapkan_dataframe_transaksi(records)

        model_penjualan = DailySalesLinearPredictor(pakai_day_of_week=True)
        metrik = model_penjualan.latih(df)
        lokasi_tersimpan = model_penjualan.simpan_model(self.model_path)
        preview_prediksi = model_penjualan.prediksi_7_hari()

        return {
            "status": "berhasil_retrain",
            "sumber_csv": path_csv_kustom or "history_penjualan.csv",
            "artefak_model": lokasi_tersimpan,
            "metrik_evaluasi": metrik,
            "preview_prediksi_7_hari": preview_prediksi,
        }

    def prediksi_tren_penjualan_7_hari(self, gunakan_postgres: bool = True) -> dict:
        """
        Model 1: Memprediksi tren total uang masuk (harga) harian untuk 7 hari ke depan.
        """
        df = self._muat_dataframe(gunakan_postgres=gunakan_postgres)
        model_penjualan = DailySalesLinearPredictor(pakai_day_of_week=True)
        model_penjualan.latih(df)
        model_penjualan.simpan_model(self.model_path)
        return model_penjualan.prediksi_7_hari()

    def prediksi_tren_barang_7_hari(
        self, kode_barang: str, gunakan_postgres: bool = True
    ) -> dict:
        """
        Model 2: Memprediksi tren kenaikan penjualan (qty) barang tertentu untuk 7 hari ke depan.
        """
        df = self._muat_dataframe(gunakan_postgres=gunakan_postgres)
        model_barang = ItemTrendLinearPredictor(pakai_day_of_week=False)
        return model_barang.analisis_dan_prediksi(df, kode_barang=kode_barang)

    def analisis_tren_lengkap(
        self, kode_barang: str | None = None, gunakan_postgres: bool = True
    ) -> dict:
        
        df = self._muat_dataframe(gunakan_postgres=gunakan_postgres)

        model_penjualan = DailySalesLinearPredictor(pakai_day_of_week=True)
        model_penjualan.latih(df)
        model_penjualan.simpan_model(self.model_path)

        hasil = {
            "sumber_data": "PostgreSQL (db_octa_food)" if gunakan_postgres else "CSVStorage",
            "tren_penjualan_harian": model_penjualan.prediksi_7_hari(),
            "tren_barang_spesifik": None,
        }

        if kode_barang:
            model_barang = ItemTrendLinearPredictor(pakai_day_of_week=False)
            hasil["tren_barang_spesifik"] = model_barang.analisis_dan_prediksi(
                df, kode_barang=kode_barang
            )

        return hasil
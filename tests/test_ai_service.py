import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from services.ai_services import AIService
from storage.csv_storage import ENCODING, KOLOM_RIWAYAT


class TestAIService(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.temp_dir.name) / "retrain_test.csv"
        self.model_path = Path(self.temp_dir.name) / "model_test.joblib"

        rows = []
        for day in range(1, 15):
            tgl = f"2026-11-{day:02d} 10:00:00"
            qty_brg1 = 2 + day
            sub_brg1 = qty_brg1 * 15000
            rows.append(
                {
                    "tanggal_transaksi": tgl,
                    "id_pesanan": f"ORD-{day:03d}",
                    "nama_customer": "Budi",
                    "kode_barang": "BRG001",
                    "nama_barang": "Nasi Goreng Spesial",
                    "harga_satuan": "15000",
                    "jumlah_dipesan": str(qty_brg1),
                    "subtotal": str(sub_brg1),
                    "total_transaksi": str(sub_brg1),
                }
            )

        with open(self.csv_path, "w", newline="", encoding=ENCODING) as f:
            writer = csv.DictWriter(f, fieldnames=KOLOM_RIWAYAT)
            writer.writeheader()
            writer.writerows(rows)

        self.sample_records = rows

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_retrain_dari_csv(self):
        service = AIService(model_path=self.model_path)
        hasil = service.retrain_dari_csv(str(self.csv_path))

        self.assertEqual(hasil["status"], "berhasil_retrain")
        self.assertTrue(self.model_path.exists())
        self.assertEqual(hasil["preview_prediksi_7_hari"]["status_tren"], "Naik")
        self.assertEqual(len(hasil["preview_prediksi_7_hari"]["rincian_7_hari"]), 7)

    def test_analisis_tren_lengkap_postgres_mock(self):
        mock_repo = MagicMock()
        mock_repo.ambil_semua_transaksi_db.return_value = self.sample_records

        service = AIService(penjualan_repo=mock_repo, model_path=self.model_path)
        hasil = service.analisis_tren_lengkap(kode_barang="BRG001", gunakan_postgres=True)

        self.assertEqual(hasil["tren_penjualan_harian"]["status_tren"], "Naik")
        self.assertIsNotNone(hasil["tren_barang_spesifik"])
        self.assertEqual(hasil["tren_barang_spesifik"]["kode_barang"], "BRG001")
        self.assertEqual(hasil["tren_barang_spesifik"]["status_tren"], "Tren Naik")


if __name__ == "__main__":
    unittest.main()
import os 
import shutil 
import tempfile
import unittest
import csv
import sys

ROOT_PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_PROJECT)

from models import Customer, Pesanan, ItemBarang
from storage import (TxtStorage, JsonStorage, CSVStorage, StorageError, FormatFileError,FileNotFoundError)
from storage.csv_storage import KOLOM_RIWAYAT, NAMA_FILE_RIWAYAT, ENCODING

# test create pesanan
def buat_pesanan(id_pesanan="P1", items=None):
    customer = Customer("Leo", "leo@mail.com", "leo12345", "Surabaya", 100000)
    pesanan = Pesanan(id_pesanan, customer)
    if items is None:
        items = [
            ItemBarang("B001", "Tepung Terigu", 12000, 50, jumlah_dipesan=5),
            ItemBarang("BJ01", "Roti Tawar", 15000, 20, jumlah_dipesan=2),
        ]
    for item in items:
        pesanan.tambah_item(item)
    return pesanan


class StorageTestCase(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def tulis_mentah(self, nama_file, isi):
        with open(os.path.join(self.folder, nama_file), "w", encoding="utf-8") as f:
            f.write(isi)


class TestTxtStorage(StorageTestCase):
    def setUp(self):
        super().setUp()
        self.txt = TxtStorage(self.folder)

    def test_simpan_dan_baca(self):
        self.txt.simpan("stok.txt", ["Tepung: 45", "Gula: 30"])
        self.assertEqual(self.txt.baca("stok.txt"), ["Tepung: 45", "Gula: 30"])

    def test_simpan_menimpa_isi_lama(self):
        self.txt.simpan("stok.txt", ["lama"])
        self.txt.simpan("stok.txt", ["baru"])
        self.assertEqual(self.txt.baca("stok.txt"), ["baru"])

    def test_simpan_list_kosong_menghasilkan_file_kosong(self):
        self.txt.simpan("kosong.txt", [])
        self.assertEqual(self.txt.baca("kosong.txt"), [])

    def test_file_tidak_ada(self):
        with self.assertRaises(FileNotFoundError):
            self.txt.baca("tidak_ada.txt")

    def test_bukan_utf8_ditolak(self):
        with open(os.path.join(self.folder, "biner.txt"), "wb") as f:
            f.write(b"\xff\xfe\x00\x81")
        with self.assertRaises(FormatFileError):
            self.txt.baca("biner.txt")

    def test_folder_data_dibuat_otomatis(self):
        folder_baru = os.path.join(self.folder, "sub", "data")
        TxtStorage(folder_baru).simpan("a.txt", ["x"])
        self.assertTrue(os.path.isdir(folder_baru))


class TestJsonStorage(StorageTestCase):
    def setUp(self):
        super().setUp()
        self.json = JsonStorage(self.folder)

    def test_simpan_dan_baca_dict(self):
        data = {"saldo": 1000, "items": ["Roti Tawar"]}
        self.json.simpan("backup.json", data)
        self.assertEqual(self.json.baca("backup.json"), data)

    def test_simpan_dan_baca_list(self):
        self.json.simpan("daftar.json", [1, 2, 3])
        self.assertEqual(self.json.baca("daftar.json"), [1, 2, 3])

    def test_karakter_indonesia_tetap_terbaca(self):
        self.json.simpan("nama.json", {"nama": "Bu Sri Ñ"})
        self.assertEqual(self.json.baca("nama.json")["nama"], "Bu Sri Ñ")

    def test_data_tidak_bisa_diubah_ke_json(self):
        with self.assertRaises(StorageError):
            self.json.simpan("rusak.json", {"obj": object()})

    def test_json_rusak(self):
        self.tulis_mentah("rusak.json", "{ini bukan json")
        with self.assertRaises(FormatFileError):
            self.json.baca("rusak.json")

    def test_file_tidak_ada(self):
        with self.assertRaises(FileNotFoundError):
            self.json.baca("tidak_ada.json")


class TestCSVStorage(StorageTestCase):
    def setUp(self):
        super().setUp()
        self.csv = CSVStorage(self.folder)
        self.path = os.path.join(self.folder, NAMA_FILE_RIWAYAT)

    def test_simpan_membuat_header_dan_baris(self):
        jumlah = self.csv.simpan_riwayat_penjualan(buat_pesanan())
        self.assertEqual(jumlah, 2)
        with open(self.path, encoding=ENCODING, newline="") as f:
            rows = list(csv.reader(f))
        self.assertEqual(rows[0], KOLOM_RIWAYAT)
        self.assertEqual(len(rows), 3)

    def test_simpan_berulang_tidak_menduplikasi_header(self):
        self.csv.simpan_riwayat_penjualan(buat_pesanan("P1"))
        self.csv.simpan_riwayat_penjualan(buat_pesanan("P2"))
        with open(self.path, encoding=ENCODING, newline="") as f:
            rows = list(csv.reader(f))
        self.assertEqual(rows.count(KOLOM_RIWAYAT), 1)
        self.assertEqual(len(rows), 5)

    def test_baca_mengembalikan_nilai_benar(self):
        self.csv.simpan_riwayat_penjualan(buat_pesanan("P1"))
        data = self.csv.baca_riwayat_penjualan()
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]["id_pesanan"], "P1")
        self.assertEqual(data[0]["nama_customer"], "Leo")
        self.assertEqual(data[0]["kode_barang"], "B001")
        self.assertEqual(data[0]["subtotal"], "60000")
        self.assertEqual(data[0]["total_transaksi"], "90000")

    def test_baca_file_belum_ada_mengembalikan_list_kosong(self):
        self.assertEqual(self.csv.baca_riwayat_penjualan(), [])

    def test_baca_file_kosong_mengembalikan_list_kosong(self):
        self.tulis_mentah(NAMA_FILE_RIWAYAT, "")
        self.assertEqual(self.csv.baca_riwayat_penjualan(), [])

    def test_pesanan_tanpa_item_ditolak_dan_file_tidak_dibuat(self):
        with self.assertRaises(ValueError):
            self.csv.simpan_riwayat_penjualan(buat_pesanan(items=[]))
        self.assertFalse(os.path.exists(self.path))

    def test_header_tidak_sesuai_ditolak(self):
        self.tulis_mentah(NAMA_FILE_RIWAYAT, "kolom_asing,lain\n1,2\n")
        with self.assertRaises(FormatFileError):
            self.csv.baca_riwayat_penjualan()
        with self.assertRaises(FormatFileError):
            self.csv.simpan_riwayat_penjualan(buat_pesanan())

    def test_baris_kolom_kurang_ditolak(self):
        self.csv.simpan_riwayat_penjualan(buat_pesanan())
        with open(self.path, "a", encoding=ENCODING, newline="") as f:
            f.write("2026-01-01 10:00:00,P9,Ani\n")
        with self.assertRaises(FormatFileError):
            self.csv.baca_riwayat_penjualan()

    def test_baris_kolom_berlebih_ditolak(self):
        self.csv.simpan_riwayat_penjualan(buat_pesanan())
        with open(self.path, "a", encoding=ENCODING, newline="") as f:
            f.write(",".join(["x"] * (len(KOLOM_RIWAYAT) + 2)) + "\n")
        with self.assertRaises(FormatFileError):
            self.csv.baca_riwayat_penjualan()


if __name__ == "__main__":
    unittest.main()
import unittest
from models.bahan_mentah import BahanMentah
from models.bahan_jadi import BahanJadi
from repositories.inventaris_repository import InventarisRepository


class TestInventarisRepository(unittest.TestCase):

    def setUp(self):
        self.repo = InventarisRepository()
        self.beras = BahanMentah(
            kode="BM001",
            nama="Beras Premium",
            harga=12000,
            stok=100,
            satuan="kg",
            asal="Cianjur",
        )
        self.keripik = BahanJadi(
            kode="BJ001",
            nama="Keripik Singkong",
            harga=15000,
            stok=40,
            satuan="pack",
            kategori="Snack",
        )

    def test_simpan_dan_ambil(self):
        self.repo.simpan(self.beras)
        hasil = self.repo.ambil("BM001")
        self.assertIsNotNone(hasil)
        self.assertEqual(hasil.nama, "Beras Premium")
        self.assertEqual(hasil.stok, 100)

    def test_ambil_tidak_ada(self):
        hasil = self.repo.ambil("XXX")
        self.assertIsNone(hasil)

    def test_ambil_semua(self):
        self.repo.simpan(self.beras)
        self.repo.simpan(self.keripik)
        semua = self.repo.ambil_semua()
        self.assertEqual(len(semua), 2)

    def test_hapus(self):
        self.repo.simpan(self.beras)
        self.assertTrue(self.repo.hapus("BM001"))
        self.assertIsNone(self.repo.ambil("BM001"))
        self.assertFalse(self.repo.hapus("BM001"))

    def test_update_stok(self):
        self.repo.simpan(self.beras)
        updated = self.repo.update_stok("BM001", 80)
        self.assertEqual(updated.stok, 80)
        self.assertEqual(self.repo.ambil("BM001").stok, 80)

    def test_update_stok_tidak_ditemukan(self):
        with self.assertRaises(ValueError):
            self.repo.update_stok("XXX", 10)

    def test_cari_nama(self):
        self.repo.simpan(self.beras)
        self.repo.simpan(self.keripik)
        hasil = self.repo.cari_nama("beras")
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0].kode, "BM001")

    def test_cari_nama_tidak_ada(self):
        self.repo.simpan(self.beras)
        hasil = self.repo.cari_nama("minyak")
        self.assertEqual(len(hasil), 0)


if __name__ == "__main__":
    unittest.main()

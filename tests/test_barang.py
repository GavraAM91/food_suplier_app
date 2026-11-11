import unittest
from models.bahan_mentah import BahanMentah
from models.bahan_jadi import BahanJadi
from models.item_pesanan import ItemBarang


class TestBahanMentah(unittest.TestCase):

    def setUp(self):
        self.barang = BahanMentah(
            kode="BM001",
            nama="Beras",
            harga=12000,
            stok=100,
            satuan="kg",
            asal="Cianjur",
        )

    def test_atribut(self):
        self.assertEqual(self.barang.kode, "BM001")
        self.assertEqual(self.barang.nama, "Beras")
        self.assertEqual(self.barang.harga, 12000)
        self.assertEqual(self.barang.stok, 100)
        self.assertEqual(self.barang.satuan, "kg")
        self.assertEqual(self.barang.asal, "Cianjur")

    def test_tambah_stok(self):
        self.barang.tambah_stok(20)
        self.assertEqual(self.barang.stok, 120)

    def test_tambah_stok_negatif(self):
        with self.assertRaises(ValueError):
            self.barang.tambah_stok(-5)

    def test_kurangi_stok(self):
        self.barang.kurangi_stok(30)
        self.assertEqual(self.barang.stok, 70)

    def test_kurangi_stok_lebih_dari_sedia(self):
        with self.assertRaises(ValueError):
            self.barang.kurangi_stok(200)

    def test_kurangi_stok_negatif(self):
        with self.assertRaises(ValueError):
            self.barang.kurangi_stok(-1)

    def test_info(self):
        teks = self.barang.info()
        self.assertIn("Beras", teks)
        self.assertIn("BM001", teks)


class TestBahanJadi(unittest.TestCase):

    def setUp(self):
        self.barang = BahanJadi(
            kode="BJ001",
            nama="Keripik",
            harga=15000,
            stok=40,
            satuan="pack",
            kategori="Snack",
        )

    def test_atribut(self):
        self.assertEqual(self.barang.kode, "BJ001")
        self.assertEqual(self.barang.nama, "Keripik")
        self.assertEqual(self.barang.kategori, "Snack")
        self.assertEqual(self.barang.stok, 40)

    def test_tambah_dan_kurangi_stok(self):
        self.barang.tambah_stok(10)
        self.assertEqual(self.barang.stok, 50)
        self.barang.kurangi_stok(15)
        self.assertEqual(self.barang.stok, 35)

    def test_info(self):
        teks = self.barang.info()
        self.assertIn("Keripik", teks)
        self.assertIn("Snack", teks)


class TestItemBarang(unittest.TestCase):

    def setUp(self):
        self.item = ItemBarang(
            kode="BM001",
            nama="Beras",
            harga=12000,
            stok=100,
            jumlah_dipesan=5,
        )

    def test_subtotal(self):
        self.assertEqual(self.item.subtotal(), 60000)

    def test_info(self):
        teks = self.item.info()
        self.assertIn("Beras", teks)
        self.assertIn("5", teks)


if __name__ == "__main__":
    unittest.main()

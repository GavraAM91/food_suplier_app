import unittest
from models.bahan_mentah import BahanMentah
from models.bahan_jadi import BahanJadi

class TestBarang(unittest.TestCase):
    
    def test_inisialisasi_bahan_mentah(self):
        """Menguji pembentukan objek BahanMentah."""
        # Arrange & Act
        bm = BahanMentah("BM01", "Gandum", 15000, 50, "PT Tani Jaya")
        
        self.assertEqual(bm.id, "BM01")
        self.assertEqual(bm.nama, "Gandum")
        self.assertEqual(bm.harga, 15000)
        self.assertEqual(bm.stok, 50)
        self.assertEqual(bm.supplier, "PT Tani Jaya")

    def test_inisialisasi_bahan_jadi(self):
        """Menguji pembentukan objek BahanJadi."""
        bj = BahanJadi("BJ01", "Roti Tawar", 20000, 15, "2026-11-10")
        
        self.assertEqual(bj.nama, "Roti Tawar")
        self.assertEqual(bj.stok, 15)
        # Bahan jadi memiliki tanggal_produksi, bukan supplier
        self.assertEqual(bj.tanggal_produksi, "2026-11-10")

if __name__ == '__main__':
    unittest.main()
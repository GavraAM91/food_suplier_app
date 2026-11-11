import unittest
from utils.validasi_barang import validasi_stok_tidak_negatif, validasi_harga

class TestValidasiBarang(unittest.TestCase):
    
    def test_stok_valid(self):
        try:
            validasi_stok_tidak_negatif(10)
            validasi_stok_tidak_negatif(0)
        except ValueError:
            self.fail("validasi_stok_tidak_negatif memunculkan error pada nilai valid!")

    def test_stok_invalid_negatif(self):
        with self.assertRaises(ValueError):
            validasi_stok_tidak_negatif(-5)

    def test_harga_valid(self):
        try:
            validasi_harga(50000)
        except ValueError:
            self.fail("validasi_harga memunculkan error pada harga yang benar!")

    def test_harga_invalid_negatif(self):
        with self.assertRaises(ValueError):
            validasi_harga(-1000)

if __name__ == '__main__':
    unittest.main()
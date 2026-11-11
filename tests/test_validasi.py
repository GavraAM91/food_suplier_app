import unittest
from utils.validasi import (
    validasi_email,
    validasi_password,
    validasi_nama_pengguna,
)
from utils.validasi_barang import (
    validasi_kode,
    validasi_nama,
    validasi_harga,
    validasi_stok,
    validasi_input,
)
from utils.validasi_pesanan import (
    validasi_jumlah_pesanan,
)


class TestValidasiUmum(unittest.TestCase):

    def test_email_valid(self):
        self.assertTrue(validasi_email("budi@mail.com"))

    def test_email_kosong(self):
        with self.assertRaises(ValueError):
            validasi_email("")
        with self.assertRaises(ValueError):
            validasi_email(None)

    def test_email_terlalu_pendek(self):
        with self.assertRaises(ValueError):
            validasi_email("a@b")

    def test_password_valid(self):
        self.assertTrue(validasi_password("rahasia1"))

    def test_password_kosong(self):
        with self.assertRaises(ValueError):
            validasi_password("")
        with self.assertRaises(ValueError):
            validasi_password(None)

    def test_password_pendek(self):
        with self.assertRaises(ValueError):
            validasi_password("12345")

    def test_nama_pengguna_valid(self):
        self.assertTrue(validasi_nama_pengguna("Budi"))

    def test_nama_pengguna_kosong(self):
        with self.assertRaises(ValueError):
            validasi_nama_pengguna("")
        with self.assertRaises(ValueError):
            validasi_nama_pengguna("   ")

    def test_nama_pengguna_pendek(self):
        with self.assertRaises(ValueError):
            validasi_nama_pengguna("Ab")


class TestValidasiBarang(unittest.TestCase):

    def test_kode_valid(self):
        self.assertTrue(validasi_kode("BRG01"))

    def test_kode_kosong(self):
        with self.assertRaises(ValueError):
            validasi_kode("")
        with self.assertRaises(ValueError):
            validasi_kode(None)

    def test_kode_pendek(self):
        with self.assertRaises(ValueError):
            validasi_kode("AB")

    def test_nama_valid(self):
        self.assertTrue(validasi_nama("Beras Premium"))

    def test_nama_kosong(self):
        with self.assertRaises(ValueError):
            validasi_nama("")
        with self.assertRaises(ValueError):
            validasi_nama("   ")

    def test_harga_valid(self):
        self.assertTrue(validasi_harga(10000))
        self.assertTrue(validasi_harga(15.5))

    def test_harga_nol_atau_negatif(self):
        with self.assertRaises(ValueError):
            validasi_harga(0)
        with self.assertRaises(ValueError):
            validasi_harga(-100)

    def test_harga_bukan_angka(self):
        with self.assertRaises(ValueError):
            validasi_harga("sepuluh")
        with self.assertRaises(ValueError):
            validasi_harga(True)

    def test_stok_valid(self):
        validasi_stok(0)
        validasi_stok(10)

    def test_stok_negatif(self):
        with self.assertRaises(ValueError):
            validasi_stok(-1)

    def test_stok_bukan_integer(self):
        with self.assertRaises(ValueError):
            validasi_stok(1.5)
        with self.assertRaises(ValueError):
            validasi_stok("10")

    def test_input_valid(self):
        self.assertTrue(validasi_input("BRG01", "Gula", 12000, 50))


class TestValidasiPesanan(unittest.TestCase):

    def test_jumlah_valid(self):
        self.assertTrue(validasi_jumlah_pesanan(1))
        self.assertTrue(validasi_jumlah_pesanan(100))

    def test_jumlah_nol_atau_negatif(self):
        with self.assertRaises(ValueError):
            validasi_jumlah_pesanan(0)
        with self.assertRaises(ValueError):
            validasi_jumlah_pesanan(-5)

    def test_jumlah_bukan_integer(self):
        with self.assertRaises(ValueError):
            validasi_jumlah_pesanan(1.5)
        with self.assertRaises(ValueError):
            validasi_jumlah_pesanan("3")
        with self.assertRaises(ValueError):
            validasi_jumlah_pesanan(True)


if __name__ == "__main__":
    unittest.main()

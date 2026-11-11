import unittest
from repositories.inventaris_repository import InventarisRepository
from services.inventaris_service import InventarisService

class TestInventarisService(unittest.TestCase):
    
    def setUp(self):
        """
        Tahap Arrange (Persiapan):
        Fungsi ini dieksekusi otomatis oleh Python SEBELUM setiap fungsi test_ dijalankan.
        Tujuannya agar tiap skenario test menggunakan gudang (repository) yang masih kosong (fresh).
        """
        self.repo = InventarisRepository()
        self.service = InventarisService(self.repo)

    def test_tambah_bahan_mentah_berhasil(self):
        """Menguji apakah service berhasil memasukkan data ke repository."""
        # Act
        hasil = self.service.tambah_bahan_mentah("BM01", "Gula", 12000, 100, "PT Manis")
        
        # Assert
        semua_barang = self.repo.ambil_semua_barang()
        self.assertEqual(len(semua_barang), 1)
        self.assertEqual(semua_barang[0].nama, "Gula")
        self.assertIn("berhasil ditambahkan", hasil)

    def test_kurangi_stok_normal(self):
        """Menguji pengurangan stok untuk transaksi wajar."""
        # Arrange (Isi gudang dulu)
        self.service.tambah_bahan_mentah("BM02", "Garam", 5000, 20, "PT Asin")
        
        # Act (Kurangi 5 stok)
        self.service.kurangi_stok("BM02", 5)
        
        # Assert (Buktikan sisa stok jadi 15)
        barang = self.repo.cari_barang_by_id("BM02")
        self.assertEqual(barang.stok, 15)

    def test_kurangi_stok_melebihi_batas_ditolak(self):
        """
        Menguji skenario ekstrem: Apa yang terjadi jika user mencoba beli 50
        padahal stok di gudang cuma 10? Harus muncul ValueError dari layer utils.
        """
        # Arrange
        self.service.tambah_bahan_mentah("BM03", "Beras", 15000, 10, "PT Padi")
        
        with self.assertRaises(ValueError):
            self.service.kurangi_stok("BM03", 50)

if __name__ == '__main__':
    unittest.main()
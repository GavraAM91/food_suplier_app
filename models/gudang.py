class Gudang:
    # inisialisasi gudanng
    def __init__(self, id_gudang, nama_gudang, supplier_id=None, address="", phone="", capacity=None):
        self.id_gudang = id_gudang
        self.nama_gudang = nama_gudang
        self.supplier_id = supplier_id
        self.address = address
        self.phone = phone
        self.capacity = capacity
        self.daftar_barang = []

    @property
    def warehouse_name(self):
        return self.nama_gudang

    # tambah barang append
    def tambah_barang(self, barang):
        self.daftar_barang.append(barang)
    
    def check_barang(self, kode_barang):
        for b in self.daftar_barang:
            if b.kode == kode_barang:
                return b.kode
        return ""

    def kurangi_stok(self, kode_barang, jumlah):
        for b in self.daftar_barang:
            if b.kode == kode_barang and b.stok >= jumlah:
                b.kurangi_stok(jumlah)
                return True
        return False

    def check_stok(self, kode_barang):
        for b in self.daftar_barang:
            if b.kode == kode_barang:
                return b.stok
        return 0

    def __repr__(self):
        return f"Gudang(id={self.id_gudang}, nama={self.nama_gudang}, total_barang={len(self.daftar_barang)})"
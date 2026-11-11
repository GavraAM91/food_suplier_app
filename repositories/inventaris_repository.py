class InventarisRepository():
    def __init__(self):
        self.daftar_gudang = []
        self.daftar_supplier = []
        self._index_barang_ke_gudang = {}

    def tambah_gudang(self, gudang):
        self.daftar_gudang.append(gudang)
        self._reindex_gudang(gudang)

    def _reindex_gudang(self, gudang):
        for barang in gudang.daftar_barang:
            self._index_barang_ke_gudang[barang.kode] = gudang

    def tambah_barang_ke_gudang(self, kode_barang):
        gudang = self._index_barang_ke_gudang.get(kode_barang)

        if gudang is None:
            return None

        for b in gudang.daftar_barang:
            if b.kode == kode_barang:
                return b
        return None

    def tambah_barang(self, gudang, barang):
        gudang.tambah_barang(barang)
        self._index_barang_ke_gudang[barang.kode] = gudang

    def cari_barang_by_id(self, kode_barang):
        gudang = self._index_barang_ke_gudang.get(kode_barang)
        if gudang is None:
            return None

        for b in gudang.daftar_barang:
            if b.kode == kode_barang:
                return b
        return None

    def update_barang(self, barang):
        gudang = self._index_barang_ke_gudang.get(barang.kode)
        return gudang is not None

    def cari_gudang_dari_barang(self, kode_barang):
        return self._index_barang_ke_gudang.get(kode_barang)

    def semua_barang(self):
        hasil = []
        for gudang in self.daftar_gudang:
            hasil.extend(gudang.daftar_barang)
        return hasil

    def ambil_semua_barang(self):
        return self.semua_barang()

    def tambah_supplier(self, supplier):
        self.daftar_supplier.append(supplier)

    def cari_supplier(self, id_supplier):
        for s in self.daftar_supplier:
            if s.id_supplier == id_supplier:
                return s
        return None
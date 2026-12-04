from storage.database import Database as DB
from models.bahan_mentah import BarangMentah
from models.bahan_jadi import BarangJadi


class InventarisRepository:
    def __init__(self):
        self.daftar_gudang = []
        self.daftar_supplier = []
        self._index_barang_ke_gudang = {}

    # untuk mengekstrak apakah jenis barang jadi / barang mentah
    def _row_to_barang(self, row: dict):
        if not row:
            return None

        kode = row.get("product_id") or row.get("kode")
        nama = row.get("nama") or row.get("product_name", "")
        harga = row.get("harga") or row.get("price", 0)
        stok = row.get("stok") or row.get("stock", 0)
        jenis = row.get("jenis") or row.get("category", "Bahan Mentah")

        if jenis == "Bahan Jadi":
            return BarangJadi(
                kode=kode,
                nama=nama,
                harga=harga,
                stok=stok,
                tanggal_jadi=row.get("tanggal_jadi"),
                tanggal_kadaluarsa=row.get("tanggal_kadaluarsa"),
            )
        return BarangMentah(
            kode=kode,
            nama=nama,
            harga=harga,
            stok=stok,
            tanggal_kadaluarsa=row.get("tanggal_kadaluarsa"),
            satuan=row.get("satuan", "pcs"),
        )

    def tambah_gudang(self, gudang):
        # insert into warehouse
        DB.execute(
            "INSERT INTO warehouses (warehouse_id, supplier_id, warehous_name, address, phone, capacity) VALUES (%s,%s,%s,%s,%s,%s)",
            (gudang.id_gudang, gudang.supplier_id, gudang.warehouse_name, gudang.address, gudang.phone, gudang.capacity),
        )
        self.daftar_gudang.append(gudang)
        self._reindex_gudang(gudang)

    def _reindex_gudang(self, gudang):
        for barang in gudang.daftar_barang:
            self._index_barang_ke_gudang[barang.kode] = gudang

    def tambah_barang(self, gudang, barang):
        DB.execute(
            "INSERT INTO products (product_id, nama, harga, stok) VALUES (%s, %s, %s, %s)",
            (barang.kode, barang.nama, barang.harga, barang.stok),
        )
        DB.execute(
            "INSERT INTO inventory (warehouse_id, product_id, quantity) VALUES (%s, %s, %s)",
            (gudang.id_gudang, barang.kode, barang.stok),
        )
        gudang.tambah_barang(barang)
        self._index_barang_ke_gudang[barang.kode] = gudang

    def cari_barang_by_id(self, kode_barang):
        row = DB.select_one(
            "SELECT * FROM products WHERE product_id = %s",
            (kode_barang,),
        )
        return self._row_to_barang(row)

    def update_barang(self, barang):
        affected = DB.execute(
            "UPDATE products SET nama = %s, harga = %s, stok = %s WHERE product_id = %s",
            (barang.nama, barang.harga, barang.stok, barang.kode),
        )
        return affected > 0

    def hapus_barang(self, kode_barang):
        DB.execute(
            "DELETE FROM inventory WHERE product_id = %s",
            (kode_barang,),
        )
        affected = DB.execute(
            "DELETE FROM products WHERE product_id = %s",
            (kode_barang,),
        )
        self._index_barang_ke_gudang.pop(kode_barang, None)
        return affected > 0

    def cari_gudang_dari_barang(self, kode_barang):
        query = """
            SELECT
                i.warehouse_id,
                w.warehous_name,
                w.address
            FROM inventory i
            INNER JOIN warehouses w ON i.warehouse_id = w.warehouse_id
            WHERE i.product_id = %s
        """
        return DB.select(query, (kode_barang,))

    def semua_barang(self):
        rows = DB.select("SELECT * FROM products ORDER BY product_id ASC")
        return [self._row_to_barang(row) for row in rows]

    def ambil_semua_barang(self):
        return self.semua_barang()

    def tambah_supplier(self, supplier):
        DB.execute(
            """
            INSERT INTO users (user_id, name, email, phone, role, address)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (supplier.id_supplier, supplier.nama, supplier.email, supplier.kontak, "supplier", supplier.kota),
        )
        self.daftar_supplier.append(supplier)

    def cari_supplier(self, id_supplier):
        return DB.select_one(
            "SELECT * FROM users WHERE user_id = %s AND role = %s",
            (id_supplier, "supplier"),
        )
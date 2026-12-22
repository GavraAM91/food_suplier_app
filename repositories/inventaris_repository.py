import uuid
from storage.database import Database as DB
from models.bahan_mentah import BarangMentah
from models.bahan_jadi import BarangJadi


class InventarisRepository:
    def __init__(self):
        self.daftar_gudang = []
        self.daftar_supplier = []
        self._index_barang_ke_gudang = {}

    def _row_to_barang(self, row: dict):
        if not row:
            return None

        kode = row["product_id"]
        nama = row["product_name"]
        harga = float(row["unit_price"])
        stok_raw = float(row.get("stock_quantity", 0) or 0)
        stok = int(stok_raw) if stok_raw.is_integer() else stok_raw
        category_type = row.get("category_type", "bahan_mentah")
        expiry_date = str(row["expiry_date"]) if row.get("expiry_date") else ""

        if category_type == "bahan_jadi":
            return BarangJadi(
                kode=kode,
                nama=nama,
                harga=harga,
                stok=stok,
                tanggal_jadi="",
                tanggal_kadaluarsa=expiry_date,
            )
        return BarangMentah(
            kode=kode,
            nama=nama,
            harga=harga,
            stok=stok,
            tanggal_kadaluarsa=expiry_date,
            satuan=row.get("unit", "pcs"),
        )

    def tambah_gudang(self, gudang):
        DB.execute(
            """
            INSERT INTO warehouses (warehouse_id, supplier_id, warehouse_name, address, phone, capacity)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                gudang.id_gudang,
                gudang.supplier_id,
                gudang.warehouse_name,
                gudang.address,
                gudang.phone,
                gudang.capacity,
            ),
        )
        self.daftar_gudang.append(gudang)
        self._reindex_gudang(gudang)

    def _reindex_gudang(self, gudang):
        for barang in gudang.daftar_barang:
            self._index_barang_ke_gudang[barang.kode] = gudang

    def tambah_barang(self, gudang, barang, supplier_id: str | None = None, sku: str | None = None):
        category_type = "bahan_mentah" if isinstance(barang, BarangMentah) else "bahan_jadi"
        unit = getattr(barang, "satuan", "pcs")
        expiry_date = getattr(barang, "tanggal_kadaluarsa", None) or None
        sup_id = supplier_id or getattr(gudang, "supplier_id", None)
        if not sup_id:
            raise ValueError("supplier_id wajib diisi untuk menambahkan produk ke database.")

        sku_val = sku or barang.kode
        inv_id = f"INV-{uuid.uuid4().hex[:8].upper()}"

        DB.execute(
            """
            INSERT INTO products (
                product_id, supplier_id, sku, product_name,
                category_type, unit, unit_price, expiry_date
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                barang.kode,
                sup_id,
                sku_val,
                barang.nama,
                category_type,
                unit,
                barang.harga,
                expiry_date,
            ),
        )
        DB.execute(
            """
            INSERT INTO inventory (
                inventory_id, product_id, warehouse_id, stock_quantity, expiry_date
            )
            VALUES (%s, %s, %s, %s, %s)
            """,
            (inv_id, barang.kode, gudang.id_gudang, barang.stok, expiry_date),
        )
        gudang.tambah_barang(barang)
        self._index_barang_ke_gudang[barang.kode] = gudang

    def cari_barang_by_id(self, kode_barang):
        query = """
            SELECT
                p.*,
                COALESCE(SUM(i.stock_quantity), 0) AS stock_quantity
            FROM products p
            LEFT JOIN inventory i ON p.product_id = i.product_id
            WHERE p.product_id = %s
            GROUP BY p.product_id
        """
        row = DB.select_one(query, (kode_barang,))
        return self._row_to_barang(row)

    def update_barang(self, barang):
        expiry_date = getattr(barang, "tanggal_kadaluarsa", None) or None
        if expiry_date == "-":
            expiry_date = None

        if expiry_date is not None:
            affected_product = DB.execute(
                """
                UPDATE products
                SET product_name = %s, unit_price = %s, expiry_date = %s
                WHERE product_id = %s
                """,
                (barang.nama, barang.harga, expiry_date, barang.kode),
            )
            DB.execute(
                """
                UPDATE inventory
                SET stock_quantity = %s, expiry_date = %s, updated_at = CURRENT_TIMESTAMP
                WHERE product_id = %s
                """,
                (barang.stok, expiry_date, barang.kode),
            )
        else:
            affected_product = DB.execute(
                """
                UPDATE products
                SET product_name = %s, unit_price = %s
                WHERE product_id = %s
                """,
                (barang.nama, barang.harga, barang.kode),
            )
            DB.execute(
                """
                UPDATE inventory
                SET stock_quantity = %s, updated_at = CURRENT_TIMESTAMP
                WHERE product_id = %s
                """,
                (barang.stok, barang.kode),
            )
        return affected_product > 0

    def hapus_barang(self, kode_barang):
        DB.execute("DELETE FROM inventory WHERE product_id = %s", (kode_barang,))
        affected = DB.execute("DELETE FROM products WHERE product_id = %s", (kode_barang,))
        self._index_barang_ke_gudang.pop(kode_barang, None)
        return affected > 0

    def cari_gudang_dari_barang(self, kode_barang):
        query = """
            SELECT
                i.warehouse_id,
                w.warehouse_name,
                w.address,
                i.stock_quantity,
                p.supplier_id
            FROM inventory i
            INNER JOIN warehouses w ON i.warehouse_id = w.warehouse_id
            INNER JOIN products p ON i.product_id = p.product_id
            WHERE i.product_id = %s
        """
        return DB.select(query, (kode_barang,))

    def semua_barang(self):
        query = """
            SELECT
                p.*,
                COALESCE(SUM(i.stock_quantity), 0) AS stock_quantity
            FROM products p
            LEFT JOIN inventory i ON p.product_id = i.product_id
            GROUP BY p.product_id
            ORDER BY p.product_id ASC
        """
        rows = DB.select(query)
        return [self._row_to_barang(row) for row in rows]

    def ambil_semua_barang(self):
        return self.semua_barang()

    def tambah_supplier(self, supplier, password: str = "supplier123"):
        DB.execute(
            """
            INSERT INTO users (user_id, name, password, email, phone, role, address)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                supplier.id_supplier,
                supplier.nama,
                password,
                supplier.email,
                supplier.kontak,
                "supplier",
                supplier.kota,
            ),
        )
        self.daftar_supplier.append(supplier)

    def cari_supplier(self, id_supplier):
        return DB.select_one(
            "SELECT * FROM users WHERE user_id = %s AND role = %s",
            (id_supplier, "supplier"),
        )

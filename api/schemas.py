
from pydantic import BaseModel


class BarangBaruRequest(BaseModel):
    kode: str
    nama: str
    harga: float
    stok: float
    jenis: str = "bahan_mentah"
    satuan: str = "pcs"
    tanggal_jadi: str = ""
    tanggal_kadaluarsa: str = ""
    warehouse_id: str
    supplier_id: str


class UpdateBarangRequest(BaseModel):
    nama: str
    harga: float
    stok: float

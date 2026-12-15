
from fastapi import APIRouter, HTTPException

from models import BarangMentah, BarangJadi, Gudang
from api.schemas import BarangBaruRequest, UpdateBarangRequest


def create_barang_router(
    inventaris_service,
    inventaris_repo,
) -> APIRouter:

    router = APIRouter(prefix="/barang", tags=["Barang"])

    @router.get("")
    def get_semua_barang():
        daftar = inventaris_service.ambil_semua_barang()

        return [
            {
                "kode": b.kode,
                "nama": b.nama,
                "harga": b.harga,
                "stok": b.stok,
                "jenis": (
                    "bahan_mentah"
                    if isinstance(b, BarangMentah)
                    else "bahan_jadi"
                ),
                "satuan": getattr(b, "satuan", "pcs"),
                "tanggal_kadaluarsa": getattr(
                    b, "tanggal_kadaluarsa", ""
                ),
                "tanggal_jadi": getattr(b, "tanggal_jadi", ""),
            }
            for b in daftar
        ]

    @router.post("")
    def tambah_barang(body: BarangBaruRequest):
        try:
            gudang = Gudang(
                body.warehouse_id,
                "Gudang",
                supplier_id=body.supplier_id,
            )

            if body.jenis == "bahan_jadi":
                barang = BarangJadi(
                    body.kode,
                    body.nama,
                    body.harga,
                    body.stok,
                    body.tanggal_jadi,
                    body.tanggal_kadaluarsa,
                )
            elif body.jenis == "bahan_mentah":
                barang = BarangMentah(
                    body.kode,
                    body.nama,
                    body.harga,
                    body.stok,
                    body.tanggal_kadaluarsa,
                    body.satuan,
                )
            else:
                raise HTTPException(
                    status_code=400,
                    detail="Jenis barang tidak valid.",
                )

            inventaris_repo.tambah_barang(
                gudang,
                barang,
                supplier_id=body.supplier_id,
            )

            return {
                "status": "ok",
                "message": f"Barang '{body.nama}' berhasil ditambahkan.",
            }

        except HTTPException:
            raise

        except ValueError as e:
            raise HTTPException(
                status_code=400,
                detail=str(e),
            )

        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Terjadi kesalahan saat menambahkan barang.",
            )

    @router.put("/{kode}")
    def update_barang(
        kode: str,
        body: UpdateBarangRequest,
    ):
        try:
            barang = inventaris_repo.cari_barang_by_id(kode)

            if not barang:
                raise HTTPException(
                    status_code=404,
                    detail=f"Barang '{kode}' tidak ditemukan.",
                )

            barang.nama = body.nama
            barang.harga = body.harga
            barang.stok = body.stok

            pesan = inventaris_service.update_barang(barang)

            return {
                "status": "ok",
                "message": pesan,
            }

        except HTTPException:
            raise

        except ValueError as e:
            raise HTTPException(
                status_code=400,
                detail=str(e),
            )

    @router.delete("/{kode}")
    def hapus_barang(kode: str):
        try:
            pesan = inventaris_service.hapus_barang(kode)

            return {
                "status": "ok",
                "message": pesan,
            }

        except ValueError as e:
            raise HTTPException(
                status_code=404,
                detail=str(e),
            )

    return router

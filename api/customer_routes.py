from fastapi import APIRouter, HTTPException
from pydantic import BaseModel


class ProfileUpdate(BaseModel):
    nama: str
    email: str
    phone: str


class AddressUpdate(BaseModel):
    address: str


def create_customer_router(user_repo):
    router = APIRouter(prefix="/customer", tags=["Customer"])

    @router.get("/{customer_id}/profile")
    def get_profile(customer_id: str):
        user = user_repo.cari_dengan_id(customer_id)

        if not user:
            raise HTTPException(404, "Customer tidak ditemukan.")

        return {
            "data": {
                "user_id": user["user_id"],
                "nama": user.get("name", ""),
                "email": user.get("email", ""),
                "phone": user.get("phone", ""),
                "address": user.get("address", ""),
                "role": user.get("role", "customer").capitalize(),
                "saldo": float(user.get("saldo", 0) or 0),
            }
        }

    @router.put("/{customer_id}/profile")
    def update_profile(customer_id: str, body: ProfileUpdate):
        try:
            affected = user_repo.update_profil(
                customer_id,
                body.nama.strip(),
                body.email.strip(),
                body.phone.strip(),
            )

            if affected == 0:
                raise HTTPException(404, "Customer tidak ditemukan.")

            return {
                "status": "ok",
                "message": "Profil berhasil diperbarui.",
            }

        except HTTPException:
            raise
        except Exception:
            raise HTTPException(
                400,
                "Gagal memperbarui profil. Periksa email dan data akun.",
            )

    @router.put("/{customer_id}/address")
    def update_address(customer_id: str, body: AddressUpdate):
        address = body.address.strip()

        if len(address) < 5:
            raise HTTPException(400, "Alamat minimal 5 karakter.")

        affected = user_repo.update_alamat(customer_id, address)

        if affected == 0:
            raise HTTPException(404, "Customer tidak ditemukan.")

        return {
            "status": "ok",
            "message": "Alamat berhasil diperbarui.",
            "data": {"address": address},
        }

    return router

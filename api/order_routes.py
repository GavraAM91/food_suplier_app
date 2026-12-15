
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel


class CheckoutItem(BaseModel):
    kode: str
    jumlah: float


class CheckoutRequest(BaseModel):
    customer_id: str
    shipping_address: str
    items: list[CheckoutItem]
    idempotency_key: str


def create_order_router(order_repo, penjualan_service) -> APIRouter:
    router = APIRouter(prefix="/orders", tags=["Orders"])

    @router.post("/checkout")
    def checkout(body: CheckoutRequest):
        try:
            result = penjualan_service.proses_checkout_customer(
                customer_id=body.customer_id,
                customer_saldo=0,
                shipping_address=body.shipping_address,
                items_payload=[
                    item.model_dump() for item in body.items
                ],
                idempotency_key=body.idempotency_key,
            )
            return {
                "status": "ok",
                "message": "Pesanan berhasil dibuat.",
                "data": result,
            }

        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Terjadi kesalahan saat memproses pesanan.",
            )

    @router.get("/customer/{customer_id}")
    def get_order_customer(customer_id: str):
        return {
            "data": order_repo.ambil_order_customer(customer_id)
        }

    @router.get("/{order_id}/items")
    def get_order_items(order_id: str):
        return {
            "data": order_repo.ambil_item_order(order_id)
        }

    @router.get("/{order_id}/detail")
    def get_order_detail(order_id: str, customer_id: str):
        detail = order_repo.cari_order_detail(
            order_id,
            customer_id=customer_id,
        )

        if not detail:
            raise HTTPException(
                status_code=404,
                detail="Detail pesanan tidak ditemukan.",
            )

        return {"data": detail}

    return router
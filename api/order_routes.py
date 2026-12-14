from fastapi import APIRouter


def create_order_router(order_repo) -> APIRouter:
    router = APIRouter(prefix="/orders", tags=["Orders"])

    @router.get("/customer/{customer_id}")
    def get_order_customer(customer_id: str):
        return {"data": order_repo.ambil_order_customer(customer_id)}

    @router.get("/{order_id}/items")
    def get_order_items(order_id: str):
        return {"data": order_repo.ambil_item_order(order_id)}

    return router

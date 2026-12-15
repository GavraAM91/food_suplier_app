from dataclasses import dataclass, field


@dataclass
class CustomerState:
    """State UI sementara Customer selama sesi aplikasi berjalan."""

    products: list[dict] = field(default_factory=list)
    selected_product_code: str | None = None
    cart_items: dict[str, dict] = field(default_factory=dict)
    profile: dict = field(default_factory=dict)
    order_shipping_address: str = ""
    orders: list[dict] = field(default_factory=list)
    selected_order_id: str | None = None
    last_checkout_result: dict | None = None
    _listeners: list = field(default_factory=list, repr=False)

    def subscribe(self, callback):
        if callback not in self._listeners:
            self._listeners.append(callback)

    def notify(self):
        for cb in list(self._listeners):
            try:
                cb()
            except Exception:
                pass

    def get_product(self, kode: str) -> dict | None:
        return next((p for p in self.products if p.get("kode") == kode), None)

    def add_to_cart(self, product: dict, qty: int = 1) -> tuple[bool, str]:
        if qty < 1:
            return False, "Jumlah minimal 1."
        stok = int(float(product.get("stok", 0) or 0))
        if stok <= 0:
            return False, f"Stok {product.get('nama', 'produk')} sedang habis."

        kode = product["kode"]
        current = self.cart_items[kode]["jumlah"] if kode in self.cart_items else 0
        target = current + qty
        if target > stok:
            return False, f"Stok {product.get('nama', '')} hanya tersisa {stok}."

        self.cart_items[kode] = {
            "kode": kode,
            "product": dict(product),
            "jumlah": target,
        }
        self.notify()
        return True, f"{product.get('nama', 'Produk')} ({qty}x) ditambahkan ke keranjang."

    def update_cart_qty(self, kode: str, qty: int) -> tuple[bool, str]:
        if kode not in self.cart_items:
            return False, "Item tidak ditemukan di keranjang."
        if qty < 1:
            return False, "Jumlah minimal 1."
        product = self.get_product(kode) or self.cart_items[kode]["product"]
        stok = int(float(product.get("stok", 0) or 0))
        if qty > stok:
            return False, f"Stok {product.get('nama', '')} hanya tersisa {stok}."
        self.cart_items[kode]["product"] = dict(product)
        self.cart_items[kode]["jumlah"] = qty
        self.notify()
        return True, "Jumlah diperbarui."

    def remove_cart_item(self, kode: str):
        if kode in self.cart_items:
            self.cart_items.pop(kode)
            self.notify()

    def clear_cart(self):
        self.cart_items.clear()
        self.notify()

    def get_cart_list(self) -> list[dict]:
        res = []
        for kode, entry in self.cart_items.items():
            p = entry["product"]
            qty = entry["jumlah"]
            harga = float(p.get("harga", 0) or 0)
            res.append(
                {
                    "kode": kode,
                    "product": p,
                    "jumlah": qty,
                    "subtotal": harga * qty,
                }
            )
        return res

    def get_cart_total_qty(self) -> int:
        return sum(entry["jumlah"] for entry in self.cart_items.values())

    def get_cart_subtotal(self) -> float:
        return sum(
            float(e["product"].get("harga", 0) or 0) * e["jumlah"]
            for e in self.cart_items.values()
        )

    def get_effective_shipping_address(self) -> str:
        return (self.order_shipping_address or self.profile.get("address") or "").strip()

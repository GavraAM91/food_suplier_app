import customtkinter as ctk
from gui.customer.components.bottom_navigation import BottomNavigation
from gui.customer.components.dialogs import MobileToast
from gui.customer.navigation import CustomerNavigation
from gui.customer.pages import (
    CartPage,
    CatalogPage,
    CheckoutPage,
    OrderDetailPage,
    OrderHistoryPage,
    ProductDetailPage,
    ProfilePage,
    PurchaseResultPage,
)
from gui.customer.state.customer_state import CustomerState
from gui.theme import COLORS


class CustomerShell(ctk.CTkFrame):
    """Kerangka halaman Customer Mobile + Bottom Navigation (hanya memakai SharedBridge)."""

    def __init__(self, parent, bridge):
        super().__init__(parent, fg_color=COLORS["bg_main"])
        self.bridge = bridge
        self.state = CustomerState()
        self.navigation = CustomerNavigation(self)
        self._active_toast: MobileToast | None = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)

        self.content_area = ctk.CTkFrame(self, fg_color="transparent")
        self.content_area.grid(row=0, column=0, sticky="nsew")
        self.content_area.grid_rowconfigure(0, weight=1)
        self.content_area.grid_columnconfigure(0, weight=1)

        self.bottom_nav = BottomNavigation(
            self,
            on_navigate=lambda key: self.navigation.navigate(key),
        )
        self.bottom_nav.grid(row=1, column=0, sticky="ew")

        self.pages: dict[str, ctk.CTkFrame] = {
            "catalog": CatalogPage(self.content_area, self),
            "product_detail": ProductDetailPage(self.content_area, self),
            "cart": CartPage(self.content_area, self),
            "checkout": CheckoutPage(self.content_area, self),
            "purchase_result": PurchaseResultPage(self.content_area, self),
            "profile": ProfilePage(self.content_area, self),
            "order_history": OrderHistoryPage(self.content_area, self),
            "order_detail": OrderDetailPage(self.content_area, self),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self.state.subscribe(self._sync_cart_badge)
        self.load_profile()
        self.navigation.navigate("catalog")

    def load_profile(self):
        res = self.bridge.get_customer_profile()
        if res["ok"] and res.get("data"):
            self.state.profile = res["data"]

    def _sync_cart_badge(self):
        self.bottom_nav.update_cart_count(self.state.get_cart_total_qty())

    def set_bottom_nav_visible(self, visible: bool):
        if visible:
            self.bottom_nav.grid(row=1, column=0, sticky="ew")
        else:
            self.bottom_nav.grid_forget()

    def show_toast(self, message: str, kind: str = "success"):
        if self._active_toast is not None and self._active_toast.winfo_exists():
            self._active_toast.dismiss()
        self._active_toast = MobileToast(self, message=message, kind=kind)

    def handle_logout(self):
        self.bridge.logout()
        root = self.winfo_toplevel()
        if root is not None and root.winfo_exists():
            root.destroy()

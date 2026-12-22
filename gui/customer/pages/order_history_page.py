import customtkinter as ctk
from gui.customer.components.dialogs import MobileHeaderBar
from gui.customer.components.order_card import OrderCard
from gui.theme import COLORS, get_font


class OrderHistoryPage(ctk.CTkFrame):
    """Halaman Riwayat Pesanan (sesuai Desain Halaman Pesanan - Riwayat Pesanan.png)."""

    REFRESH_MS = 3000

    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell = shell
        self._job = None

        self.top_wrap = ctk.CTkFrame(self, fg_color="transparent")
        self.top_wrap.pack(fill="x", padx=10, pady=(4, 0))
        MobileHeaderBar(self.top_wrap, title="Riwayat Pesanan", on_back=self.shell.navigation.go_back).pack(fill="x")

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=10, pady=(4, 0))
        self.bind("<Destroy>", self._on_destroy)

    def _on_destroy(self, _event=None):
        if self._job:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None

    def on_show(self, **kwargs):
        self.refresh(**kwargs)
        self._schedule()

    def _schedule(self):
        if self._job:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None
        if self.winfo_exists():
            self._job = self.after(self.REFRESH_MS, self._tick)

    def _tick(self):
        self._job = None
        if not self.winfo_exists() or not self.winfo_ismapped():
            return
        try:
            self.refresh()
        finally:
            self._schedule()

    def refresh(self, **_kwargs):
        for w in self.scroll.winfo_children():
            w.destroy()

        ctk.CTkLabel(
            self.scroll, text="Memuat riwayat pesanan...", font=get_font(12), text_color=COLORS["text_muted"]
        ).pack(pady=24)
        self.update_idletasks()

        res = self.shell.bridge.get_customer_orders()
        for w in self.scroll.winfo_children():
            w.destroy()

        if not res["ok"]:
            ctk.CTkLabel(
                self.scroll,
                text=res.get("message", "Gagal memuat riwayat pesanan."),
                font=get_font(12),
                text_color=COLORS["error"],
                wraplength=300,
            ).pack(pady=(30, 10))
            ctk.CTkButton(
                self.scroll,
                text="Coba Lagi",
                height=34,
                corner_radius=17,
                fg_color=COLORS["primary"],
                font=get_font(12, "bold"),
                command=self.refresh,
            ).pack()
            return

        orders = res["data"]
        self.shell.state.orders = orders

        if not orders:
            card = ctk.CTkFrame(
                self.scroll,
                fg_color=COLORS["card_bg"],
                border_width=1,
                border_color=COLORS["card_border"],
                corner_radius=16,
            )
            card.pack(fill="x", padx=4, pady=16)
            ctk.CTkLabel(card, text="  Belum Ada Pesanan", font=get_font(15, "bold"), text_color=COLORS["text_dark"]).pack(
                pady=(28, 6)
            )
            ctk.CTkLabel(
                card,
                text="Pesanan yang Anda buat akan muncul di sini.",
                font=get_font(11),
                text_color=COLORS["text_muted"],
            ).pack(pady=(0, 14))
            ctk.CTkButton(
                card,
                text="Mulai Belanja",
                height=38,
                width=165,
                corner_radius=19,
                fg_color=COLORS["primary"],
                font=get_font(12, "bold"),
                command=lambda: self.shell.navigation.navigate("catalog"),
            ).pack(pady=(0, 26))
            return

        for order in orders:
            OrderCard(
                self.scroll,
                order=order,
                on_view_detail=lambda oid: self.shell.navigation.navigate("order_detail", order_id=oid),
            ).pack(fill="x", padx=4, pady=5)

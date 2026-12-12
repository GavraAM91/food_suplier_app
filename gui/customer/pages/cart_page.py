import customtkinter as ctk
from gui.customer.components.cart_item import CartItemCard
from gui.customer.components.dialogs import MobileHeaderBar
from gui.customer.dialogs.delete_cart_item_dialog import DeleteCartItemDialog
from gui.theme import COLORS, get_font
from utils.formatter import format_rupiah


class CartPage(ctk.CTkFrame):
    """Halaman Keranjang Kosong & Berisi (Desain Keranjang Kosong.png & Halaman Checkout Barang.png)."""

    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell = shell

        self.top_wrap = ctk.CTkFrame(self, fg_color="transparent")
        self.top_wrap.pack(fill="x", padx=10, pady=(4, 0))

        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True)

    def refresh(self, **_kwargs):
        for w in self.top_wrap.winfo_children():
            w.destroy()
        for w in self.body.winfo_children():
            w.destroy()

        items = self.shell.state.get_cart_list()
        MobileHeaderBar(
            self.top_wrap,
            title="Keranjang",
            on_back=self.shell.navigation.go_back,
            right_text="🗑" if items else None,
            on_right=self._confirm_clear_all if items else None,
        ).pack(fill="x")

        if not items:
            self._render_empty()
        else:
            self._render_filled(items)

    def _render_empty(self):
        center = ctk.CTkFrame(self.body, fg_color="transparent")
        center.place(relx=0.5, rely=0.46, anchor="center")

        ctk.CTkLabel(
            center,
            text="🛒",
            width=96,
            height=96,
            corner_radius=48,
            fg_color=COLORS["primary_soft"],
            text_color=COLORS["text_dark"],
            font=get_font(40),
        ).pack(pady=(0, 16))

        ctk.CTkLabel(
            center, text="Keranjang Belanja Kosong", font=get_font(17, "bold"), text_color=COLORS["text_dark"]
        ).pack(pady=(0, 6))

        ctk.CTkLabel(
            center,
            text="Belum ada bahan makanan di keranjang\nAnda. Yuk, mulai belanja kebutuhan dapur\nsekarang!",
            font=get_font(12),
            text_color=COLORS["text_muted"],
            justify="center",
        ).pack(pady=(0, 18))

        ctk.CTkButton(
            center,
            text="Mulai Belanja",
            height=42,
            width=190,
            corner_radius=21,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=get_font(13, "bold"),
            command=lambda: self.shell.navigation.navigate("catalog"),
        ).pack()

    def _render_filled(self, items: list[dict]):
        scroll = ctk.CTkScrollableFrame(self.body, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=(4, 4))

        for entry in items:
            CartItemCard(
                scroll,
                entry=entry,
                on_increment=self._increment,
                on_decrement=self._decrement,
                on_remove=self._confirm_remove,
                on_open_detail=lambda k: self.shell.navigation.navigate("product_detail", kode=k),
            ).pack(fill="x", padx=4, pady=4)

        footer = ctk.CTkFrame(self.body, fg_color="transparent")
        footer.pack(fill="x", side="bottom", padx=14, pady=(6, 12))

        subtotal = self.shell.state.get_cart_subtotal()

        r1 = ctk.CTkFrame(footer, fg_color="transparent")
        r1.pack(fill="x", pady=2)
        ctk.CTkLabel(r1, text="Subtotal", font=get_font(12), text_color=COLORS["text_muted"]).pack(side="left")
        ctk.CTkLabel(r1, text=format_rupiah(subtotal), font=get_font(12, "bold"), text_color=COLORS["text_dark"]).pack(
            side="right"
        )

        ctk.CTkFrame(footer, height=1, fg_color=COLORS["divider"]).pack(fill="x", pady=8)

        r2 = ctk.CTkFrame(footer, fg_color="transparent")
        r2.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(r2, text="Total", font=get_font(15, "bold"), text_color=COLORS["text_dark"]).pack(side="left")
        ctk.CTkLabel(r2, text=format_rupiah(subtotal), font=get_font(17, "bold"), text_color=COLORS["text_dark"]).pack(
            side="right"
        )

        ctk.CTkButton(
            footer,
            text="Lanjut ke Checkout  →",
            height=44,
            corner_radius=22,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=get_font(14, "bold"),
            command=lambda: self.shell.navigation.navigate("checkout"),
        ).pack(fill="x")

    def _increment(self, kode: str):
        entry = self.shell.state.cart_items.get(kode)
        if not entry:
            return
        ok, msg = self.shell.state.update_cart_qty(kode, entry["jumlah"] + 1)
        if not ok:
            self.shell.show_toast(msg, kind="warning")
        self.refresh()

    def _decrement(self, kode: str):
        entry = self.shell.state.cart_items.get(kode)
        if not entry:
            return
        if entry["jumlah"] <= 1:
            self._confirm_remove(entry["product"])
            return
        self.shell.state.update_cart_qty(kode, entry["jumlah"] - 1)
        self.refresh()

    def _confirm_remove(self, product: dict):
        nama = product.get("nama", "Produk")
        unit = product.get("unit") or "pcs"

        def do_remove():
            self.shell.state.remove_cart_item(product["kode"])
            self.shell.show_toast(f"{nama} dihapus dari keranjang.", kind="info")
            self.refresh()

        DeleteCartItemDialog(
            self.shell,
            heading="Hapus Barang dari Keranjang?",
            message=f"Apakah Anda yakin ingin menghapus {nama} ({unit}) dari keranjang?",
            on_confirm=do_remove,
        )

    def _confirm_clear_all(self):
        total_item = len(self.shell.state.cart_items)

        def do_clear():
            self.shell.state.clear_cart()
            self.shell.show_toast("Seluruh isi keranjang dihapus.", kind="info")
            self.refresh()

        DeleteCartItemDialog(
            self.shell,
            heading="Kosongkan Seluruh Keranjang?",
            message=f"Apakah Anda yakin ingin menghapus seluruh {total_item} jenis barang di keranjang?",
            on_confirm=do_clear,
        )

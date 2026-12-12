import customtkinter as ctk
from gui.customer.components.dialogs import MobileHeaderBar
from gui.customer.components.quantity_control import QuantityControl
from gui.theme import COLORS, get_font, get_initial_colors
from utils.formatter import format_rupiah


class ProductDetailPage(ctk.CTkFrame):
    """Halaman Detail Barang (sesuai Desain Detail Barang.png)."""

    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell = shell
        self.product: dict | None = None
        self.qty = 1

        self.top_wrap = ctk.CTkFrame(self, fg_color="transparent")
        self.top_wrap.pack(fill="x", padx=12, pady=(4, 0))
        MobileHeaderBar(self.top_wrap, title="Detail Produk", on_back=self.shell.navigation.go_back).pack(fill="x")

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=14)

        self.footer = ctk.CTkFrame(self, fg_color=COLORS["bg_main"])
        self.footer.pack(fill="x", side="bottom", padx=16, pady=(6, 16))

    def refresh(self, kode: str | None = None, **_kwargs):
        for w in self.scroll.winfo_children():
            w.destroy()
        for w in self.footer.winfo_children():
            w.destroy()

        target_kode = kode or self.shell.state.selected_product_code
        product = self.shell.state.get_product(target_kode) if target_kode else None
        if product is None:
            ctk.CTkLabel(
                self.scroll, text="Produk tidak ditemukan.", font=get_font(14, "bold"), text_color=COLORS["text_dark"]
            ).pack(pady=40)
            return

        self.product = product
        stok = int(float(product.get("stok", 0) or 0))
        self.qty = 1 if stok > 0 else 0

        nama = product.get("nama", "Produk")
        bg_ini, fg_ini = get_initial_colors(nama)

        # Kotak inisial besar sesuai Detail Barang.png
        hero = ctk.CTkFrame(self.scroll, fg_color=bg_ini, corner_radius=18, height=185)
        hero.pack(fill="x", pady=(6, 16))
        hero.pack_propagate(False)
        ctk.CTkLabel(
            hero,
            text=nama[:1].upper() or "P",
            font=get_font(58, "bold"),
            text_color=fg_ini,
        ).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            self.scroll,
            text=nama,
            font=get_font(20, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).pack(fill="x")

        badges = ctk.CTkFrame(self.scroll, fg_color="transparent")
        badges.pack(fill="x", pady=(8, 10))

        jenis = product.get("jenis") or "Bahan Mentah"
        is_jadi = "jadi" in jenis.lower()
        ctk.CTkLabel(
            badges,
            text=jenis,
            fg_color=COLORS["badge_jadi_bg"] if is_jadi else COLORS["badge_mentah_bg"],
            text_color=COLORS["badge_jadi_fg"] if is_jadi else COLORS["badge_mentah_fg"],
            corner_radius=10,
            font=get_font(10, "bold"),
            padx=12,
            pady=3,
        ).pack(side="left", padx=(0, 8))

        if stok > 0:
            s_bg, s_fg, s_txt = COLORS["success_soft"], COLORS["success_text"], f"Stok tersedia ({stok}) ✓"
        else:
            s_bg, s_fg, s_txt = COLORS["error_soft"], COLORS["error_text"], "Stok habis"
        ctk.CTkLabel(
            badges,
            text=s_txt,
            fg_color=s_bg,
            text_color=s_fg,
            corner_radius=10,
            font=get_font(10, "bold"),
            padx=12,
            pady=3,
        ).pack(side="left")

        price_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        price_row.pack(fill="x", pady=(2, 16))
        unit = product.get("unit") or "pcs"
        ctk.CTkLabel(
            price_row,
            text=format_rupiah(product.get("harga", 0)),
            font=get_font(22, "bold"),
            text_color=COLORS["primary"],
        ).pack(side="left")
        ctk.CTkLabel(
            price_row,
            text=f"  / {unit}",
            font=get_font(13),
            text_color=COLORS["text_muted"],
        ).pack(side="left", pady=(4, 0))

        ctk.CTkFrame(self.scroll, height=1, fg_color=COLORS["divider"]).pack(fill="x", pady=(0, 18))

        # Stepper centered
        self.qty_ctrl = QuantityControl(
            self.footer,
            quantity=self.qty,
            variant="circle",
            enabled=stok > 0,
            on_decrement=self._dec_qty,
            on_increment=self._inc_qty,
        )
        self.qty_ctrl.pack(pady=(0, 16))

        ctk.CTkButton(
            self.footer,
            text="Tambah ke Keranjang" if stok > 0 else "Stok Habis",
            height=46,
            corner_radius=23,
            fg_color=COLORS["primary"] if stok > 0 else COLORS["btn_disabled_bg"],
            hover_color=COLORS["primary_hover"] if stok > 0 else COLORS["btn_disabled_bg"],
            text_color="white" if stok > 0 else COLORS["btn_disabled_fg"],
            font=get_font(14, "bold"),
            state="normal" if stok > 0 else "disabled",
            command=self._add_to_cart,
        ).pack(fill="x")

    def _dec_qty(self):
        if self.qty > 1:
            self.qty -= 1
            self.qty_ctrl.set_quantity(self.qty)

    def _inc_qty(self):
        if not self.product:
            return
        stok = int(float(self.product.get("stok", 0) or 0))
        if self.qty < stok:
            self.qty += 1
            self.qty_ctrl.set_quantity(self.qty)
        else:
            self.shell.show_toast(f"Maksimal sesuai stok tersedia ({stok}).", kind="warning")

    def _add_to_cart(self):
        if not self.product:
            return
        ok, msg = self.shell.state.add_to_cart(self.product, self.qty)
        self.shell.show_toast(msg, kind="success" if ok else "warning")

import customtkinter as ctk
from gui.theme import COLORS, get_font, get_initial_colors
from utils.formatter import format_rupiah


class ProductCard(ctk.CTkFrame):
    """Kartu produk horizontal dengan kotak huruf inisial sesuai Desain Beranda _ Katalog.png."""

    def __init__(self, parent, product: dict, on_select):
        super().__init__(
            parent,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=16,
            cursor="hand2",
        )
        self.product = product
        self.on_select = on_select

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="x", padx=12, pady=12)

        nama = product.get("nama", "Produk")
        inisial = nama.strip()[:1].upper() or "P"
        bg_ini, fg_ini = get_initial_colors(nama)

        badge = ctk.CTkLabel(
            body,
            text=inisial,
            width=48,
            height=48,
            corner_radius=12,
            fg_color=bg_ini,
            text_color=fg_ini,
            font=get_font(18, "bold"),
        )
        badge.pack(side="left", padx=(0, 12))

        mid = ctk.CTkFrame(body, fg_color="transparent")
        mid.pack(side="left", fill="both", expand=True)

        name_lbl = ctk.CTkLabel(
            mid,
            text=nama,
            font=get_font(14, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        )
        name_lbl.pack(fill="x")

        jenis = product.get("jenis") or "Bahan Mentah"
        stok = int(float(product.get("stok", 0) or 0))
        sub_txt = f"•  {jenis}" if stok > 0 else f"•  {jenis} (Habis)"
        sub_lbl = ctk.CTkLabel(
            mid,
            text=sub_txt,
            font=get_font(11),
            text_color=COLORS["text_muted"] if stok > 0 else COLORS["error"],
            anchor="w",
        )
        sub_lbl.pack(fill="x", pady=(2, 0))

        right = ctk.CTkFrame(body, fg_color="transparent")
        right.pack(side="right", padx=(8, 0))

        price_lbl = ctk.CTkLabel(
            right,
            text=format_rupiah(product.get("harga", 0)),
            font=get_font(14, "bold"),
            text_color=COLORS["text_dark"],
            anchor="e",
        )
        price_lbl.pack(anchor="e")

        unit = product.get("unit") or "pcs"
        unit_lbl = ctk.CTkLabel(
            right,
            text=f"per {unit}",
            font=get_font(11),
            text_color=COLORS["text_muted"],
            anchor="e",
        )
        unit_lbl.pack(anchor="e", pady=(2, 0))

        for w in (self, body, badge, mid, name_lbl, sub_lbl, right, price_lbl, unit_lbl):
            w.bind("<Button-1>", lambda _e: self._handle_click())

    def _handle_click(self):
        if self.on_select:
            self.on_select(self.product)

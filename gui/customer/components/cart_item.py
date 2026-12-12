import customtkinter as ctk
from gui.customer.components.quantity_control import QuantityControl
from gui.theme import COLORS, get_font, get_initial_colors
from utils.formatter import format_rupiah


class CartItemCard(ctk.CTkFrame):
    """Baris item keranjang dengan huruf inisial sesuai Desain Halaman Checkout Barang.png."""

    def __init__(self, parent, entry: dict, on_increment, on_decrement, on_remove, on_open_detail=None):
        super().__init__(
            parent,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=16,
        )
        product = entry["product"]
        qty = entry["jumlah"]
        kode = entry["kode"]
        nama = product.get("nama", "Produk")
        unit = product.get("unit") or "pcs"
        harga = float(product.get("harga", 0) or 0)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="x", padx=12, pady=12)

        bg_ini, fg_ini = get_initial_colors(nama)
        badge = ctk.CTkLabel(
            body,
            text=nama[:1].upper() or "P",
            width=54,
            height=54,
            corner_radius=12,
            fg_color=bg_ini,
            text_color=fg_ini,
            font=get_font(20, "bold"),
            cursor="hand2",
        )
        badge.pack(side="left", padx=(0, 12))
        if on_open_detail:
            badge.bind("<Button-1>", lambda _e, k=kode: on_open_detail(k))

        right = ctk.CTkFrame(body, fg_color="transparent")
        right.pack(side="left", fill="both", expand=True)

        name_lbl = ctk.CTkLabel(
            right,
            text=nama,
            font=get_font(14, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
            cursor="hand2",
        )
        name_lbl.pack(fill="x")
        if on_open_detail:
            name_lbl.bind("<Button-1>", lambda _e, k=kode: on_open_detail(k))

        ctk.CTkLabel(
            right,
            text=unit,
            font=get_font(11),
            text_color=COLORS["text_muted"],
            anchor="w",
        ).pack(fill="x")

        ctk.CTkLabel(
            right,
            text=format_rupiah(harga),
            font=get_font(13, "bold"),
            text_color=COLORS["text_dark"],
            anchor="w",
        ).pack(fill="x", pady=(2, 6))

        controls = ctk.CTkFrame(right, fg_color="transparent")
        controls.pack(fill="x")

        QuantityControl(
            controls,
            quantity=qty,
            variant="pill",
            on_decrement=lambda k=kode: on_decrement(k),
            on_increment=lambda k=kode: on_increment(k),
        ).pack(side="left")

        ctk.CTkButton(
            controls,
            text="🗑",
            width=30,
            height=28,
            corner_radius=10,
            fg_color="transparent",
            hover_color=COLORS["error_soft"],
            text_color=COLORS["text_dark"],
            font=get_font(14),
            command=lambda p=product: on_remove(p),
        ).pack(side="right")

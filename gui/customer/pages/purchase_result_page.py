import customtkinter as ctk
from gui.theme import COLORS, get_font, get_initial_colors
from utils.formatter import format_rupiah


class PurchaseResultPage(ctk.CTkFrame):
    """Halaman Detail Pembelian — Pesanan Berhasil Dibuat (sesuai Desain Detail Pembelian.png)."""

    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell = shell

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=14, pady=(10, 0))

        self.footer = ctk.CTkFrame(self, fg_color=COLORS["bg_main"])
        self.footer.pack(fill="x", side="bottom", padx=16, pady=(6, 16))

    def refresh(self, order: dict | None = None, **_kwargs):
        for w in self.scroll.winfo_children():
            w.destroy()
        for w in self.footer.winfo_children():
            w.destroy()

        data = order or self.shell.state.last_checkout_result or {}

        ctk.CTkLabel(
            self.scroll,
            text="✓",
            width=60,
            height=60,
            corner_radius=30,
            fg_color=COLORS["success_bright"],
            text_color="white",
            font=get_font(26, "bold"),
        ).pack(pady=(8, 12))

        ctk.CTkLabel(
            self.scroll, text="Pesanan Berhasil Dibuat!", font=get_font(19, "bold"), text_color=COLORS["text_dark"]
        ).pack()
        ctk.CTkLabel(
            self.scroll,
            text="Terima kasih telah berbelanja di\nFood Supplier",
            font=get_font(12),
            text_color=COLORS["text_muted"],
            justify="center",
        ).pack(pady=(4, 14))

        # Order ID Green Card
        id_box = ctk.CTkFrame(self.scroll, fg_color=COLORS["success_soft"], corner_radius=14)
        id_box.pack(fill="x", padx=2, pady=(0, 12))
        id_inn = ctk.CTkFrame(id_box, fg_color="transparent")
        id_inn.pack(fill="x", padx=14, pady=12)

        il = ctk.CTkFrame(id_inn, fg_color="transparent")
        il.pack(side="left")
        ctk.CTkLabel(il, text="ID Pesanan", font=get_font(10), text_color=COLORS["text_muted"]).pack(anchor="w")
        ctk.CTkLabel(
            il,
            text=data.get("order_code") or data.get("order_id") or "-",
            font=get_font(15, "bold"),
            text_color=COLORS["text_dark"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            id_inn,
            text=data.get("status", "Diproses"),
            fg_color=COLORS["success"],
            text_color="white",
            corner_radius=12,
            font=get_font(10, "bold"),
            padx=12,
            pady=3,
        ).pack(side="right")

        # Date & Shipping Address
        for icon, lbl, val in [
            ("📅", "Tanggal", str(data.get("ordered_at", "-"))),
            ("📍", "Alamat Pengiriman", str(data.get("shipping_address", "-"))),
        ]:
            r = ctk.CTkFrame(self.scroll, fg_color="transparent")
            r.pack(fill="x", padx=6, pady=5)
            ctk.CTkLabel(r, text=icon, font=get_font(16), width=26).pack(side="left", padx=(0, 10))
            col = ctk.CTkFrame(r, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(col, text=lbl, font=get_font(10), text_color=COLORS["text_muted"]).pack(anchor="w")
            ctk.CTkLabel(
                col, text=val, font=get_font(12, "bold"), text_color=COLORS["text_dark"], wraplength=270, justify="left"
            ).pack(anchor="w")

        ctk.CTkFrame(self.scroll, height=1, fg_color=COLORS["divider"]).pack(fill="x", padx=4, pady=12)

        ctk.CTkLabel(
            self.scroll, text="Detail Pesanan", font=get_font(14, "bold"), text_color=COLORS["text_dark"], anchor="w"
        ).pack(fill="x", padx=4, pady=(0, 8))

        for item in data.get("items", []):
            nama = item.get("nama") or item.get("product_name") or "-"
            unit = item.get("satuan") or item.get("unit") or ""
            qty = item.get("jumlah") or item.get("quantity") or 1
            harga = float(item.get("harga_satuan") or item.get("unit_price_snapshot") or 0)
            sub = float(item.get("subtotal") or item.get("line_total") or (harga * qty))
            bg_ini, fg_ini = get_initial_colors(nama)

            r = ctk.CTkFrame(self.scroll, fg_color="transparent")
            r.pack(fill="x", padx=4, pady=5)
            ctk.CTkLabel(
                r,
                text=nama[:1].upper() or "P",
                width=40,
                height=40,
                corner_radius=10,
                fg_color=bg_ini,
                text_color=fg_ini,
                font=get_font(15, "bold"),
            ).pack(side="left", padx=(0, 10))
            col = ctk.CTkFrame(r, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(col, text=f"{nama} {unit}".strip(), font=get_font(12, "bold"), text_color=COLORS["text_dark"]).pack(
                anchor="w"
            )
            ctk.CTkLabel(
                col, text=f"{qty} x {format_rupiah(harga)}", font=get_font(10), text_color=COLORS["text_muted"]
            ).pack(anchor="w")
            ctk.CTkLabel(r, text=format_rupiah(sub), font=get_font(12, "bold"), text_color=COLORS["text_dark"]).pack(
                side="right"
            )

        ctk.CTkFrame(self.footer, height=1, fg_color=COLORS["divider"]).pack(fill="x", pady=(0, 10))
        tot = ctk.CTkFrame(self.footer, fg_color="transparent")
        tot.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(tot, text="Total Pembayaran", font=get_font(13, "bold"), text_color=COLORS["text_dark"]).pack(
            side="left"
        )
        ctk.CTkLabel(
            tot,
            text=format_rupiah(data.get("total_amount", 0)),
            font=get_font(16, "bold"),
            text_color=COLORS["text_dark"],
        ).pack(side="right")

        ctk.CTkButton(
            self.footer,
            text="Kembali ke Beranda",
            height=44,
            corner_radius=22,
            fg_color=COLORS["primary_soft"],
            hover_color="#DBEAFE",
            text_color=COLORS["primary"],
            font=get_font(13, "bold"),
            command=self.shell.navigation.reset_to_home,
        ).pack(fill="x")

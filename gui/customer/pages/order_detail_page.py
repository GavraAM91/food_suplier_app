import customtkinter as ctk
from gui.customer.components.dialogs import MobileHeaderBar
from gui.theme import COLORS, get_font, get_initial_colors
from utils.formatter import format_rupiah


class OrderDetailPage(ctk.CTkFrame):
    """Halaman Detail Riwayat Pesanan (sesuai Desain Detail Riwayat Pesanan v2.png)."""

    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell = shell

        self.top_wrap = ctk.CTkFrame(self, fg_color="transparent")
        self.top_wrap.pack(fill="x", padx=10, pady=(4, 0))
        MobileHeaderBar(self.top_wrap, title="Detail Pesanan", on_back=self.shell.navigation.go_back).pack(fill="x")

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=12)

        self.footer = ctk.CTkFrame(self, fg_color=COLORS["bg_main"])
        self.footer.pack(fill="x", side="bottom", padx=16, pady=(6, 16))

    def refresh(self, order_id: str | None = None, **_kwargs):
        for w in self.scroll.winfo_children():
            w.destroy()
        for w in self.footer.winfo_children():
            w.destroy()

        target_id = order_id or self.shell.state.selected_order_id
        if not target_id:
            ctk.CTkLabel(self.scroll, text="ID pesanan tidak tersedia.", font=get_font(13)).pack(pady=40)
            return

        self.shell.state.selected_order_id = target_id
        res = self.shell.bridge.get_order_detail(target_id)
        if not res["ok"] or not res["data"]:
            ctk.CTkLabel(
                self.scroll, text=res.get("message", "Detail pesanan tidak ditemukan."), font=get_font(12), text_color=COLORS["error"]
            ).pack(pady=40)
            return

        order = res["data"]
        status = order.get("status", "Diproses")
        is_done = status.lower() in ("selesai", "completed")
        status_lbl = "Selesai" if is_done else "Diproses"

        ctk.CTkLabel(
            self.scroll,
            text="✓",
            width=58,
            height=58,
            corner_radius=29,
            fg_color=COLORS["success_bright"],
            text_color="white",
            font=get_font(26, "bold"),
        ).pack(pady=(6, 10))

        ctk.CTkLabel(
            self.scroll,
            text="Pesanan Telah Selesai!" if is_done else "Pesanan Berhasil Dibuat!",
            font=get_font(18, "bold"),
            text_color=COLORS["text_dark"],
        ).pack()
        ctk.CTkLabel(
            self.scroll,
            text="Terima kasih telah berbelanja di Food Supplier",
            font=get_font(11),
            text_color=COLORS["text_muted"],
        ).pack(pady=(2, 12))

        id_box = ctk.CTkFrame(self.scroll, fg_color=COLORS["success_soft"], corner_radius=14)
        id_box.pack(fill="x", padx=4, pady=(0, 10))
        id_inn = ctk.CTkFrame(id_box, fg_color="transparent")
        id_inn.pack(fill="x", padx=14, pady=10)
        il = ctk.CTkFrame(id_inn, fg_color="transparent")
        il.pack(side="left")
        ctk.CTkLabel(il, text="ID Pesanan", font=get_font(10), text_color=COLORS["text_muted"]).pack(anchor="w")
        ctk.CTkLabel(
            il,
            text=order.get("order_code") or order.get("order_id") or "-",
            font=get_font(15, "bold"),
            text_color=COLORS["text_dark"],
        ).pack(anchor="w")
        ctk.CTkLabel(
            id_inn,
            text=status_lbl,
            fg_color=COLORS["success"],
            text_color="white",
            corner_radius=12,
            font=get_font(10, "bold"),
            padx=12,
            pady=3,
        ).pack(side="right")

        meta = ctk.CTkFrame(
            self.scroll, fg_color=COLORS["card_bg"], border_width=1, border_color=COLORS["card_border"], corner_radius=14
        )
        meta.pack(fill="x", padx=4, pady=(0, 12))
        mb = ctk.CTkFrame(meta, fg_color="transparent")
        mb.pack(fill="x", padx=12, pady=10)
        for idx, (lbl, val) in enumerate(
            [
                ("Tanggal", str(order.get("ordered_at", "-"))),
                ("Alamat Pengiriman", str(order.get("shipping_address", "-"))),
            ]
        ):
            if idx > 0:
                ctk.CTkFrame(mb, height=1, fg_color=COLORS["divider"]).pack(fill="x", pady=6)
            ctk.CTkLabel(mb, text=lbl, font=get_font(10), text_color=COLORS["text_muted"]).pack(anchor="w")
            ctk.CTkLabel(
                mb, text=val, font=get_font(12, "bold"), text_color=COLORS["text_dark"], wraplength=290, justify="left"
            ).pack(anchor="w")

        ctk.CTkLabel(
            self.scroll, text="Detail Pesanan", font=get_font(14, "bold"), text_color=COLORS["text_dark"], anchor="w"
        ).pack(fill="x", padx=6, pady=(0, 6))

        items_box = ctk.CTkFrame(
            self.scroll, fg_color=COLORS["card_bg"], border_width=1, border_color=COLORS["card_border"], corner_radius=14
        )
        items_box.pack(fill="x", padx=4, pady=(0, 10))
        for idx, item in enumerate(order.get("items", [])):
            if idx > 0:
                ctk.CTkFrame(items_box, height=1, fg_color=COLORS["divider"]).pack(fill="x", padx=12)
            nama = item.get("nama") or item.get("product_name") or "-"
            unit = item.get("satuan") or item.get("unit") or ""
            qty = item.get("jumlah") or item.get("quantity") or 1
            harga = float(item.get("harga_satuan") or item.get("unit_price_snapshot") or 0)
            sub = float(item.get("subtotal") or item.get("line_total") or (harga * qty))
            bg_ini, fg_ini = get_initial_colors(nama)

            r = ctk.CTkFrame(items_box, fg_color="transparent")
            r.pack(fill="x", padx=12, pady=8)
            ctk.CTkLabel(
                r,
                text=nama[:1].upper() or "P",
                width=38,
                height=38,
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

        tot = ctk.CTkFrame(self.footer, fg_color="transparent")
        tot.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(tot, text="Total Pembayaran", font=get_font(13, "bold"), text_color=COLORS["text_dark"]).pack(
            side="left"
        )
        ctk.CTkLabel(
            tot,
            text=format_rupiah(order.get("total_amount", 0)),
            font=get_font(16, "bold"),
            text_color=COLORS["text_dark"],
        ).pack(side="right")

        ctk.CTkButton(
            self.footer,
            text="Kembali ke Riwayat Pesanan",
            height=44,
            corner_radius=22,
            fg_color=COLORS["btn_outline_bg"],
            hover_color=COLORS["primary_soft"],
            border_width=1.5,
            border_color=COLORS["primary"],
            text_color=COLORS["primary"],
            font=get_font(13, "bold"),
            command=lambda: self.shell.navigation.navigate("order_history"),
        ).pack(fill="x")

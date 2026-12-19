import customtkinter as ctk
from gui.theme import COLORS, get_font
from utils.formatter import format_rupiah


class OrderCard(ctk.CTkFrame):
    """Kartu riwayat pesanan sesuai Desain Halaman Pesanan - Riwayat Pesanan.png."""

    def __init__(self, parent, order: dict, on_view_detail):
        super().__init__(
            parent,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=16,
        )
        order_id = order.get("order_id") or order.get("order_code") or "-"
        order_code = order.get("order_code") or order_id
        status_raw = str(order.get("status", "pending")).lower()
        is_done = status_raw in ("selesai", "completed")
        _map = {
            "pending": "Menunggu Konfirmasi",
            "paid": "Menunggu Konfirmasi",
            "processing": "Sedang di Proses",
            "accepted": "Sedang di Proses",
            "shipped": "Sedang di Antar",
            "completed": "Paket Diterima",
            "selesai": "Paket Diterima",
            "rejected": "Ditolak",
        }
        status_label = _map.get(status_raw, status_raw)
        is_shipped = status_raw == "shipped"

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="x", padx=14, pady=12)

        top = ctk.CTkFrame(body, fg_color="transparent")
        top.pack(fill="x")

        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left")
        ctk.CTkLabel(left, text=order_code, font=get_font(13, "bold"), text_color=COLORS["text_dark"]).pack(anchor="w")
        ctk.CTkLabel(
            left, text=str(order.get("ordered_at", "-")), font=get_font(10), text_color=COLORS["text_muted"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            top,
            text=status_label,
            fg_color=(COLORS["badge_done_bg"] if is_done else (COLORS.get("primary_soft", COLORS["success_soft"]) if is_shipped else COLORS["success_soft"])),
            text_color=(COLORS["badge_done_fg"] if is_done else (COLORS.get("primary", COLORS["success_text"]) if is_shipped else COLORS["success_text"])),
            corner_radius=10,
            font=get_font(10, "bold"),
            padx=10,
            pady=2,
        ).pack(side="right")

        ctk.CTkFrame(body, height=1, fg_color=COLORS["divider"]).pack(fill="x", pady=8)

        items = order.get("items") or []
        if len(items) == 1:
            it = items[0]
            nm = it.get("nama") or it.get("product_name") or "-"
            qty = it.get("jumlah") or it.get("quantity") or 1
            unit = it.get("satuan") or it.get("unit") or ""
            summary = f"{nm} {unit} ({qty}x)".strip()
        elif len(items) == 2:
            summary = ", ".join(
                f"{it.get('nama') or it.get('product_name', '-')} ({it.get('jumlah') or it.get('quantity', 1)}x)"
                for it in items
            )
        elif len(items) > 2:
            n0 = items[0].get("nama") or items[0].get("product_name", "-")
            n1 = items[1].get("nama") or items[1].get("product_name", "-")
            summary = f"{n0}, {n1} +{len(items) - 2} lainnya"
        else:
            summary = "Lihat detail untuk daftar barang"

        ctk.CTkLabel(
            body, text=summary, font=get_font(11), text_color=COLORS["text_body"], anchor="w", wraplength=310, justify="left"
        ).pack(fill="x")

        ctk.CTkFrame(body, height=1, fg_color=COLORS["divider"]).pack(fill="x", pady=8)

        bottom = ctk.CTkFrame(body, fg_color="transparent")
        bottom.pack(fill="x")
        tot_box = ctk.CTkFrame(bottom, fg_color="transparent")
        tot_box.pack(side="left")
        ctk.CTkLabel(tot_box, text="Total  ", font=get_font(11), text_color=COLORS["text_muted"]).pack(side="left")
        ctk.CTkLabel(
            tot_box,
            text=format_rupiah(order.get("total_amount", 0)),
            font=get_font(13, "bold"),
            text_color=COLORS["text_dark"],
        ).pack(side="left")

        ctk.CTkButton(
            bottom,
            text="Lihat Detail  ›",
            fg_color="transparent",
            hover_color=COLORS["primary_soft"],
            text_color=COLORS["primary"],
            font=get_font(11, "bold"),
            width=92,
            height=26,
            command=lambda oid=order_id: on_view_detail(oid),
        ).pack(side="right")

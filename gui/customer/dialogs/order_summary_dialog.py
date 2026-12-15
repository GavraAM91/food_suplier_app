import customtkinter as ctk
from gui.customer.components.dialogs import CustomerDialogBase, load_asset_image
from gui.theme import COLORS, get_font
from utils.formatter import format_rupiah


class OrderSummaryDialog(CustomerDialogBase):
    """Popup Riwayat Pesanan ringkas (sesuai Desain Pop Up Riwayat Pesanan.png)."""

    def __init__(self, parent, orders: list[dict], on_open_detail, on_view_all):
        super().__init__(parent, title="Riwayat Pesanan", width=342, height=455)
        self.on_open_detail = on_open_detail
        self.on_view_all = on_view_all

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18, pady=14)

        ctk.CTkButton(
            body,
            text="✕",
            width=28,
            height=28,
            corner_radius=14,
            fg_color="transparent",
            hover_color=COLORS["primary_soft"],
            text_color=COLORS["text_dark"],
            font=get_font(14, "bold"),
            command=self.destroy,
        ).pack(anchor="e")

        img = load_asset_image("receipt_3d.png", size=(126, 84))
        if img is not None:
            ctk.CTkLabel(body, text="", image=img).pack(pady=(0, 4))

        ctk.CTkLabel(body, text="Riwayat Pesanan", font=get_font(17, "bold"), text_color=COLORS["text_dark"]).pack(
            pady=(0, 10)
        )

        recent = orders[:3]
        if not recent:
            ctk.CTkLabel(
                body,
                text="Belum ada pesanan yang dibuat.",
                font=get_font(12),
                text_color=COLORS["text_muted"],
            ).pack(pady=36)
        else:
            for order in recent:
                oid = order.get("order_id") or order.get("order_code")
                code = order.get("order_code") or oid
                status = order.get("status", "Diproses")
                is_done = status.lower() in ("selesai", "completed")
                status_lbl = "Selesai" if is_done else "Diproses"

                card = ctk.CTkFrame(body, fg_color=COLORS["bg_subtle"], corner_radius=12, cursor="hand2")
                card.pack(fill="x", pady=4)
                inn = ctk.CTkFrame(card, fg_color="transparent")
                inn.pack(fill="x", padx=10, pady=8)

                ic = ctk.CTkLabel(
                    inn, text="📄", width=34, height=34, corner_radius=8, fg_color="white", font=get_font(15)
                )
                ic.pack(side="left", padx=(0, 10))

                col = ctk.CTkFrame(inn, fg_color="transparent")
                col.pack(side="left", fill="x", expand=True)
                t_lbl = ctk.CTkLabel(col, text=code, font=get_font(12, "bold"), text_color=COLORS["text_dark"])
                t_lbl.pack(anchor="w")
                s_lbl = ctk.CTkLabel(
                    col,
                    text=f"{order.get('ordered_at', '-')}  •  {format_rupiah(order.get('total_amount', 0))}",
                    font=get_font(10),
                    text_color=COLORS["text_muted"],
                )
                s_lbl.pack(anchor="w")

                badge = ctk.CTkLabel(
                    inn,
                    text=status_lbl,
                    fg_color=COLORS["badge_done_bg"] if is_done else COLORS["success_soft"],
                    text_color=COLORS["badge_done_fg"] if is_done else COLORS["success_text"],
                    corner_radius=10,
                    font=get_font(10, "bold"),
                    padx=8,
                    pady=2,
                )
                badge.pack(side="right")

                for w in (card, inn, ic, col, t_lbl, s_lbl, badge):
                    w.bind("<Button-1>", lambda _e, o=oid: self._open_detail(o))

        ctk.CTkButton(
            body,
            text="Lihat Semua Pesanan",
            height=42,
            corner_radius=21,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=get_font(13, "bold"),
            command=self._view_all,
        ).pack(fill="x", side="bottom", pady=(10, 0))

    def _open_detail(self, order_id: str):
        self.destroy()
        if self.on_open_detail:
            self.on_open_detail(order_id)

    def _view_all(self):
        self.destroy()
        if self.on_view_all:
            self.on_view_all()

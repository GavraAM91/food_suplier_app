import customtkinter as ctk
from gui.customer.components.dialogs import CustomerDialogBase, load_asset_image
from gui.theme import COLORS, get_font
from utils.formatter import format_rupiah


class BalanceDialog(CustomerDialogBase):
    """Popup Saldo Saya (sesuai Desain Pop Up Saldo Saya.png)."""

    def __init__(self, parent, saldo: float):
        super().__init__(parent, title="Saldo Saya", width=332, height=330)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=16)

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

        img = load_asset_image("wallet_3d.png", size=(136, 92))
        if img is not None:
            ctk.CTkLabel(body, text="", image=img).pack(pady=(0, 6))

        ctk.CTkLabel(body, text="Saldo Saya", font=get_font(16, "bold"), text_color=COLORS["text_dark"]).pack()
        ctk.CTkLabel(
            body,
            text=format_rupiah(saldo),
            font=get_font(26, "bold"),
            text_color=COLORS["primary"],
        ).pack(pady=(4, 2))
        ctk.CTkLabel(body, text="Saldo tersedia", font=get_font(11), text_color=COLORS["text_muted"]).pack()

        ctk.CTkButton(
            body,
            text="Tutup",
            height=42,
            corner_radius=21,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=get_font(13, "bold"),
            command=self.destroy,
        ).pack(fill="x", side="bottom", pady=(14, 0))

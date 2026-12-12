import customtkinter as ctk
from gui.customer.components.dialogs import CustomerDialogBase
from gui.theme import COLORS, get_font


class DeleteCartItemDialog(CustomerDialogBase):
    """Popup Konfirmasi Hapus Barang (sesuai Desain Pop Up Konfirmasi Hapus Barang.png)."""

    def __init__(self, parent, heading: str, message: str, on_confirm):
        super().__init__(parent, title="Konfirmasi Hapus", width=332, height=265)
        self.on_confirm = on_confirm

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            body,
            text="🗑",
            width=52,
            height=52,
            corner_radius=26,
            fg_color=COLORS["error_soft"],
            text_color=COLORS["error"],
            font=get_font(20),
        ).pack(pady=(0, 12))

        ctk.CTkLabel(
            body,
            text=heading,
            font=get_font(16, "bold"),
            text_color=COLORS["text_dark"],
            wraplength=280,
            justify="center",
        ).pack(pady=(0, 6))

        ctk.CTkLabel(
            body,
            text=message,
            font=get_font(12),
            text_color=COLORS["text_muted"],
            wraplength=280,
            justify="center",
        ).pack(pady=(0, 16))

        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", side="bottom")
        row.grid_columnconfigure((0, 1), weight=1, uniform="dbtn")

        ctk.CTkButton(
            row,
            text="Batal",
            height=38,
            corner_radius=19,
            fg_color=COLORS["btn_outline_bg"],
            hover_color=COLORS["btn_outline_hover"],
            border_width=1,
            border_color=COLORS["card_border"],
            text_color=COLORS["text_dark"],
            font=get_font(12, "bold"),
            command=self.destroy,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(
            row,
            text="Hapus",
            height=38,
            corner_radius=19,
            fg_color=COLORS["error"],
            hover_color=COLORS["error_hover"],
            text_color="white",
            font=get_font(12, "bold"),
            command=self._confirm,
        ).grid(row=0, column=1, sticky="ew", padx=(6, 0))

    def _confirm(self):
        self.destroy()
        if self.on_confirm:
            self.on_confirm()

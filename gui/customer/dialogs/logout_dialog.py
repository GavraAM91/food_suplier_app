import customtkinter as ctk
from gui.customer.components.dialogs import CustomerDialogBase, load_asset_image
from gui.theme import COLORS, get_font


class LogoutDialog(CustomerDialogBase):
    """Popup Konfirmasi Keluar (sesuai Desain Pop Up Keluar.png)."""

    def __init__(self, parent, nama: str, email: str, on_confirm):
        super().__init__(parent, title="Keluar dari Akun", width=332, height=325)
        self.on_confirm = on_confirm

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

        img = load_asset_image("door_exit_3d.png", size=(130, 88))
        if img is not None:
            ctk.CTkLabel(body, text="", image=img).pack(pady=(0, 6))

        ctk.CTkLabel(body, text="Keluar dari Akun?", font=get_font(16, "bold"), text_color=COLORS["text_dark"]).pack(
            pady=(0, 4)
        )
        ctk.CTkLabel(
            body,
            text=f"Anda akan keluar dari akun {nama}\n({email}).",
            font=get_font(11),
            text_color=COLORS["text_muted"],
            justify="center",
        ).pack(pady=(0, 14))

        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", side="bottom")
        row.grid_columnconfigure((0, 1), weight=1, uniform="lbtn")

        ctk.CTkButton(
            row,
            text="Batal",
            height=40,
            corner_radius=20,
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
            text="Keluar",
            height=40,
            corner_radius=20,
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

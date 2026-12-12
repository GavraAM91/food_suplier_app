import customtkinter as ctk
from gui.customer.components.dialogs import CustomerDialogBase, load_asset_image
from gui.theme import COLORS, get_font


class AccountAddressDialog(CustomerDialogBase):
    """Popup Alamat Saya (sesuai Desain Pop Up Alamat Saya.png)."""

    def __init__(self, parent, address: str, on_change_address):
        super().__init__(parent, title="Alamat Saya", width=338, height=345)
        self.on_change_address = on_change_address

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

        img = load_asset_image("map_pin_3d.png", size=(136, 92))
        if img is not None:
            ctk.CTkLabel(body, text="", image=img).pack(pady=(0, 6))

        ctk.CTkLabel(body, text="Alamat Saya", font=get_font(17, "bold"), text_color=COLORS["text_dark"]).pack(
            pady=(0, 12)
        )

        box = ctk.CTkFrame(body, fg_color=COLORS["bg_subtle"], corner_radius=14)
        box.pack(fill="x", pady=(0, 14))
        inn = ctk.CTkFrame(box, fg_color="transparent")
        inn.pack(fill="x", padx=14, pady=12)
        ctk.CTkLabel(inn, text="🏠", font=get_font(18)).pack(side="left", padx=(0, 10))
        col = ctk.CTkFrame(inn, fg_color="transparent")
        col.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(col, text="Alamat Akun", font=get_font(12, "bold"), text_color=COLORS["text_dark"]).pack(anchor="w")
        ctk.CTkLabel(
            col,
            text=address or "-",
            font=get_font(11),
            text_color=COLORS["text_muted"],
            wraplength=220,
            justify="left",
        ).pack(anchor="w")

        ctk.CTkButton(
            body,
            text="Ubah Alamat",
            height=42,
            corner_radius=21,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=get_font(13, "bold"),
            command=self._edit,
        ).pack(fill="x", side="bottom")

    def _edit(self):
        self.destroy()
        if self.on_change_address:
            self.on_change_address()

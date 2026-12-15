import customtkinter as ctk
from gui.customer.components.dialogs import CustomerDialogBase, load_asset_image
from gui.theme import COLORS, get_font


class ProfileInfoDialog(CustomerDialogBase):
    """Popup Informasi Profil (sesuai Desain Pop Up Informasi Profil.png)."""

    def __init__(self, parent, profile: dict, on_edit_profile):
        super().__init__(parent, title="Informasi Profil", width=338, height=420)
        self.on_edit_profile = on_edit_profile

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

        avatar = load_asset_image("avatar_customer.png", size=(76, 76))
        if avatar is not None:
            ctk.CTkLabel(body, text="", image=avatar).pack(pady=(0, 8))

        ctk.CTkLabel(body, text="Informasi Profil", font=get_font(17, "bold"), text_color=COLORS["text_dark"]).pack()
        ctk.CTkFrame(body, height=1, fg_color=COLORS["divider"]).pack(fill="x", pady=10)

        fields = [
            ("👤", "Nama Lengkap", profile.get("nama", "-")),
            ("✉", "Email", profile.get("email", "-")),
            ("📞", "Nomor Telepon", profile.get("phone") or "-"),
        ]
        for icon, label, val in fields:
            row = ctk.CTkFrame(body, fg_color="transparent")
            row.pack(fill="x", pady=6)
            ctk.CTkLabel(
                row,
                text=icon,
                width=36,
                height=36,
                corner_radius=10,
                fg_color=COLORS["primary_soft"],
                text_color=COLORS["text_dark"],
                font=get_font(15),
            ).pack(side="left", padx=(0, 12))
            col = ctk.CTkFrame(row, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(col, text=label, font=get_font(10), text_color=COLORS["text_muted"]).pack(anchor="w")
            ctk.CTkLabel(col, text=val, font=get_font(13, "bold"), text_color=COLORS["text_dark"]).pack(anchor="w")

        ctk.CTkButton(
            body,
            text="Edit Profil",
            height=42,
            corner_radius=21,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=get_font(13, "bold"),
            command=self._edit,
        ).pack(fill="x", side="bottom", pady=(12, 0))

    def _edit(self):
        self.destroy()
        if self.on_edit_profile:
            self.on_edit_profile()

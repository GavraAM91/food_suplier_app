import customtkinter as ctk
from gui.customer.components.dialogs import CustomerDialogBase
from gui.theme import COLORS, get_font


class EditProfileDialog(CustomerDialogBase):
    """Form Edit Profil (Nama Lengkap, Email, Nomor Telepon — tanpa Ubah Password)."""

    def __init__(self, parent, profile: dict, on_submit):
        super().__init__(parent, title="Edit Profil", width=342, height=375)
        self.on_submit = on_submit
        self._saving = False

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=18)

        ctk.CTkLabel(body, text="Edit Profil", font=get_font(17, "bold"), text_color=COLORS["text_dark"]).pack(
            anchor="w", pady=(0, 12)
        )

        ctk.CTkLabel(body, text="Nama Lengkap", font=get_font(11, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w")
        self.entry_nama = ctk.CTkEntry(body, height=38, corner_radius=12, font=get_font(12))
        self.entry_nama.insert(0, profile.get("nama", ""))
        self.entry_nama.pack(fill="x", pady=(3, 10))

        ctk.CTkLabel(body, text="Email", font=get_font(11, "bold"), text_color=COLORS["text_muted"]).pack(anchor="w")
        self.entry_email = ctk.CTkEntry(body, height=38, corner_radius=12, font=get_font(12))
        self.entry_email.insert(0, profile.get("email", ""))
        self.entry_email.pack(fill="x", pady=(3, 10))

        ctk.CTkLabel(body, text="Nomor Telepon", font=get_font(11, "bold"), text_color=COLORS["text_muted"]).pack(
            anchor="w"
        )
        self.entry_phone = ctk.CTkEntry(body, height=38, corner_radius=12, font=get_font(12))
        self.entry_phone.insert(0, profile.get("phone", ""))
        self.entry_phone.pack(fill="x", pady=(3, 16))

        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", side="bottom")
        row.grid_columnconfigure((0, 1), weight=1, uniform="epbtn")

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

        self.btn_save = ctk.CTkButton(
            row,
            text="Simpan",
            height=40,
            corner_radius=20,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=get_font(12, "bold"),
            command=self._save,
        )
        self.btn_save.grid(row=0, column=1, sticky="ew", padx=(6, 0))

    def _save(self):
        if self._saving:
            return
        self._saving = True
        self.btn_save.configure(state="disabled", text="Menyimpan...")
        ok = self.on_submit(
            {
                "nama": self.entry_nama.get().strip(),
                "email": self.entry_email.get().strip(),
                "phone": self.entry_phone.get().strip(),
            }
        )
        if ok:
            self.destroy()
        else:
            self._saving = False
            self.btn_save.configure(state="normal", text="Simpan")


class EditAccountAddressDialog(CustomerDialogBase):
    """Form Ubah Alamat Akun Customer (tidak mengubah alamat pada order lama)."""

    def __init__(self, parent, current_address: str, on_submit):
        super().__init__(parent, title="Ubah Alamat Akun", width=342, height=265)
        self.on_submit = on_submit
        self._saving = False

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=18)

        ctk.CTkLabel(body, text="Ubah Alamat Akun", font=get_font(16, "bold"), text_color=COLORS["text_dark"]).pack(
            anchor="w", pady=(0, 8)
        )

        self.txt_addr = ctk.CTkTextbox(
            body, height=96, corner_radius=12, border_width=1, border_color=COLORS["card_border"], font=get_font(12)
        )
        self.txt_addr.insert("1.0", current_address or "")
        self.txt_addr.pack(fill="x", pady=(0, 14))

        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", side="bottom")
        row.grid_columnconfigure((0, 1), weight=1, uniform="eabtn")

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

        self.btn_save = ctk.CTkButton(
            row,
            text="Simpan Alamat",
            height=40,
            corner_radius=20,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=get_font(12, "bold"),
            command=self._save,
        )
        self.btn_save.grid(row=0, column=1, sticky="ew", padx=(6, 0))

    def _save(self):
        if self._saving:
            return
        self._saving = True
        self.btn_save.configure(state="disabled", text="Menyimpan...")
        ok = self.on_submit({"address": self.txt_addr.get("1.0", "end").strip()})
        if ok:
            self.destroy()
        else:
            self._saving = False
            self.btn_save.configure(state="normal", text="Simpan Alamat")

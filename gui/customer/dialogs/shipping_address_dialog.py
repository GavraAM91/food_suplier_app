import customtkinter as ctk
from gui.customer.components.dialogs import CustomerDialogBase
from gui.theme import COLORS, get_font


class ShippingAddressDialog(CustomerDialogBase):
    """Dialog Ubah Alamat Pengiriman khusus untuk order saat ini (tidak mengubah alamat akun)."""

    def __init__(self, parent, account_address: str, current_shipping_address: str, on_save):
        super().__init__(parent, title="Ubah Alamat Pengiriman", width=348, height=345)
        self.account_address = account_address
        self.on_save = on_save
        is_account = (current_shipping_address or "").strip() == (account_address or "").strip()
        self.mode_var = ctk.StringVar(value="akun" if is_account else "lain")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18, pady=16)

        ctk.CTkLabel(
            body,
            text="Ubah Alamat Pengiriman",
            font=get_font(16, "bold"),
            text_color=COLORS["text_dark"],
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkLabel(
            body,
            text="Hanya berlaku untuk pesanan ini (alamat akun tidak berubah).",
            font=get_font(10),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(0, 10))

        # Option 1: Alamat Akun
        self.card_akun = ctk.CTkFrame(
            body,
            fg_color=COLORS["primary_soft"] if is_account else COLORS["card_bg"],
            border_width=1.5 if is_account else 1,
            border_color=COLORS["primary"] if is_account else COLORS["card_border"],
            corner_radius=12,
        )
        self.card_akun.pack(fill="x", pady=(0, 8))
        inn = ctk.CTkFrame(self.card_akun, fg_color="transparent")
        inn.pack(fill="x", padx=12, pady=10)

        tcol = ctk.CTkFrame(inn, fg_color="transparent")
        tcol.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(tcol, text="Alamat Utama Akun", font=get_font(12, "bold"), text_color=COLORS["text_dark"]).pack(
            anchor="w"
        )
        ctk.CTkLabel(
            tcol,
            text=account_address or "-",
            font=get_font(11),
            text_color=COLORS["text_muted"],
            wraplength=240,
            justify="left",
        ).pack(anchor="w")
        ctk.CTkRadioButton(
            inn,
            text="",
            width=20,
            variable=self.mode_var,
            value="akun",
            fg_color=COLORS["primary"],
            command=self._select_akun,
        ).pack(side="right")

        # Option 2: Alamat Tujuan Lain
        ctk.CTkRadioButton(
            body,
            text="Gunakan alamat tujuan lain untuk pesanan ini",
            variable=self.mode_var,
            value="lain",
            fg_color=COLORS["primary"],
            font=get_font(11, "bold"),
            text_color=COLORS["text_dark"],
            command=self._select_lain,
        ).pack(anchor="w", pady=(4, 6))

        self.entry_addr = ctk.CTkTextbox(
            body,
            height=74,
            corner_radius=12,
            border_width=1,
            border_color=COLORS["card_border"],
            fg_color=COLORS["bg_subtle"],
            font=get_font(11),
        )
        self.entry_addr.insert("1.0", current_shipping_address or account_address or "")
        self.entry_addr.pack(fill="x", pady=(0, 12))

        ctk.CTkButton(
            body,
            text="Simpan Alamat",
            height=40,
            corner_radius=20,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=get_font(13, "bold"),
            command=self._save,
        ).pack(fill="x", side="bottom")

    def _select_akun(self):
        self.card_akun.configure(fg_color=COLORS["primary_soft"], border_width=1.5, border_color=COLORS["primary"])
        self.entry_addr.delete("1.0", "end")
        self.entry_addr.insert("1.0", self.account_address or "")

    def _select_lain(self):
        self.card_akun.configure(fg_color=COLORS["card_bg"], border_width=1, border_color=COLORS["card_border"])
        self.entry_addr.focus_set()

    def _save(self):
        if self.mode_var.get() == "akun":
            chosen = self.account_address
        else:
            chosen = self.entry_addr.get("1.0", "end").strip()
        if len((chosen or "").strip()) < 5:
            return
        self.destroy()
        if self.on_save:
            self.on_save(chosen.strip())

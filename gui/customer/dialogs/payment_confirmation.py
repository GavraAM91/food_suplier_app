import customtkinter as ctk
from gui.customer.components.dialogs import CustomerDialogBase
from gui.theme import COLORS, get_font
from utils.formatter import format_rupiah


class PaymentConfirmationDialog(CustomerDialogBase):
    """Popup Konfirmasi Pembayaran (sesuai Desain Pop Up Checkout / Checkout (2).png)."""

    def __init__(self, parent, total_tagihan: float, saldo_tersedia: float, on_pay):
        super().__init__(parent, title="Konfirmasi Pembayaran", width=332, height=275)
        self.on_pay = on_pay
        self._submitting = False
        sisa = saldo_tersedia - total_tagihan

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            body,
            text="Konfirmasi Pembayaran",
            font=get_font(16, "bold"),
            text_color=COLORS["text_dark"],
        ).pack(pady=(0, 10))

        ctk.CTkFrame(body, height=1, fg_color=COLORS["divider"]).pack(fill="x", pady=(0, 10))

        for label, val, col in [
            ("Metode", "Saldo Customer", COLORS["text_dark"]),
            ("Total Tagihan", format_rupiah(total_tagihan), COLORS["primary"]),
            ("Sisa Saldo", format_rupiah(sisa), COLORS["success"] if sisa >= 0 else COLORS["error"]),
        ]:
            r = ctk.CTkFrame(body, fg_color="transparent")
            r.pack(fill="x", pady=5)
            ctk.CTkLabel(r, text=label, font=get_font(12), text_color=COLORS["text_muted"]).pack(side="left")
            ctk.CTkLabel(r, text=val, font=get_font(13, "bold"), text_color=col).pack(side="right")

        btn_row = ctk.CTkFrame(body, fg_color="transparent")
        btn_row.pack(fill="x", side="bottom", pady=(12, 0))
        btn_row.grid_columnconfigure((0, 1), weight=1, uniform="paybtn")

        ctk.CTkButton(
            btn_row,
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

        self.btn_pay = ctk.CTkButton(
            btn_row,
            text="Bayar Sekarang",
            height=40,
            corner_radius=20,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            text_color="white",
            font=get_font(12, "bold"),
            command=self._handle_pay,
        )
        self.btn_pay.grid(row=0, column=1, sticky="ew", padx=(6, 0))

    def _handle_pay(self):
        if self._submitting:
            return
        self._submitting = True
        self.btn_pay.configure(state="disabled", text="Memproses...")
        self.destroy()
        if self.on_pay:
            self.on_pay()

import uuid
import customtkinter as ctk
from gui.customer.components.dialogs import MobileHeaderBar
from gui.customer.dialogs.payment_confirmation import PaymentConfirmationDialog
from gui.customer.dialogs.shipping_address_dialog import ShippingAddressDialog
from gui.theme import COLORS, get_font, get_initial_colors
from utils.formatter import format_rupiah


class CheckoutPage(ctk.CTkFrame):
    """Halaman Konfirmasi Pesanan / Checkout (Desain Checkout.png, Checkout (2).png)."""

    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell = shell
        self._checkout_in_flight = False
        self._current_idempotency_key: str | None = None

        self.top_wrap = ctk.CTkFrame(self, fg_color="transparent")
        self.top_wrap.pack(fill="x", padx=10, pady=(4, 0))
        MobileHeaderBar(self.top_wrap, title="Konfirmasi Pesanan", on_back=self.shell.navigation.go_back).pack(fill="x")

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=10)

        self.footer = ctk.CTkFrame(self, fg_color=COLORS["bg_main"])
        self.footer.pack(fill="x", side="bottom", padx=14, pady=(6, 14))

    def refresh(self, **_kwargs):
        self._checkout_in_flight = False

        if self._current_idempotency_key is None:
            self._current_idempotency_key = uuid.uuid4().hex

        for w in self.scroll.winfo_children():
            w.destroy()
        for w in self.footer.winfo_children():
            w.destroy()

        items = self.shell.state.get_cart_list()
        if not items:
            ctk.CTkLabel(
                self.scroll, text="Keranjang masih kosong.", font=get_font(14, "bold"), text_color=COLORS["text_dark"]
            ).pack(pady=40)
            ctk.CTkButton(
                self.scroll,
                text="Kembali ke Beranda",
                height=40,
                corner_radius=20,
                fg_color=COLORS["primary"],
                font=get_font(13, "bold"),
                command=lambda: self.shell.navigation.navigate("catalog"),
            ).pack()
            return

        # Alamat Pengiriman Card (snapshot terpisah dari alamat akun)
        shipping_addr = self.shell.state.get_effective_shipping_address() or "Alamat belum diatur"
        addr_card = ctk.CTkFrame(
            self.scroll,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=16,
        )
        addr_card.pack(fill="x", padx=4, pady=(4, 12))
        a_inn = ctk.CTkFrame(addr_card, fg_color="transparent")
        a_inn.pack(fill="x", padx=12, pady=12)

        ctk.CTkLabel(
            a_inn, text="📍", width=34, height=34, corner_radius=17, fg_color=COLORS["primary_soft"], font=get_font(15)
        ).pack(side="left", padx=(0, 10))
        a_col = ctk.CTkFrame(a_inn, fg_color="transparent")
        a_col.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(a_col, text="Alamat Pengiriman", font=get_font(12, "bold"), text_color=COLORS["text_dark"]).pack(
            anchor="w"
        )
        ctk.CTkLabel(
            a_col, text=shipping_addr, font=get_font(11), text_color=COLORS["text_muted"], wraplength=200, justify="left"
        ).pack(anchor="w")
        ctk.CTkButton(
            a_inn,
            text="Ubah",
            width=48,
            height=28,
            corner_radius=14,
            fg_color="transparent",
            hover_color=COLORS["primary_soft"],
            text_color=COLORS["primary"],
            font=get_font(11, "bold"),
            command=self._open_shipping_dialog,
        ).pack(side="right")

        # Ringkasan Pesanan
        ctk.CTkLabel(
            self.scroll, text="Ringkasan Pesanan", font=get_font(14, "bold"), text_color=COLORS["text_dark"], anchor="w"
        ).pack(fill="x", padx=6, pady=(0, 8))

        for entry in items:
            p = entry["product"]
            nama = p.get("nama", "Produk")
            unit = p.get("unit") or "pcs"
            harga = float(p.get("harga", 0) or 0)
            qty = entry["jumlah"]
            sub = entry["subtotal"]
            bg_ini, fg_ini = get_initial_colors(nama)

            row = ctk.CTkFrame(self.scroll, fg_color="transparent")
            row.pack(fill="x", padx=6, pady=6)
            ctk.CTkLabel(
                row,
                text=nama[:1].upper() or "P",
                width=42,
                height=42,
                corner_radius=10,
                fg_color=bg_ini,
                text_color=fg_ini,
                font=get_font(16, "bold"),
            ).pack(side="left", padx=(0, 10))

            col = ctk.CTkFrame(row, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(col, text=f"{nama} {unit}", font=get_font(12, "bold"), text_color=COLORS["text_dark"]).pack(
                anchor="w"
            )
            ctk.CTkLabel(
                col, text=f"{qty} x {format_rupiah(harga)}", font=get_font(11), text_color=COLORS["text_muted"]
            ).pack(anchor="w")
            ctk.CTkLabel(row, text=format_rupiah(sub), font=get_font(12, "bold"), text_color=COLORS["text_dark"]).pack(
                side="right"
            )

        ctk.CTkFrame(self.scroll, height=1, fg_color=COLORS["divider"]).pack(fill="x", padx=6, pady=12)

        # Metode Pembayaran
        ctk.CTkLabel(
            self.scroll, text="Metode Pembayaran", font=get_font(14, "bold"), text_color=COLORS["text_dark"], anchor="w"
        ).pack(fill="x", padx=6, pady=(0, 8))

        saldo = float(self.shell.state.profile.get("saldo", 0) or 0)
        pay_card = ctk.CTkFrame(
            self.scroll,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=16,
        )
        pay_card.pack(fill="x", padx=4, pady=(0, 12))
        pi = ctk.CTkFrame(pay_card, fg_color="transparent")
        pi.pack(fill="x", padx=12, pady=12)

        ctk.CTkLabel(
            pi, text="👛", width=36, height=36, corner_radius=10, fg_color=COLORS["primary_soft"], font=get_font(16)
        ).pack(side="left", padx=(0, 10))
        pt = ctk.CTkFrame(pi, fg_color="transparent")
        pt.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(pt, text="Saldo Customer", font=get_font(13, "bold"), text_color=COLORS["text_dark"]).pack(anchor="w")
        ctk.CTkLabel(
            pt, text=f"Saldo Tersedia: {format_rupiah(saldo)}", font=get_font(11), text_color=COLORS["text_muted"]
        ).pack(anchor="w")
        ctk.CTkLabel(
            pi, text="✓", width=24, height=24, corner_radius=12, fg_color=COLORS["primary"], text_color="white", font=get_font(11, "bold")
        ).pack(side="right")

        # Footer Total & Buat Pesanan
        total = self.shell.state.get_cart_subtotal()
        ctk.CTkFrame(self.footer, height=1, fg_color=COLORS["divider"]).pack(fill="x", pady=(0, 10))
        trow = ctk.CTkFrame(self.footer, fg_color="transparent")
        trow.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(trow, text="Total Pembayaran", font=get_font(14, "bold"), text_color=COLORS["text_dark"]).pack(
            side="left"
        )
        ctk.CTkLabel(trow, text=format_rupiah(total), font=get_font(17, "bold"), text_color=COLORS["text_dark"]).pack(
            side="right"
        )

        self.btn_order = ctk.CTkButton(
            self.footer,
            text="Buat Pesanan",
            height=46,
            corner_radius=23,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=get_font(14, "bold"),
            command=self._open_payment_confirmation,
        )
        self.btn_order.pack(fill="x")

    def _open_shipping_dialog(self):
        account_addr = self.shell.state.profile.get("address", "")
        current_addr = self.shell.state.get_effective_shipping_address()

        def on_save(new_addr: str):
            self.shell.state.order_shipping_address = new_addr
            self.shell.show_toast("Alamat pengiriman untuk pesanan ini diperbarui.", kind="info")
            self.refresh()

        ShippingAddressDialog(
            self.shell,
            account_address=account_addr,
            current_shipping_address=current_addr,
            on_save=on_save,
        )

    def _open_payment_confirmation(self):
        total = self.shell.state.get_cart_subtotal()
        saldo = float(self.shell.state.profile.get("saldo", 0) or 0)
        PaymentConfirmationDialog(
            self.shell,
            total_tagihan=total,
            saldo_tersedia=saldo,
            on_pay=self._submit_checkout,
        )

    def _submit_checkout(self):
        if self._checkout_in_flight:
            return
        self._checkout_in_flight = True
        self.btn_order.configure(state="disabled", text="Memproses Pesanan...")
        self.update_idletasks()

        payload = {
            "shipping_address": self.shell.state.get_effective_shipping_address(),
            "items": [
                {"kode": e["kode"], "jumlah": e["jumlah"]}
                for e in self.shell.state.get_cart_list()
            ],
            "idempotency_key": self._current_idempotency_key,
        }
        res = self.shell.bridge.checkout(payload)
        self._checkout_in_flight = False

        if res["ok"] and res["data"]:
            self.shell.state.last_checkout_result = res["data"]
            self.shell.state.clear_cart()
            self.shell.state.order_shipping_address = ""

            # Reset kunci hanya setelah transaksi berhasil.
            self._current_idempotency_key = None

            self.shell.load_profile()
            self.shell.show_toast("Pesanan berhasil dibuat!", kind="success")
            self.shell.navigation.navigate("purchase_result", order=res["data"])
        else:
            self.btn_order.configure(state="normal", text="Buat Pesanan")
            self.shell.show_toast(res.get("message", "Checkout gagal."), kind="error")

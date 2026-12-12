import customtkinter as ctk
from gui.customer.components.dialogs import load_asset_image
from gui.customer.dialogs.account_address_dialog import AccountAddressDialog
from gui.customer.dialogs.balance_dialog import BalanceDialog
from gui.customer.dialogs.edit_profile_dialog import EditAccountAddressDialog, EditProfileDialog
from gui.customer.dialogs.logout_dialog import LogoutDialog
from gui.customer.dialogs.order_summary_dialog import OrderSummaryDialog
from gui.customer.dialogs.profile_info_dialog import ProfileInfoDialog
from gui.theme import COLORS, get_font
from utils.formatter import format_rupiah


class ProfilePage(ctk.CTkFrame):
    """Halaman Profil Customer (sesuai Desain Profil Customer.png & 5 Popup Profil)."""

    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell = shell

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=12, pady=(8, 0))

    def refresh(self, **_kwargs):
        self.shell.load_profile()
        for w in self.scroll.winfo_children():
            w.destroy()

        profile = self.shell.state.profile or {}

        ctk.CTkLabel(
            self.scroll, text="Profil", font=get_font(18, "bold"), text_color=COLORS["text_dark"], anchor="w"
        ).pack(fill="x", padx=4, pady=(2, 10))

        # 1. Identity Card -> opens Informasi Profil popup
        id_card = ctk.CTkFrame(
            self.scroll,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=16,
            cursor="hand2",
        )
        id_card.pack(fill="x", padx=4, pady=(0, 12))
        id_inn = ctk.CTkFrame(id_card, fg_color="transparent")
        id_inn.pack(fill="x", padx=14, pady=12)

        avatar = load_asset_image("avatar_customer.png", size=(56, 56))
        av_lbl = ctk.CTkLabel(id_inn, text="" if avatar else "👤", image=avatar)
        av_lbl.pack(side="left", padx=(0, 12))

        id_col = ctk.CTkFrame(id_inn, fg_color="transparent")
        id_col.pack(side="left", fill="x", expand=True)
        nm_lbl = ctk.CTkLabel(
            id_col, text=profile.get("nama", "Customer"), font=get_font(15, "bold"), text_color=COLORS["text_dark"]
        )
        nm_lbl.pack(anchor="w")
        em_lbl = ctk.CTkLabel(
            id_col, text=profile.get("email", "-"), font=get_font(11), text_color=COLORS["text_muted"]
        )
        em_lbl.pack(anchor="w")
        role_lbl = ctk.CTkLabel(
            id_col,
            text=profile.get("role", "Customer"),
            fg_color=COLORS["primary_soft"],
            text_color=COLORS["primary"],
            corner_radius=8,
            font=get_font(9, "bold"),
            padx=10,
            pady=1,
        )
        role_lbl.pack(anchor="w", pady=(4, 0))

        chev_id = ctk.CTkLabel(id_inn, text="›", font=get_font(18, "bold"), text_color=COLORS["text_muted"])
        chev_id.pack(side="right")

        for w in (id_card, id_inn, av_lbl, id_col, nm_lbl, em_lbl, role_lbl, chev_id):
            w.bind("<Button-1>", lambda _e: self._open_profile_info())

        # 2. Blue Saldo Saya Card -> opens Saldo Saya popup
        saldo_card = ctk.CTkFrame(self.scroll, fg_color=COLORS["primary"], corner_radius=16, cursor="hand2")
        saldo_card.pack(fill="x", padx=4, pady=(0, 14))
        s_inn = ctk.CTkFrame(saldo_card, fg_color="transparent")
        s_inn.pack(fill="x", padx=14, pady=14)

        w_ic = ctk.CTkLabel(
            s_inn, text="👛", width=40, height=40, corner_radius=12, fg_color="white", font=get_font(18)
        )
        w_ic.pack(side="left", padx=(0, 12))
        s_col = ctk.CTkFrame(s_inn, fg_color="transparent")
        s_col.pack(side="left", fill="x", expand=True)
        sl_1 = ctk.CTkLabel(s_col, text="Saldo Saya", font=get_font(11), text_color="#DBEAFE")
        sl_1.pack(anchor="w")
        sl_2 = ctk.CTkLabel(
            s_col, text=format_rupiah(profile.get("saldo", 0)), font=get_font(19, "bold"), text_color="white"
        )
        sl_2.pack(anchor="w")
        s_chev = ctk.CTkLabel(s_inn, text="›", font=get_font(18, "bold"), text_color="white")
        s_chev.pack(side="right")

        for w in (saldo_card, s_inn, w_ic, s_col, sl_1, sl_2, s_chev):
            w.bind("<Button-1>", lambda _e: self._open_balance_dialog())

        # 3. Akun Saya Section
        ctk.CTkLabel(
            self.scroll, text="Akun Saya", font=get_font(13, "bold"), text_color=COLORS["text_dark"], anchor="w"
        ).pack(fill="x", padx=4, pady=(0, 6))

        akun_card = ctk.CTkFrame(
            self.scroll,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=16,
        )
        akun_card.pack(fill="x", padx=4, pady=(0, 12))

        self._add_menu_row(
            akun_card,
            icon="👤",
            title="Informasi Profil",
            subtitle="Nama, email, nomor telepon",
            on_click=self._open_profile_info,
        )
        ctk.CTkFrame(akun_card, height=1, fg_color=COLORS["divider"]).pack(fill="x", padx=12)
        self._add_menu_row(
            akun_card,
            icon="📍",
            title="Alamat Saya",
            subtitle="Alamat pengiriman akun Customer",
            on_click=self._open_account_address,
        )

        # 4. Aktivitas Section
        ctk.CTkLabel(
            self.scroll, text="Aktivitas", font=get_font(13, "bold"), text_color=COLORS["text_dark"], anchor="w"
        ).pack(fill="x", padx=4, pady=(0, 6))

        akt_card = ctk.CTkFrame(
            self.scroll,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=16,
        )
        akt_card.pack(fill="x", padx=4, pady=(0, 12))
        self._add_menu_row(
            akt_card,
            icon="📄",
            title="Riwayat Pesanan",
            subtitle="Lihat pesanan yang pernah dibuat",
            on_click=self._open_order_summary,
        )

        # 5. Keluar Card
        out_card = ctk.CTkFrame(
            self.scroll,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=16,
            cursor="hand2",
        )
        out_card.pack(fill="x", padx=4, pady=(0, 12))
        out_inn = ctk.CTkFrame(out_card, fg_color="transparent")
        out_inn.pack(fill="x", padx=12, pady=12)
        o_ic = ctk.CTkLabel(
            out_inn,
            text="↪",
            width=36,
            height=36,
            corner_radius=10,
            fg_color=COLORS["error_soft"],
            text_color=COLORS["error"],
            font=get_font(15, "bold"),
        )
        o_ic.pack(side="left", padx=(0, 12))
        o_lbl = ctk.CTkLabel(out_inn, text="Keluar", font=get_font(13, "bold"), text_color=COLORS["error"])
        o_lbl.pack(side="left")
        o_ch = ctk.CTkLabel(out_inn, text="›", font=get_font(16, "bold"), text_color=COLORS["text_muted"])
        o_ch.pack(side="right")

        for w in (out_card, out_inn, o_ic, o_lbl, o_ch):
            w.bind("<Button-1>", lambda _e: self._open_logout())

    def _add_menu_row(self, parent, icon: str, title: str, subtitle: str, on_click):
        row = ctk.CTkFrame(parent, fg_color="transparent", cursor="hand2")
        row.pack(fill="x", padx=12, pady=11)
        ic = ctk.CTkLabel(
            row, text=icon, width=36, height=36, corner_radius=10, fg_color=COLORS["primary_soft"], font=get_font(15)
        )
        ic.pack(side="left", padx=(0, 12))
        col = ctk.CTkFrame(row, fg_color="transparent")
        col.pack(side="left", fill="x", expand=True)
        t_lbl = ctk.CTkLabel(col, text=title, font=get_font(13, "bold"), text_color=COLORS["text_dark"])
        t_lbl.pack(anchor="w")
        s_lbl = ctk.CTkLabel(col, text=subtitle, font=get_font(10), text_color=COLORS["text_muted"])
        s_lbl.pack(anchor="w")
        ch = ctk.CTkLabel(row, text="›", font=get_font(16, "bold"), text_color=COLORS["text_muted"])
        ch.pack(side="right")

        for w in (row, ic, col, t_lbl, s_lbl, ch):
            w.bind("<Button-1>", lambda _e: on_click())

    def _open_balance_dialog(self):
        self.shell.load_profile()
        saldo = float(self.shell.state.profile.get("saldo", 0) or 0)
        BalanceDialog(self.shell, saldo=saldo)

    def _open_profile_info(self):
        self.shell.load_profile()
        ProfileInfoDialog(
            self.shell,
            profile=self.shell.state.profile,
            on_edit_profile=self._open_edit_profile,
        )

    def _open_edit_profile(self):
        def submit(payload: dict) -> bool:
            res = self.shell.bridge.update_customer_profile(payload)
            if res["ok"]:
                if res.get("data"):
                    self.shell.state.profile = res["data"]
                self.shell.show_toast("Profil berhasil diperbarui!", kind="success")
                self.refresh()
                return True
            self.shell.show_toast(res.get("message", "Gagal memperbarui profil."), kind="error")
            return False

        EditProfileDialog(self.shell, profile=self.shell.state.profile, on_submit=submit)

    def _open_account_address(self):
        self.shell.load_profile()
        AccountAddressDialog(
            self.shell,
            address=self.shell.state.profile.get("address", ""),
            on_change_address=self._open_edit_account_address,
        )

    def _open_edit_account_address(self):
        def submit(payload: dict) -> bool:
            res = self.shell.bridge.update_customer_address(payload)
            if res["ok"]:
                self.shell.show_toast("Alamat akun berhasil diperbarui!", kind="success")
                self.refresh()
                return True
            self.shell.show_toast(res.get("message", "Gagal memperbarui alamat."), kind="error")
            return False

        EditAccountAddressDialog(
            self.shell,
            current_address=self.shell.state.profile.get("address", ""),
            on_submit=submit,
        )

    def _open_order_summary(self):
        res = self.shell.bridge.get_customer_orders()
        orders = res["data"] if res["ok"] else []
        OrderSummaryDialog(
            self.shell,
            orders=orders,
            on_open_detail=lambda oid: self.shell.navigation.navigate("order_detail", order_id=oid),
            on_view_all=lambda: self.shell.navigation.navigate("order_history"),
        )

    def _open_logout(self):
        prof = self.shell.state.profile
        LogoutDialog(
            self.shell,
            nama=prof.get("nama", "Customer"),
            email=prof.get("email", "-"),
            on_confirm=self.shell.handle_logout,
        )

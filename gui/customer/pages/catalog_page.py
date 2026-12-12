import customtkinter as ctk
from gui.customer.components.dialogs import load_asset_image
from gui.customer.components.product_card import ProductCard
from gui.theme import COLORS, get_font


class CatalogPage(ctk.CTkFrame):
    """Halaman Beranda / Katalog Customer (sesuai Desain Beranda _ Katalog.png)."""

    def __init__(self, parent, shell):
        super().__init__(parent, fg_color="transparent")
        self.shell = shell
        self._show_all = False

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=10, pady=(4, 0))

        self._build_greeting()
        self._build_search_bar()
        self._build_banner()
        self._build_section_header()

        self.list_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.list_frame.pack(fill="x", pady=(0, 12))

    def _build_greeting(self):
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", padx=4, pady=(6, 10))

        avatar = load_asset_image("avatar_customer.png", size=(42, 42))
        self.lbl_avatar = ctk.CTkLabel(row, text="" if avatar else "👤", image=avatar)
        self.lbl_avatar.pack(side="left")

        tcol = ctk.CTkFrame(row, fg_color="transparent")
        tcol.pack(side="left", padx=(10, 0))

        self.lbl_hello = ctk.CTkLabel(
            tcol, text="Halo, Customer!", font=get_font(15, "bold"), text_color=COLORS["text_dark"]
        )
        self.lbl_hello.pack(anchor="w")
        ctk.CTkLabel(tcol, text="Selamat berbelanja", font=get_font(11), text_color=COLORS["text_muted"]).pack(
            anchor="w"
        )

    def _build_search_bar(self):
        box = ctk.CTkFrame(
            self.scroll,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=20,
            height=40,
        )
        box.pack(fill="x", padx=4, pady=(0, 12))
        box.pack_propagate(False)

        ctk.CTkLabel(box, text="🔍", font=get_font(13), text_color=COLORS["text_muted"]).pack(side="left", padx=(14, 6))
        self.entry_search = ctk.CTkEntry(
            box,
            placeholder_text="Cari bahan makanan...",
            border_width=0,
            fg_color="transparent",
            text_color=COLORS["text_dark"],
            font=get_font(12),
        )
        self.entry_search.pack(side="left", fill="both", expand=True)
        self.entry_search.bind("<KeyRelease>", lambda _e: self._render_products())
        self.entry_search.bind("<Return>", lambda _e: self._render_products())

        ctk.CTkButton(
            box,
            text="✕",
            width=26,
            height=26,
            corner_radius=13,
            fg_color="transparent",
            hover_color="#E2E8F0",
            text_color=COLORS["text_muted"],
            font=get_font(11, "bold"),
            command=self._clear_search,
        ).pack(side="right", padx=6)

    def _build_banner(self):
        banner = ctk.CTkFrame(self.scroll, fg_color=COLORS["primary"], corner_radius=18, height=136)
        banner.pack(fill="x", padx=4, pady=(0, 14))
        banner.pack_propagate(False)

        inner = ctk.CTkFrame(banner, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=14, pady=12)

        left = ctk.CTkFrame(inner, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(
            left,
            text="Belanja kebutuhan\ndapur lebih mudah",
            font=get_font(15, "bold"),
            text_color="white",
            justify="left",
            anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            left, text="dengan harga terbaik!", font=get_font(11), text_color="#DBEAFE", anchor="w"
        ).pack(anchor="w", pady=(2, 10))
        ctk.CTkButton(
            left,
            text="Belanja Sekarang  ›",
            height=30,
            width=136,
            corner_radius=15,
            fg_color="white",
            hover_color="#EBF2FE",
            text_color=COLORS["primary"],
            font=get_font(11, "bold"),
            command=self._show_all_products,
        ).pack(anchor="w")

        basket = load_asset_image("banner_basket.png", size=(116, 82))
        if basket is not None:
            ctk.CTkLabel(inner, text="", image=basket).pack(side="right", padx=(4, 0))

    def _build_section_header(self):
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", padx=4, pady=(0, 8))
        ctk.CTkLabel(
            row, text="Daftar Produk", font=get_font(15, "bold"), text_color=COLORS["text_dark"]
        ).pack(side="left")
        self.btn_toggle_all = ctk.CTkButton(
            row,
            text="Lihat Semua  ›",
            fg_color="transparent",
            hover_color=COLORS["primary_soft"],
            text_color=COLORS["primary"],
            font=get_font(11, "bold"),
            width=92,
            height=26,
            command=self._show_all_products,
        )
        self.btn_toggle_all.pack(side="right")

    def _clear_search(self):
        self.entry_search.delete(0, "end")
        self._render_products()

    def _show_all_products(self):
        self._show_all = True
        self.entry_search.delete(0, "end")
        self.btn_toggle_all.configure(text="Muat Ulang  ↻", command=self.refresh)
        self._render_products()

    def refresh(self, **_kwargs):
        # Refresh greeting name from state/bridge
        if not self.shell.state.profile:
            self.shell.load_profile()
        nama = (self.shell.state.profile.get("nama") or "Customer").split()[0]
        self.lbl_hello.configure(text=f"Halo, {nama}!")

        for w in self.list_frame.winfo_children():
            w.destroy()
        ctk.CTkLabel(
            self.list_frame, text="Memuat daftar produk...", font=get_font(12), text_color=COLORS["text_muted"]
        ).pack(pady=24)
        self.update_idletasks()

        res = self.shell.bridge.get_products()
        if not res["ok"]:
            for w in self.list_frame.winfo_children():
                w.destroy()
            ctk.CTkLabel(
                self.list_frame,
                text=res.get("message", "Gagal memuat katalog."),
                font=get_font(12),
                text_color=COLORS["error"],
                wraplength=300,
            ).pack(pady=(24, 10))
            ctk.CTkButton(
                self.list_frame,
                text="Coba Lagi",
                height=34,
                corner_radius=17,
                fg_color=COLORS["primary"],
                font=get_font(12, "bold"),
                command=self.refresh,
            ).pack()
            return

        self.shell.state.products = res["data"]
        self._render_products()

    def _render_products(self):
        for w in self.list_frame.winfo_children():
            w.destroy()

        q = self.entry_search.get().strip().lower()
        items = self.shell.state.products
        if q:
            items = [p for p in items if q in p.get("nama", "").lower() or q in p.get("kode", "").lower()]
        elif not self._show_all:
            items = items[:5]

        if not items:
            ctk.CTkLabel(
                self.list_frame,
                text="Produk tidak ditemukan." if q else "Belum ada produk tersedia.",
                font=get_font(12),
                text_color=COLORS["text_muted"],
            ).pack(pady=28)
            return

        for p in items:
            card = ProductCard(self.list_frame, product=p, on_select=self._open_detail)
            card.pack(fill="x", padx=4, pady=4)

    def _open_detail(self, product: dict):
        self.shell.state.selected_product_code = product.get("kode")
        self.shell.navigation.navigate("product_detail", kode=product.get("kode"))

import datetime
import tkinter.messagebox as messagebox
import customtkinter as ctk

# ==============================================================================
# KONFIGURASI TEMA & PALET WARNA (SESUAI LAMPIRAN 1)
# ==============================================================================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

COLORS = {
    "bg_main": "#EEF3F9",
    "sidebar_bg": "#15305B",
    "sidebar_hover": "#1E427A",
    "sidebar_active": "#3B82F6",
    "card_bg": "#FFFFFF",
    "card_border": "#DCE4EE",
    "header_navy": "#15305B",
    "banner_bg": "#CFE2FC",
    "text_dark": "#0F294A",
    "text_muted": "#64748B",
    "kpi_blue": "#3886EE",
    "kpi_green": "#55BD84",
    "kpi_orange": "#F8B856",
    "btn_blue": "#2563EB",
    "btn_blue_hover": "#1D4ED8",
    "btn_green": "#229A56",
    "btn_green_hover": "#197A43",
    "btn_red": "#DC2626",
    "btn_red_hover": "#B91C1C",
    "badge_mentah_bg": "#DBEAFE",
    "badge_mentah_fg": "#1D4ED8",
    "badge_jadi_bg": "#DCFCE7",
    "badge_jadi_fg": "#15803D",
}


def format_rupiah(nominal: int | float) -> str:
    return f"Rp{int(nominal):,}".replace(",", ".")


# ==============================================================================
# LAYER ADAPTER / BRIDGE KE BACKEND (food_suplier_app)
# ==============================================================================
class BackendBridge:
    """
    Penghubung antara GUI CustomTkinter dan backend food_suplier_app
    (InventarisService, LayananPenjualan, LaporanService).
    """

    def __init__(self):
        # TODO: Import & inisialisasi service backend Anda di sini, contoh:
        # from services.inventaris_service import InventarisService
        # from services.layanan_penjualan import LayananPenjualan
        # from services.laporan_service import LaporanService
        # self.inventaris_srv = InventarisService(...)
        # self.penjualan_srv = LayananPenjualan(...)
        # self.laporan_srv = LaporanService(...)

        # Data awal simulasi (sesuai tampilan Lampiran 1 & model food_suplier_app)
        self.user_aktif = {"nama": "Leo", "role": "Seller", "saldo_customer": 2_000_000}
        self.batas_stok_kritis = 10

        self.inventaris = [
            {"kode": "B001", "nama": "Tepung Terigu", "jenis": "Bahan Mentah", "stok": 45, "harga": 12000},
            {"kode": "B002", "nama": "Gula Pasir", "jenis": "Bahan Mentah", "stok": 30, "harga": 14000},
            {"kode": "BJ01", "nama": "Roti Tawar", "jenis": "Bahan Jadi", "stok": 18, "harga": 15000},
        ]

        self.transaksi = [
            {
                "tanggal": "18 Nov 2025",
                "id_pesanan": "P0001",
                "customer": "Leo",
                "alamat": "Jalan Pagesangan no.1",
                "total": 90000,
                "status": "Berhasil",
                "items": [
                    {"kode": "B001", "nama": "Tepung Terigu", "jumlah": 5, "harga": 12000},
                    {"kode": "BJ01", "nama": "Roti Tawar", "jumlah": 2, "harga": 15000},
                ],
            }
        ]

    # --- INVENTARIS (Bind ke InventarisService & utils/validasi_barang.py) ---
    def get_all_barang(self) -> list[dict]:
        return self.inventaris

    def get_barang_by_kode(self, kode: str) -> dict | None:
        return next((b for b in self.inventaris if b["kode"] == kode), None)

    def tambah_barang(self, data: dict) -> tuple[bool, str]:
        if not data["kode"] or not data["nama"]:
            return False, "Kode dan Nama Barang wajib diisi."
        if self.get_barang_by_kode(data["kode"]):
            return False, f"Kode barang '{data['kode']}' sudah terdaftar."
        self.inventaris.append(data)
        return True, "Barang berhasil ditambahkan."

    def update_barang(self, kode_lama: str, data_baru: dict) -> tuple[bool, str]:
        for idx, item in enumerate(self.inventaris):
            if item["kode"] == kode_lama:
                self.inventaris[idx] = data_baru
                return True, "Data barang berhasil diperbarui."
        return False, "Barang tidak ditemukan."

    def hapus_barang(self, kode: str) -> tuple[bool, str]:
        self.inventaris = [b for b in self.inventaris if b["kode"] != kode]
        return True, "Barang berhasil dihapus."

    # --- TRANSAKSI / PESANAN (Bind ke LayananPenjualan & utils/validasi_pesanan.py) ---
    def proses_pesanan(self, customer: str, alamat: str, items: list[dict]) -> tuple[bool, str]:
        if not customer.strip() or not alamat.strip():
            return False, "Nama Customer dan Alamat wajib diisi."
        if not items:
            return False, "Tambahkan minimal 1 item pesanan."

        total = 0
        for item in items:
            barang = self.get_barang_by_kode(item["kode"])
            if not barang:
                return False, f"Barang {item['kode']} tidak valid."
            if item["jumlah"] <= 0:
                return False, f"Jumlah untuk {barang['nama']} minimal 1."
            if barang["stok"] < item["jumlah"]:
                return False, f"Stok {barang['nama']} tidak mencukupi (tersisa {barang['stok']})."
            total += barang["harga"] * item["jumlah"]

        if self.user_aktif["saldo_customer"] < total:
            return False, "Saldo Customer tidak mencukupi untuk transaksi ini."

        # Kurangi stok & potong saldo
        for item in items:
            barang = self.get_barang_by_kode(item["kode"])
            barang["stok"] -= item["jumlah"]
        self.user_aktif["saldo_customer"] -= total

        id_baru = f"P{len(self.transaksi) + 1:04d}"
        tgl_sekarang = datetime.date.today().strftime("%d %b %Y")
        self.transaksi.insert(
            0,
            {
                "tanggal": tgl_sekarang,
                "id_pesanan": id_baru,
                "customer": customer.strip(),
                "alamat": alamat.strip(),
                "total": total,
                "status": "Berhasil",
                "items": items,
            },
        )
        return True, f"Pesanan {id_baru} berhasil diproses! Total: {format_rupiah(total)}"

    # --- LAPORAN & KPI (Bind ke LaporanService & laporan_stok.py) ---
    def get_kpi_summary(self) -> dict:
        stok_kritis = [b for b in self.inventaris if b["stok"] <= self.batas_stok_kritis]
        return {
            "total_barang": len(self.inventaris),
            "total_transaksi": len(self.transaksi),
            "stok_kritis_count": len(stok_kritis),
            "saldo_customer": self.user_aktif["saldo_customer"],
        }

    def generate_teks_laporan(self, mode: str = "semua") -> str:
        daftar = (
            self.inventaris
            if mode == "semua"
            else [b for b in self.inventaris if b["stok"] <= self.batas_stok_kritis]
        )
        judul = "LAPORAN SELURUH STOK GUDANG" if mode == "semua" else f"LAPORAN STOK KRITIS (<= {self.batas_stok_kritis})"
        lines = [
            "=" * 62,
            f"  {judul}",
            f"  Tanggal Cetak : {datetime.datetime.now().strftime('%d %b %Y %H:%M')}",
            "=" * 62,
            f"{'KODE':<8} {'NAMA BARANG':<20} {'JENIS':<15} {'STOK':>5} {'HARGA':>12}",
            "-" * 62,
        ]
        if not daftar:
            lines.append("  (Tidak ada data barang yang sesuai kriteria)")
        else:
            for b in daftar:
                lines.append(
                    f"{b['kode']:<8} {b['nama']:<20} {b['jenis']:<15} {b['stok']:>5} {format_rupiah(b['harga']):>12}"
                )
        lines.append("=" * 62)
        return "\n".join(lines)


# ==============================================================================
# MODAL DIALOG: TAMBAH / EDIT BARANG (CTkToplevel)
# ==============================================================================
class FormBarangModal(ctk.CTkToplevel):
    def __init__(self, parent, title: str, on_submit, initial_data: dict | None = None):
        super().__init__(parent)
        self.title(title)
        self.geometry("420x410")
        self.resizable(False, False)
        self.configure(fg_color=COLORS["card_bg"])
        self.transient(parent)
        self.grab_set()

        self.on_submit = on_submit
        self.initial_data = initial_data

        header = ctk.CTkFrame(self, fg_color=COLORS["header_navy"], corner_radius=0, height=50)
        header.pack(fill="x")
        ctk.CTkLabel(
            header,
            text=f"📦  {title}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="white",
        ).pack(side="left", padx=18, pady=12)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=22, pady=16)

        ctk.CTkLabel(body, text="Kode Barang", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_dark"]).pack(anchor="w")
        self.entry_kode = ctk.CTkEntry(body, placeholder_text="Contoh: B003 atau BJ02", height=34)
        self.entry_kode.pack(fill="x", pady=(2, 10))

        ctk.CTkLabel(body, text="Nama Barang", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_dark"]).pack(anchor="w")
        self.entry_nama = ctk.CTkEntry(body, placeholder_text="Masukkan nama barang", height=34)
        self.entry_nama.pack(fill="x", pady=(2, 10))

        ctk.CTkLabel(body, text="Jenis Barang", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_dark"]).pack(anchor="w")
        self.seg_jenis = ctk.CTkSegmentedButton(body, values=["Bahan Mentah", "Bahan Jadi"], height=32)
        self.seg_jenis.set("Bahan Mentah")
        self.seg_jenis.pack(fill="x", pady=(2, 10))

        row_num = ctk.CTkFrame(body, fg_color="transparent")
        row_num.pack(fill="x", pady=(0, 14))
        row_num.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(row_num, text="Stok", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_dark"]).grid(row=0, column=0, sticky="w")
        self.entry_stok = ctk.CTkEntry(row_num, placeholder_text="0", height=34)
        self.entry_stok.grid(row=1, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkLabel(row_num, text="Harga (Rp)", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_dark"]).grid(row=0, column=1, sticky="w", padx=(6, 0))
        self.entry_harga = ctk.CTkEntry(row_num, placeholder_text="10000", height=34)
        self.entry_harga.grid(row=1, column=1, sticky="ew", padx=(6, 0))

        if initial_data:
            self.entry_kode.insert(0, initial_data["kode"])
            self.entry_kode.configure(state="disabled")
            self.entry_nama.insert(0, initial_data["nama"])
            self.seg_jenis.set(initial_data["jenis"])
            self.entry_stok.insert(0, str(initial_data["stok"]))
            self.entry_harga.insert(0, str(initial_data["harga"]))

        btn_row = ctk.CTkFrame(body, fg_color="transparent")
        btn_row.pack(fill="x", pady=(6, 0))
        ctk.CTkButton(
            btn_row,
            text="Batal",
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color=COLORS["text_dark"],
            width=100,
            command=self.destroy,
        ).pack(side="right", padx=(8, 0))
        ctk.CTkButton(
            btn_row,
            text="Simpan Data",
            fg_color=COLORS["btn_blue"],
            hover_color=COLORS["btn_blue_hover"],
            width=130,
            command=self._handle_save,
        ).pack(side="right")

    def _handle_save(self):
        try:
            stok = int(self.entry_stok.get().strip())
            harga = int(self.entry_harga.get().strip())
            if stok < 0 or harga < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Tidak Valid", "Stok dan Harga harus berupa angka bulat >= 0.", parent=self)
            return

        payload = {
            "kode": self.entry_kode.get().strip().upper(),
            "nama": self.entry_nama.get().strip(),
            "jenis": self.seg_jenis.get(),
            "stok": stok,
            "harga": harga,
        }
        ok, msg = self.on_submit(payload)
        if ok:
            self.destroy()
        else:
            messagebox.showwarning("Peringatan", msg, parent=self)


# ==============================================================================
# MODAL DIALOG: PRATINJAU LAPORAN STOK (CTkToplevel)
# ==============================================================================
class LaporanModal(ctk.CTkToplevel):
    def __init__(self, parent, title: str, report_text: str):
        super().__init__(parent)
        self.title(title)
        self.geometry("620x420")
        self.configure(fg_color=COLORS["card_bg"])
        self.transient(parent)
        self.grab_set()

        header = ctk.CTkFrame(self, fg_color=COLORS["header_navy"], corner_radius=0, height=48)
        header.pack(fill="x")
        ctk.CTkLabel(
            header,
            text=f"📊  {title}",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="white",
        ).pack(side="left", padx=18, pady=12)

        textbox = ctk.CTkTextbox(
            self,
            font=ctk.CTkFont(family="Consolas", size=12),
            fg_color="#F8FAFC",
            border_width=1,
            border_color=COLORS["card_border"],
        )
        textbox.pack(fill="both", expand=True, padx=18, pady=16)
        textbox.insert("1.0", report_text)
        textbox.configure(state="disabled")

        ctk.CTkButton(
            self,
            text="Tutup",
            fg_color=COLORS["btn_blue"],
            width=110,
            command=self.destroy,
        ).pack(pady=(0, 16))


# ==============================================================================
# APLIKASI UTAMA: FOOD SUPPLIER APP
# ==============================================================================
class FoodSupplierApp(ctk.CTk):
    def __init__(self, bridge: BackendBridge):
        super().__init__()
        self.bridge = bridge

        self.title("Food Supplier App")
        self.geometry("1340x820")
        self.minsize(1160, 720)
        self.configure(fg_color=COLORS["bg_main"])

        # State keranjang pesanan aktif (default mencerminkan Lampiran 1)
        self.cart_items: list[dict] = [
            {"kode": "B001", "jumlah": 5},
            {"kode": "BJ01", "jumlah": 2},
        ]
        self.active_menu = "Dashboard"
        self.nav_buttons: dict[str, ctk.CTkButton] = {}

        # Grid Root: Kolom 0 = Sidebar, Kolom 1 = Konten Utama
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=18, pady=16)

        self.render_dashboard()

    # --------------------------------------------------------------------------
    # SIDEBAR KIRI
    # --------------------------------------------------------------------------
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=COLORS["sidebar_bg"])
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        # Brand Header
        brand_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand_frame.pack(fill="x", padx=16, pady=(24, 22))

        ctk.CTkLabel(
            brand_frame,
            text="🛒",
            font=ctk.CTkFont(size=42),
            text_color="white",
        ).pack()
        ctk.CTkLabel(
            brand_frame,
            text="Food Supplier",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="white",
        ).pack(pady=(2, 0))
        ctk.CTkLabel(
            brand_frame,
            text="Kelola Stok, Layani Pesanan",
            font=ctk.CTkFont(size=11),
            text_color="#CBD5E1",
        ).pack()

        # Menu Items
        menus = [
            ("Dashboard", "🏠  Dashboard"),
            ("Inventaris", "📦  Inventaris"),
            ("Transaksi", "🛒  Transaksi"),
            ("Laporan", "📄  Laporan"),
            ("Pengaturan", "⚙️  Pengaturan"),
            ("Tentang", "ℹ️  Tentang"),
        ]
        for key, label in menus:
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                anchor="w",
                height=42,
                corner_radius=10,
                font=ctk.CTkFont(size=14, weight="bold" if key == self.active_menu else "normal"),
                fg_color=COLORS["sidebar_active"] if key == self.active_menu else "transparent",
                hover_color=COLORS["sidebar_active"] if key == self.active_menu else COLORS["sidebar_hover"],
                text_color="white",
                command=lambda k=key: self.switch_menu(k),
            )
            btn.pack(fill="x", padx=14, pady=3)
            self.nav_buttons[key] = btn

        # Bottom Profile & Logout
        bottom_box = ctk.CTkFrame(sidebar, fg_color="transparent")
        bottom_box.pack(side="bottom", fill="x", padx=18, pady=20)

        profile_row = ctk.CTkFrame(bottom_box, fg_color="transparent")
        profile_row.pack(fill="x", pady=(0, 12))

        avatar = ctk.CTkLabel(
            profile_row,
            text="👤",
            width=36,
            height=36,
            corner_radius=18,
            fg_color="#284B82",
            text_color="white",
            font=ctk.CTkFont(size=16),
        )
        avatar.pack(side="left")

        user_info = ctk.CTkFrame(profile_row, fg_color="transparent")
        user_info.pack(side="left", padx=10)
        ctk.CTkLabel(
            user_info,
            text=self.bridge.user_aktif["nama"],
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="white",
        ).pack(anchor="w")
        ctk.CTkLabel(
            user_info,
            text=self.bridge.user_aktif["role"],
            font=ctk.CTkFont(size=11),
            text_color="#94A3B8",
        ).pack(anchor="w")

        ctk.CTkButton(
            bottom_box,
            text="↪  Keluar",
            anchor="w",
            height=36,
            fg_color="transparent",
            hover_color=COLORS["sidebar_hover"],
            text_color="#E2E8F0",
            font=ctk.CTkFont(size=13),
            command=self._handle_logout,
        ).pack(fill="x")

    def switch_menu(self, menu_name: str):
        self.active_menu = menu_name
        for key, btn in self.nav_buttons.items():
            is_active = key == menu_name
            btn.configure(
                fg_color=COLORS["sidebar_active"] if is_active else "transparent",
                hover_color=COLORS["sidebar_active"] if is_active else COLORS["sidebar_hover"],
                font=ctk.CTkFont(size=14, weight="bold" if is_active else "normal"),
            )

        if menu_name == "Dashboard":
            self.render_dashboard()
        elif menu_name == "Inventaris":
            self.render_single_section("Inventaris")
        elif menu_name == "Transaksi":
            self.render_single_section("Transaksi")
        elif menu_name == "Laporan":
            self.open_laporan_modal("semua")
        else:
            self.render_info_page(menu_name)

    def _clear_main(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    # --------------------------------------------------------------------------
    # HALAMAN UTAMA: DASHBOARD (4 BARIS SESUAI LAMPIRAN 1)
    # --------------------------------------------------------------------------
    def render_dashboard(self):
        self._clear_main()
        self.main_container.grid_columnconfigure((0, 1), weight=1, uniform="col")
        self.main_container.grid_rowconfigure(0, weight=0)
        self.main_container.grid_rowconfigure(1, weight=0)
        self.main_container.grid_rowconfigure(2, weight=3)
        self.main_container.grid_rowconfigure(3, weight=2)

        # --- BARIS 0: WELCOME BANNER + SALDO CUSTOMER ---
        top_row = ctk.CTkFrame(self.main_container, fg_color="transparent")
        top_row.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        top_row.grid_columnconfigure(0, weight=3)
        top_row.grid_columnconfigure(1, weight=1)

        banner = ctk.CTkFrame(top_row, fg_color=COLORS["banner_bg"], corner_radius=14)
        banner.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        banner_text = ctk.CTkFrame(banner, fg_color="transparent")
        banner_text.pack(side="left", padx=22, pady=16)
        ctk.CTkLabel(
            banner_text,
            text=f"Selamat Datang, {self.bridge.user_aktif['nama']}!",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=COLORS["text_dark"],
        ).pack(anchor="w")
        ctk.CTkLabel(
            banner_text,
            text="Kelola bisnis supplier Anda dengan mudah dan efisien.",
            font=ctk.CTkFont(size=13),
            text_color="#1E3A5F",
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkLabel(
            banner,
            text="🥖🥬🥛🍅",
            font=ctk.CTkFont(size=34),
        ).pack(side="right", padx=24)

        saldo_card = ctk.CTkFrame(
            top_row,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=14,
        )
        saldo_card.grid(row=0, column=1, sticky="nsew")

        saldo_inner = ctk.CTkFrame(saldo_card, fg_color="transparent")
        saldo_inner.pack(expand=True, fill="both", padx=18, pady=14)
        ctk.CTkLabel(
            saldo_inner,
            text="👛",
            font=ctk.CTkFont(size=30),
            text_color=COLORS["kpi_blue"],
        ).pack(side="left", padx=(0, 12))

        saldo_info = ctk.CTkFrame(saldo_inner, fg_color="transparent")
        saldo_info.pack(side="left")
        ctk.CTkLabel(
            saldo_info,
            text="Saldo Customer",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w")
        self.lbl_saldo = ctk.CTkLabel(
            saldo_info,
            text=format_rupiah(self.bridge.user_aktif["saldo_customer"]),
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text_dark"],
        )
        self.lbl_saldo.pack(anchor="w")

        # --- BARIS 1: 3 KARTU KPI ---
        kpi_row = ctk.CTkFrame(self.main_container, fg_color="transparent")
        kpi_row.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        kpi_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="kpi")

        kpi = self.bridge.get_kpi_summary()
        self._create_kpi_card(
            kpi_row,
            col=0,
            bg=COLORS["kpi_blue"],
            icon="📦",
            title="Total Barang",
            value=str(kpi["total_barang"]),
            link_text="Lihat Detail  →",
            text_color="white",
            command=lambda: self.switch_menu("Inventaris"),
            padx=(0, 10),
        )
        self._create_kpi_card(
            kpi_row,
            col=1,
            bg=COLORS["kpi_green"],
            icon="🛒",
            title="Total Transaksi",
            value=str(kpi["total_transaksi"]),
            link_text="Lihat Riwayat  →",
            text_color="white",
            command=lambda: self.switch_menu("Transaksi"),
            padx=(5, 5),
        )
        self._create_kpi_card(
            kpi_row,
            col=2,
            bg=COLORS["kpi_orange"],
            icon="⚠️",
            title="Stok Kritis",
            value=str(kpi["stok_kritis_count"]),
            link_text="Lihat Peringatan  →",
            text_color=COLORS["text_dark"],
            command=lambda: self.open_laporan_modal("kritis"),
            padx=(10, 0),
        )

        # --- BARIS 2: DATA INVENTARIS (KIRI) & PROSES PESANAN (KANAN) ---
        self._build_inventaris_card(parent=self.main_container, row=2, col=0, padx=(0, 8), pady=(0, 12))
        self._build_pesanan_card(parent=self.main_container, row=2, col=1, padx=(8, 0), pady=(0, 12))

        # --- BARIS 3: RIWAYAT TRANSAKSI (KIRI) & LAPORAN STOK (KANAN) ---
        self._build_riwayat_card(parent=self.main_container, row=3, col=0, padx=(0, 8), pady=0)
        self._build_laporan_card(parent=self.main_container, row=3, col=1, padx=(8, 0), pady=0)

    def _create_kpi_card(self, parent, col, bg, icon, title, value, link_text, text_color, command, padx):
        card = ctk.CTkFrame(parent, fg_color=bg, corner_radius=14, height=96)
        card.grid(row=0, column=col, sticky="nsew", padx=padx)
        card.grid_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=18, pady=12)

        ctk.CTkLabel(inner, text=icon, font=ctk.CTkFont(size=34), text_color=text_color).pack(side="left", padx=(0, 14))

        mid = ctk.CTkFrame(inner, fg_color="transparent")
        mid.pack(side="left", fill="y")
        ctk.CTkLabel(mid, text=title, font=ctk.CTkFont(size=12, weight="bold"), text_color=text_color).pack(anchor="w")
        ctk.CTkLabel(mid, text=value, font=ctk.CTkFont(size=26, weight="bold"), text_color=text_color).pack(anchor="w")

        link_btn = ctk.CTkButton(
            inner,
            text=link_text,
            fg_color="transparent",
            hover=False,
            text_color=text_color,
            font=ctk.CTkFont(size=11, weight="bold"),
            width=90,
            command=command,
        )
        link_btn.pack(side="right", anchor="s")

    # --------------------------------------------------------------------------
    # KARTU 1: DATA INVENTARIS
    # --------------------------------------------------------------------------
    def _build_inventaris_card(self, parent, row, col, padx, pady):
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=14,
        )
        card.grid(row=row, column=col, sticky="nsew", padx=padx, pady=pady)
        card.grid_rowconfigure(1, weight=1)
        card.grid_columnconfigure(0, weight=1)

        # Header Navy
        header = ctk.CTkFrame(card, fg_color=COLORS["header_navy"], corner_radius=10, height=44)
        header.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        ctk.CTkLabel(
            header,
            text="📦  Data Inventaris",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white",
        ).pack(side="left", padx=14, pady=8)

        ctk.CTkButton(
            header,
            text="Tambah Barang  +",
            fg_color=COLORS["kpi_blue"],
            hover_color=COLORS["btn_blue_hover"],
            font=ctk.CTkFont(size=12, weight="bold"),
            height=28,
            corner_radius=8,
            command=self.open_tambah_barang_modal,
        ).pack(side="right", padx=12, pady=8)

        # Tabel Inventaris
        table_wrap = ctk.CTkScrollableFrame(card, fg_color="transparent")
        table_wrap.grid(row=1, column=0, sticky="nsew", padx=10, pady=6)
        col_weights = [1, 2, 2, 1, 2, 1]
        for idx, w in enumerate(col_weights):
            table_wrap.grid_columnconfigure(idx, weight=w)

        headers = ["Kode", "Nama Barang", "Jenis", "Stok", "Harga", "Aksi"]
        for c_idx, h_text in enumerate(headers):
            ctk.CTkLabel(
                table_wrap,
                text=h_text,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLORS["text_dark"],
            ).grid(row=0, column=c_idx, sticky="w", padx=6, pady=(4, 8))

        for r_idx, item in enumerate(self.bridge.get_all_barang(), start=1):
            is_mentah = item["jenis"] == "Bahan Mentah"
            badge_bg = COLORS["badge_mentah_bg"] if is_mentah else COLORS["badge_jadi_bg"]
            badge_fg = COLORS["badge_mentah_fg"] if is_mentah else COLORS["badge_jadi_fg"]

            ctk.CTkLabel(table_wrap, text=item["kode"], font=ctk.CTkFont(size=12), text_color=COLORS["text_dark"]).grid(
                row=r_idx, column=0, sticky="w", padx=6, pady=6
            )
            ctk.CTkLabel(table_wrap, text=item["nama"], font=ctk.CTkFont(size=12), text_color=COLORS["text_dark"]).grid(
                row=r_idx, column=1, sticky="w", padx=6, pady=6
            )

            badge = ctk.CTkLabel(
                table_wrap,
                text=item["jenis"],
                fg_color=badge_bg,
                text_color=badge_fg,
                corner_radius=8,
                font=ctk.CTkFont(size=11, weight="bold"),
                padx=8,
                pady=2,
            )
            badge.grid(row=r_idx, column=2, sticky="w", padx=6, pady=6)

            ctk.CTkLabel(
                table_wrap,
                text=str(item["stok"]),
                font=ctk.CTkFont(size=12, weight="bold" if item["stok"] <= self.bridge.batas_stok_kritis else "normal"),
                text_color=COLORS["btn_red"] if item["stok"] <= self.bridge.batas_stok_kritis else COLORS["text_dark"],
            ).grid(row=r_idx, column=3, sticky="w", padx=6, pady=6)

            ctk.CTkLabel(
                table_wrap,
                text=format_rupiah(item["harga"]),
                font=ctk.CTkFont(size=12),
                text_color=COLORS["text_dark"],
            ).grid(row=r_idx, column=4, sticky="w", padx=6, pady=6)

            aksi_box = ctk.CTkFrame(table_wrap, fg_color="transparent")
            aksi_box.grid(row=r_idx, column=5, sticky="w", padx=4, pady=4)

            ctk.CTkButton(
                aksi_box,
                text="✏️",
                width=26,
                height=26,
                corner_radius=6,
                fg_color=COLORS["btn_blue"],
                hover_color=COLORS["btn_blue_hover"],
                command=lambda d=item: self.open_edit_barang_modal(d),
            ).pack(side="left", padx=(0, 4))

            ctk.CTkButton(
                aksi_box,
                text="🗑️",
                width=26,
                height=26,
                corner_radius=6,
                fg_color=COLORS["btn_red"],
                hover_color=COLORS["btn_red_hover"],
                command=lambda k=item["kode"]: self.handle_hapus_barang(k),
            ).pack(side="left")

    # --------------------------------------------------------------------------
    # KARTU 2: PROSES PESANAN
    # --------------------------------------------------------------------------
    def _build_pesanan_card(self, parent, row, col, padx, pady):
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=14,
        )
        card.grid(row=row, column=col, sticky="nsew", padx=padx, pady=pady)
        card.grid_rowconfigure(2, weight=1)
        card.grid_columnconfigure(0, weight=1)

        # Header Navy
        header = ctk.CTkFrame(card, fg_color=COLORS["header_navy"], corner_radius=10, height=44)
        header.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        ctk.CTkLabel(
            header,
            text="🛒  Proses Pesanan",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white",
        ).pack(side="left", padx=14, pady=8)

        # Form Customer & Alamat
        form = ctk.CTkFrame(card, fg_color="transparent")
        form.grid(row=1, column=0, sticky="ew", padx=14, pady=(10, 4))
        form.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form, text="Nama Customer", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_dark"]).grid(
            row=0, column=0, sticky="w", padx=(0, 12), pady=4
        )
        self.entry_customer = ctk.CTkEntry(form, height=30, placeholder_text="Nama pelanggan")
        self.entry_customer.insert(0, "Leo")
        self.entry_customer.grid(row=0, column=1, sticky="ew", pady=4)

        ctk.CTkLabel(form, text="Alamat", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_dark"]).grid(
            row=1, column=0, sticky="w", padx=(0, 12), pady=4
        )
        self.entry_alamat = ctk.CTkEntry(form, height=30, placeholder_text="Alamat pengiriman")
        self.entry_alamat.insert(0, "Jalan Pagesangan no.1")
        self.entry_alamat.grid(row=1, column=1, sticky="ew", pady=4)

        # Daftar Item Pesanan
        self.cart_frame = ctk.CTkScrollableFrame(card, fg_color="#F8FAFC", corner_radius=8)
        self.cart_frame.grid(row=2, column=0, sticky="nsew", padx=14, pady=6)

        # Footer Total & Tombol Proses
        footer = ctk.CTkFrame(card, fg_color="transparent")
        footer.grid(row=3, column=0, sticky="ew", padx=14, pady=(4, 12))

        ctk.CTkButton(
            footer,
            text="+  Tambah Item",
            fg_color=COLORS["btn_blue"],
            hover_color=COLORS["btn_blue_hover"],
            font=ctk.CTkFont(size=12, weight="bold"),
            height=32,
            command=self._add_cart_row,
        ).pack(side="left")

        right_box = ctk.CTkFrame(footer, fg_color="transparent")
        right_box.pack(side="right")

        self.lbl_total_pesanan = ctk.CTkLabel(
            right_box,
            text="Total: Rp0",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLORS["text_dark"],
        )
        self.lbl_total_pesanan.pack(anchor="e", pady=(0, 4))

        ctk.CTkButton(
            right_box,
            text="✓  Proses Pesanan",
            fg_color=COLORS["btn_green"],
            hover_color=COLORS["btn_green_hover"],
            font=ctk.CTkFont(size=12, weight="bold"),
            height=34,
            width=145,
            command=self._handle_proses_pesanan,
        ).pack(anchor="e")

        self._refresh_cart_rows()

    def _refresh_cart_rows(self):
        for w in self.cart_frame.winfo_children():
            w.destroy()

        weights = [2, 3, 2, 2, 2, 0]
        for idx, w in enumerate(weights):
            self.cart_frame.grid_columnconfigure(idx, weight=w)

        headers = ["Kode Barang", "Nama Barang", "Jumlah", "Harga", "Subtotal", ""]
        for c_idx, h in enumerate(headers):
            ctk.CTkLabel(
                self.cart_frame,
                text=h,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=COLORS["text_dark"],
            ).grid(row=0, column=c_idx, sticky="w", padx=4, pady=(2, 6))

        kode_options = [b["kode"] for b in self.bridge.get_all_barang()]
        grand_total = 0

        for idx, row_item in enumerate(self.cart_items):
            r = idx + 1
            barang = self.bridge.get_barang_by_kode(row_item["kode"])
            if not barang and kode_options:
                row_item["kode"] = kode_options[0]
                barang = self.bridge.get_barang_by_kode(row_item["kode"])

            nama = barang["nama"] if barang else "-"
            harga = barang["harga"] if barang else 0
            subtotal = harga * row_item["jumlah"]
            grand_total += subtotal

            opt = ctk.CTkOptionMenu(
                self.cart_frame,
                values=kode_options if kode_options else ["-"],
                width=78,
                height=26,
                fg_color="white",
                button_color="#CBD5E1",
                text_color=COLORS["text_dark"],
                command=lambda val, i=idx: self._change_cart_kode(i, val),
            )
            opt.set(row_item["kode"])
            opt.grid(row=r, column=0, sticky="w", padx=4, pady=4)

            ctk.CTkLabel(self.cart_frame, text=nama, font=ctk.CTkFont(size=12), text_color=COLORS["text_dark"]).grid(
                row=r, column=1, sticky="w", padx=4, pady=4
            )

            # Stepper [- jumlah +]
            stepper = ctk.CTkFrame(self.cart_frame, fg_color="white", border_width=1, border_color="#CBD5E1", corner_radius=6)
            stepper.grid(row=r, column=2, sticky="w", padx=4, pady=4)

            ctk.CTkButton(
                stepper,
                text="−",
                width=22,
                height=22,
                fg_color="transparent",
                hover_color="#E2E8F0",
                text_color=COLORS["text_dark"],
                command=lambda i=idx: self._update_cart_qty(i, -1),
            ).pack(side="left")

            ctk.CTkLabel(
                stepper,
                text=str(row_item["jumlah"]),
                width=24,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLORS["text_dark"],
            ).pack(side="left")

            ctk.CTkButton(
                stepper,
                text="+",
                width=22,
                height=22,
                fg_color="transparent",
                hover_color="#E2E8F0",
                text_color=COLORS["text_dark"],
                command=lambda i=idx: self._update_cart_qty(i, 1),
            ).pack(side="left")

            ctk.CTkLabel(self.cart_frame, text=format_rupiah(harga), font=ctk.CTkFont(size=12), text_color=COLORS["text_dark"]).grid(
                row=r, column=3, sticky="w", padx=4, pady=4
            )
            ctk.CTkLabel(
                self.cart_frame,
                text=format_rupiah(subtotal),
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLORS["text_dark"],
            ).grid(row=r, column=4, sticky="w", padx=4, pady=4)

            ctk.CTkButton(
                self.cart_frame,
                text="×",
                width=24,
                height=24,
                corner_radius=6,
                fg_color=COLORS["btn_red"],
                hover_color=COLORS["btn_red_hover"],
                command=lambda i=idx: self._remove_cart_row(i),
            ).grid(row=r, column=5, padx=4, pady=4)

        self.lbl_total_pesanan.configure(text=f"Total: {format_rupiah(grand_total)}")

    def _add_cart_row(self):
        semua = self.bridge.get_all_barang()
        if not semua:
            messagebox.showinfo("Info", "Data inventaris masih kosong.")
            return
        self.cart_items.append({"kode": semua[0]["kode"], "jumlah": 1})
        self._refresh_cart_rows()

    def _remove_cart_row(self, index: int):
        if 0 <= index < len(self.cart_items):
            self.cart_items.pop(index)
            self._refresh_cart_rows()

    def _change_cart_kode(self, index: int, kode_baru: str):
        self.cart_items[index]["kode"] = kode_baru
        self._refresh_cart_rows()

    def _update_cart_qty(self, index: int, delta: int):
        new_qty = self.cart_items[index]["jumlah"] + delta
        if new_qty >= 1:
            self.cart_items[index]["jumlah"] = new_qty
            self._refresh_cart_rows()

    # --------------------------------------------------------------------------
    # KARTU 3: RIWAYAT TRANSAKSI
    # --------------------------------------------------------------------------
    def _build_riwayat_card(self, parent, row, col, padx, pady):
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=14,
        )
        card.grid(row=row, column=col, sticky="nsew", padx=padx, pady=pady)
        card.grid_rowconfigure(1, weight=1)
        card.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(card, fg_color=COLORS["header_navy"], corner_radius=10, height=44)
        header.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        ctk.CTkLabel(
            header,
            text="📄  Riwayat Transaksi",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white",
        ).pack(side="left", padx=14, pady=8)

        ctk.CTkButton(
            header,
            text="Lihat Semua  →",
            fg_color=COLORS["kpi_blue"],
            hover_color=COLORS["btn_blue_hover"],
            font=ctk.CTkFont(size=11, weight="bold"),
            height=26,
            command=lambda: self.switch_menu("Transaksi"),
        ).pack(side="right", padx=12, pady=8)

        table = ctk.CTkScrollableFrame(card, fg_color="transparent")
        table.grid(row=1, column=0, sticky="nsew", padx=10, pady=6)
        for idx, w in enumerate([2, 2, 2, 2, 1]):
            table.grid_columnconfigure(idx, weight=w)

        for c_idx, h in enumerate(["Tanggal", "ID Pesanan", "Customer", "Total", "Status"]):
            ctk.CTkLabel(table, text=h, font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_dark"]).grid(
                row=0, column=c_idx, sticky="w", padx=6, pady=(2, 6)
            )

        for r_idx, trx in enumerate(self.bridge.transaksi, start=1):
            ctk.CTkLabel(table, text=trx["tanggal"], font=ctk.CTkFont(size=12), text_color=COLORS["text_dark"]).grid(
                row=r_idx, column=0, sticky="w", padx=6, pady=4
            )
            ctk.CTkLabel(table, text=trx["id_pesanan"], font=ctk.CTkFont(size=12), text_color=COLORS["text_dark"]).grid(
                row=r_idx, column=1, sticky="w", padx=6, pady=4
            )
            ctk.CTkLabel(table, text=trx["customer"], font=ctk.CTkFont(size=12), text_color=COLORS["text_dark"]).grid(
                row=r_idx, column=2, sticky="w", padx=6, pady=4
            )
            ctk.CTkLabel(
                table,
                text=format_rupiah(trx["total"]),
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLORS["text_dark"],
            ).grid(row=r_idx, column=3, sticky="w", padx=6, pady=4)

            ctk.CTkLabel(
                table,
                text=trx["status"],
                fg_color=COLORS["badge_jadi_bg"],
                text_color=COLORS["badge_jadi_fg"],
                corner_radius=8,
                font=ctk.CTkFont(size=11, weight="bold"),
                padx=8,
                pady=2,
            ).grid(row=r_idx, column=4, sticky="w", padx=6, pady=4)

    # --------------------------------------------------------------------------
    # KARTU 4: LAPORAN STOK
    # --------------------------------------------------------------------------
    def _build_laporan_card(self, parent, row, col, padx, pady):
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["card_bg"],
            border_width=1,
            border_color=COLORS["card_border"],
            corner_radius=14,
        )
        card.grid(row=row, column=col, sticky="nsew", padx=padx, pady=pady)
        card.grid_rowconfigure(1, weight=1)
        card.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(card, fg_color=COLORS["header_navy"], corner_radius=10, height=44)
        header.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        ctk.CTkLabel(
            header,
            text="📊  Laporan Stok",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white",
        ).pack(side="left", padx=14, pady=8)

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=14, pady=12)
        body.grid_columnconfigure((0, 1), weight=1, uniform="lap")
        body.grid_rowconfigure(0, weight=1)

        self._create_report_tile(
            body,
            col=0,
            bg="#F4F8FE",
            border="#BFDBFE",
            icon="📦",
            title="Laporan Seluruh Stok",
            subtitle="Lihat data stok semua barang",
            command=lambda: self.open_laporan_modal("semua"),
            padx=(0, 8),
        )
        self._create_report_tile(
            body,
            col=1,
            bg="#FFF8F1",
            border="#FED7AA",
            icon="⚠️",
            title="Stok Kritis",
            subtitle="Barang dengan stok rendah",
            command=lambda: self.open_laporan_modal("kritis"),
            padx=(8, 0),
        )

    def _create_report_tile(self, parent, col, bg, border, icon, title, subtitle, command, padx):
        tile = ctk.CTkFrame(parent, fg_color=bg, border_width=1, border_color=border, corner_radius=12)
        tile.grid(row=0, column=col, sticky="nsew", padx=padx)

        inner = ctk.CTkFrame(tile, fg_color="transparent")
        inner.pack(expand=True, fill="both", padx=14, pady=12)

        ctk.CTkLabel(inner, text=icon, font=ctk.CTkFont(size=28)).pack(side="left", padx=(0, 10))
        txt = ctk.CTkFrame(inner, fg_color="transparent")
        txt.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(txt, text=title, font=ctk.CTkFont(size=13, weight="bold"), text_color=COLORS["text_dark"]).pack(anchor="w")
        ctk.CTkLabel(txt, text=subtitle, font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]).pack(anchor="w")

        ctk.CTkButton(
            inner,
            text="›",
            width=28,
            height=28,
            fg_color="transparent",
            hover_color="#E2E8F0",
            text_color=COLORS["btn_blue"],
            font=ctk.CTkFont(size=18, weight="bold"),
            command=command,
        ).pack(side="right")

    # --------------------------------------------------------------------------
    # HALAMAN SEKUNDER (INVENTARIS / TRANSAKSI / PENGATURAN / TENTANG)
    # --------------------------------------------------------------------------
    def render_single_section(self, section: str):
        self._clear_main()
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)
        if section == "Inventaris":
            self._build_inventaris_card(self.main_container, row=0, col=0, padx=0, pady=0)
        elif section == "Transaksi":
            self._build_riwayat_card(self.main_container, row=0, col=0, padx=0, pady=0)

    def render_info_page(self, section: str):
        self._clear_main()
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)
        card = ctk.CTkFrame(self.main_container, fg_color=COLORS["card_bg"], corner_radius=14)
        card.grid(row=0, column=0, sticky="nsew")

        desc = (
            "Atur batas peringatan stok kritis dan preferensi penyimpanan (CSV / JSON / TXT)."
            if section == "Pengaturan"
            else "Food Supplier App — Sistem Manajemen Inventaris & Pemesanan Terintegrasi."
        )
        ctk.CTkLabel(card, text=section, font=ctk.CTkFont(size=22, weight="bold"), text_color=COLORS["text_dark"]).pack(
            anchor="w", padx=24, pady=(24, 6)
        )
        ctk.CTkLabel(card, text=desc, font=ctk.CTkFont(size=13), text_color=COLORS["text_muted"]).pack(
            anchor="w", padx=24
        )

    # --------------------------------------------------------------------------
    # EVENT HANDLERS & MODAL TRIGGERS
    # --------------------------------------------------------------------------
    def open_tambah_barang_modal(self):
        def on_save(payload):
            ok, msg = self.bridge.tambah_barang(payload)
            if ok:
                self.render_dashboard()
            return ok, msg

        FormBarangModal(self, "Tambah Barang Baru", on_submit=on_save)

    def open_edit_barang_modal(self, item: dict):
        def on_save(payload):
            ok, msg = self.bridge.update_barang(item["kode"], payload)
            if ok:
                self.render_dashboard()
            return ok, msg

        FormBarangModal(self, f"Edit Barang ({item['kode']})", on_submit=on_save, initial_data=item)

    def handle_hapus_barang(self, kode: str):
        if messagebox.askyesno("Konfirmasi Hapus", f"Hapus barang dengan kode {kode}?"):
            self.bridge.hapus_barang(kode)
            self.cart_items = [c for c in self.cart_items if c["kode"] != kode]
            self.render_dashboard()

    def _handle_proses_pesanan(self):
        customer = self.entry_customer.get()
        alamat = self.entry_alamat.get()
        ok, msg = self.bridge.proses_pesanan(customer, alamat, self.cart_items)
        if ok:
            messagebox.showinfo("Transaksi Berhasil", msg)
            self.cart_items = []
            self.render_dashboard()
        else:
            messagebox.showwarning("Gagal Memproses Pesanan", msg)

    def open_laporan_modal(self, mode: str):
        judul = "Laporan Seluruh Stok" if mode == "semua" else "Laporan Stok Kritis"
        teks = self.bridge.generate_teks_laporan(mode)
        LaporanModal(self, judul, teks)

    def _handle_logout(self):
        if messagebox.askyesno("Keluar Aplikasi", "Apakah Anda yakin ingin keluar dari Food Supplier App?"):
            self.destroy()


if __name__ == "__main__":
    bridge = BackendBridge()
    app = FoodSupplierApp(bridge)
    app.mainloop()
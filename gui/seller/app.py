from __future__ import annotations

import sys
import os  
    
# Pastikan root project ada di sys.path (supaya "import models", "import interface" jalan)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".." ))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:
    import tkinter.messagebox as messagebox
    import customtkinter as ctk
except ModuleNotFoundError as e:
    missing = getattr(e, "name", str(e))
    print("=" * 60)
    print("DEPENDENCY BELUM TERINSTALL")
    print(f"Modul hilang: {missing}")
    print()
    print("Jalankan perintah ini di terminal:")
    print("    pip install customtkinter")
    print("    # atau")
    print("    pip install -r requirements.txt")
    print("=" * 60)
    raise SystemExit(1) from e

from gui.seller.theme import COLORS
from gui.seller.bridge import BackendBridge
from gui.seller.dashboard import HalamanDashboard
from gui.seller.pemesanan import HalamanPemesanan
from gui.seller.manajemen_inventaris import HalamanManajemenInventaris
from gui.seller.ringkasan_pendapatan import HalamanRingkasanPendapatan
from gui.seller.laporan_kritis import HalamanLaporanKritis
from gui.seller.manajemen_kadaluarsa import HalamanManajemenKadaluarsa
from gui.seller.grafik_tren import HalamanGrafikTren
from gui.seller.pesanan_masuk import HalamanPesananMasuk
from gui.seller.analisis_ai import HalamanAnalisisAI


class FoodSupplierApp(ctk.CTk):
    MENUS = [
        ("dashboard", "Dashboard"),
        ("pesanan_masuk", "Pesanan Masuk"),
        ("pemesanan", "Pemesanan"),
        ("inventaris", "Inventaris"),
        ("pendapatan", "Pendapatan"),
        ("laporan", "Stok Kritis"),
        ("kadaluarsa", "Kedaluwarsa"),
        ("tren", "Tren Penjualan"),
        ("analisis_ai", "Analisis AI"),
    ]

    def __init__(self, bridge: BackendBridge | None = None):
        super().__init__()
        self.bridge = bridge or BackendBridge()

        self.title("Food Supplier App")
        self.geometry("1180x720")
        self.minsize(960, 600)
        self.configure(fg_color=COLORS["bg_main"])

        self.active_menu = "dashboard"
        self.nav_buttons: dict[str, ctk.CTkButton] = {}

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._bangun_sidebar()
        self._bangun_konten()
        self.switch_menu("dashboard")

    def _bangun_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=COLORS["sidebar_bg"])
        sidebar.grid(row=0, column=0, sticky="nsw")
        sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=16, pady=(24, 20))
        ctk.CTkLabel(brand, text="", font=ctk.CTkFont(size=36)).pack(anchor="w")
        ctk.CTkLabel(
            brand, text="Food Supplier",
            font=ctk.CTkFont(size=18, weight="bold"), text_color="white"
        ).pack(anchor="w")
        ctk.CTkLabel(
            brand, text="Manajemen & Prediksi",
            font=ctk.CTkFont(size=11), text_color="#94A3B8"
        ).pack(anchor="w")

        for key, label in self.MENUS:
            btn = ctk.CTkButton(
                sidebar, text=label, anchor="w", height=42, corner_radius=10,
                font=ctk.CTkFont(size=13),
                fg_color="transparent", hover_color=COLORS["sidebar_hover"],
                text_color="white",
                command=lambda k=key: self.switch_menu(k),
            )
            btn.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[key] = btn

        # Profil bawah
        bottom = ctk.CTkFrame(sidebar, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=16, pady=20)
        ctk.CTkLabel(
            bottom, text=f"  {self.bridge.user_aktif.get('nama', 'User')}",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="white"
        ).pack(anchor="w")
        ctk.CTkLabel(
            bottom, text=self.bridge.user_aktif.get("role", "-"),
            font=ctk.CTkFont(size=11), text_color="#94A3B8"
        ).pack(anchor="w")
        ctk.CTkButton(
            bottom, text="Keluar", height=32,
            fg_color=COLORS["btn_red"], hover_color=COLORS["btn_red_hover"],
            font=ctk.CTkFont(size=12), command=self._keluar
        ).pack(fill="x", pady=(12, 0))

    def _bangun_konten(self):
        self.konten = ctk.CTkFrame(self, fg_color="transparent")
        self.konten.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.konten.grid_columnconfigure(0, weight=1)
        self.konten.grid_rowconfigure(0, weight=1)

    def switch_menu(self, menu_name: str):
        self.active_menu = menu_name
        for key, btn in self.nav_buttons.items():
            aktif = key == menu_name
            btn.configure(
                fg_color=COLORS["sidebar_active"] if aktif else "transparent",
                hover_color=COLORS["sidebar_active"] if aktif else COLORS["sidebar_hover"],
                font=ctk.CTkFont(size=13, weight="bold" if aktif else "normal"),
            )

        # Hapus konten lama
        for w in self.konten.winfo_children():
            w.destroy()

        halaman = self._buat_halaman(menu_name)
        halaman.grid(row=0, column=0, sticky="nsew")

    def _buat_halaman(self, key: str) -> ctk.CTkFrame:
        if key == "dashboard":
            return HalamanDashboard(self.konten, self.bridge, on_navigate=self.switch_menu)
        if key == "pesanan_masuk":
            return HalamanPesananMasuk(self.konten, self.bridge)
        if key == "pemesanan":
            return HalamanPemesanan(self.konten, self.bridge)
        if key == "inventaris":
            return HalamanManajemenInventaris(self.konten, self.bridge)
        if key == "pendapatan":
            return HalamanRingkasanPendapatan(self.konten, self.bridge)
        if key == "laporan":
            return HalamanLaporanKritis(self.konten, self.bridge)
        if key == "kadaluarsa":
            return HalamanManajemenKadaluarsa(self.konten, self.bridge)
        if key == "tren":
            return HalamanGrafikTren(self.konten, self.bridge)
        if key == "analisis_ai":
            return HalamanAnalisisAI(self.konten, self.bridge)

        # fallback
        f = ctk.CTkFrame(self.konten, fg_color="transparent")
        ctk.CTkLabel(
            f, text=f"Halaman '{key}' belum tersedia.",
            text_color=COLORS["text_muted"]
        ).pack(pady=40)
        return f

    def _keluar(self):
        if messagebox.askyesno("Keluar", "Yakin ingin keluar dari Food Supplier App?"):
            self.destroy()


def main():
    try:
        bridge = BackendBridge()
        app = FoodSupplierApp(bridge)
        app.mainloop()
    except Exception as e:
        print("=" * 60)
        print("ERROR saat menjalankan Food Supplier App:")
        print(type(e).__name__ + ":", e)
        print("=" * 60)
        raise


if __name__ == "__main__":
    main()

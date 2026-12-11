from __future__ import annotations

import customtkinter as ctk

from gui.seller.theme import (
    COLORS,
    format_rupiah,
    buat_card,
    buat_label_judul,
    buat_label_muted,
    buat_tombol_primer,
)
from gui.seller.bridge import BackendBridge


class HalamanDashboard(ctk.CTkFrame):
    """Tampilan dashboard utama."""

    def __init__(self, master, bridge: BackendBridge, on_navigate=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.bridge = bridge
        self.on_navigate = on_navigate or (lambda _key: None)

        self.grid_columnconfigure(0, weight=1)

        self._bangun_banner()
        self._bangun_kpi()
        self._bangun_pintasan()
        self.refresh()

    def _bangun_banner(self):
        banner = ctk.CTkFrame(self, fg_color=COLORS["banner_bg"], corner_radius=14)
        banner.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        inner = ctk.CTkFrame(banner, fg_color="transparent")
        inner.pack(fill="x", padx=24, pady=20)

        ctk.CTkLabel(
            inner, text="Food Supplier App",
            font=ctk.CTkFont(size=24, weight="bold"), text_color=COLORS["header_navy"]
        ).pack(anchor="w")
        ctk.CTkLabel(
            inner,
            text="Sistem manajemen inventaris, pemesanan multi-item, laporan kritis, "
                 "kedaluwarsa, dan tren penjualan.",
            font=ctk.CTkFont(size=13), text_color=COLORS["text_muted"]
        ).pack(anchor="w", pady=(4, 0))

    def _bangun_kpi(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        for i in range(4):
            row.grid_columnconfigure(i, weight=1)

        self.kpi_labels = {}
        definisi = [
            ("sku", "Total SKU", COLORS["kpi_blue"]),
            ("stok", "Total Stok", COLORS["kpi_green"]),
            ("nilai", "Nilai Inventaris", COLORS["kpi_orange"]),
            ("kritis", "Item Kritis", COLORS["kpi_red"]),
        ]
        for i, (key, judul, warna) in enumerate(definisi):
            card = buat_card(row)
            card.grid(row=0, column=i, sticky="ew", padx=6)
            ctk.CTkLabel(
                card, text=judul, font=ctk.CTkFont(size=12),
                text_color=COLORS["text_muted"]
            ).pack(anchor="w", padx=16, pady=(14, 2))
            lbl = ctk.CTkLabel(
                card, text="-", font=ctk.CTkFont(size=22, weight="bold"),
                text_color=warna
            )
            lbl.pack(anchor="w", padx=16, pady=(0, 14))
            self.kpi_labels[key] = lbl

    def _bangun_pintasan(self):
        card = buat_card(self)
        card.grid(row=2, column=0, sticky="ew")
        buat_label_judul(card, "Pintasan Fitur", size=16).pack(anchor="w", padx=16, pady=(14, 8))

        grid = ctk.CTkFrame(card, fg_color="transparent")
        grid.pack(fill="x", padx=12, pady=(0, 16))

        pintasan = [
            (" Pemesanan", "pemesanan"),
            (" Inventaris", "inventaris"),
            (" Pendapatan", "pendapatan"),
            (" Stok Kritis", "laporan"),
            (" Kedaluwarsa", "kadaluarsa"),
            (" Tren Penjualan", "tren"),
        ]
        for i, (teks, key) in enumerate(pintasan):
            buat_tombol_primer(
                grid, teks,
                command=lambda k=key: self.on_navigate(k),
                width=150, height=40
            ).grid(row=i // 3, column=i % 3, padx=6, pady=6, sticky="ew")
            grid.grid_columnconfigure(i % 3, weight=1)

    def refresh(self):
        kpi = self.bridge.hitung_kpi()
        self.kpi_labels["sku"].configure(text=str(kpi["total_sku"]))
        self.kpi_labels["stok"].configure(text=str(kpi["total_stok"]))
        self.kpi_labels["nilai"].configure(text=format_rupiah(kpi["nilai_inventaris"]))
        self.kpi_labels["kritis"].configure(text=str(kpi["jumlah_kritis"]))

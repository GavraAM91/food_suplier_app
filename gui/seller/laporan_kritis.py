from __future__ import annotations

import tkinter.messagebox as messagebox
import customtkinter as ctk

from gui.seller.theme import (
    COLORS,
    format_rupiah,
    buat_card,
    buat_label_judul,
    buat_label_muted,
    buat_tombol_primer,
    buat_tombol_bahaya,
)
from gui.seller.bridge import BackendBridge


class ModalLaporan(ctk.CTkToplevel):

    def __init__(self, parent, judul: str, isi: str):
        super().__init__(parent)
        self.title(judul)
        self.geometry("640x480")
        self.configure(fg_color=COLORS["bg_main"])

        header = ctk.CTkFrame(self, fg_color=COLORS["header_navy"], corner_radius=0, height=48)
        header.pack(fill="x")
        ctk.CTkLabel(
            header, text=judul, font=ctk.CTkFont(size=15, weight="bold"), text_color="white"
        ).pack(side="left", padx=16, pady=10)

        textbox = ctk.CTkTextbox(
            self, font=ctk.CTkFont(family="Consolas", size=12),
            fg_color=COLORS["card_bg"], text_color=COLORS["text_dark"]
        )
        textbox.pack(fill="both", expand=True, padx=16, pady=12)
        textbox.insert("1.0", isi)
        textbox.configure(state="disabled")

        ctk.CTkButton(
            self, text="Tutup", width=100,
            fg_color=COLORS["btn_blue"], hover_color=COLORS["btn_blue_hover"],
            command=self.destroy
        ).pack(pady=(0, 16))


class HalamanLaporanKritis(ctk.CTkFrame):

    def __init__(self, master, bridge: BackendBridge, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.bridge = bridge

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._bangun_header()
        self._bangun_kpi_dan_tombol()
        self._bangun_daftar()
        self.refresh()

    def _bangun_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        buat_label_judul(header, "⚠️  Laporan & Peringatan Barang Kritis").pack(side="left")
        buat_label_muted(
            header,
            f"Batas kritis: stok ≤ {self.bridge.batas_stok_kritis}. Segera restock jika muncul di daftar.",
        ).pack(side="left", padx=(16, 0))

    def _bangun_kpi_dan_tombol(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        row.grid_columnconfigure(0, weight=1)

        self.lbl_kpi = ctk.CTkLabel(
            row, text="Item kritis: 0",
            font=ctk.CTkFont(size=18, weight="bold"), text_color=COLORS["kpi_red"]
        )
        self.lbl_kpi.pack(side="left")

        btn_box = ctk.CTkFrame(row, fg_color="transparent")
        btn_box.pack(side="right")
        buat_tombol_primer(
            btn_box, " Laporan Semua Stok",
            command=lambda: self._buka_laporan("semua"), width=170
        ).pack(side="left", padx=4)
        buat_tombol_bahaya(
            btn_box, " Laporan Stok Kritis",
            command=lambda: self._buka_laporan("kritis"), width=170
        ).pack(side="left", padx=4)
        buat_tombol_primer(btn_box, " Refresh", command=self.refresh, width=90).pack(side="left", padx=4)

    def _bangun_daftar(self):
        card = buat_card(self)
        card.grid(row=2, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        buat_label_judul(card, "Daftar Barang di Bawah Batas Kritis", size=15).grid(
            row=0, column=0, sticky="w", padx=16, pady=(12, 6)
        )
        self.scroll = ctk.CTkScrollableFrame(card, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)
        self.scroll.grid_columnconfigure(0, weight=1)

    def refresh(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        kritis = self.bridge.ambil_barang_kritis()
        self.lbl_kpi.configure(text=f"Item kritis: {len(kritis)}")

        if not kritis:
            ctk.CTkLabel(
                self.scroll,
                text=" Tidak ada barang kritis. Semua stok di atas batas.",
                font=ctk.CTkFont(size=14), text_color=COLORS["kpi_green"]
            ).pack(pady=30)
            return

        for item in kritis:
            row = ctk.CTkFrame(self.scroll, fg_color=COLORS["badge_kritis_bg"], corner_radius=8)
            row.pack(fill="x", pady=3, padx=4)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row, text="allert", font=ctk.CTkFont(size=18)
            ).grid(row=0, column=0, padx=(12, 4), pady=10)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.grid(row=0, column=1, sticky="w")
            ctk.CTkLabel(
                info, text=f"{item['kode']} — {item['nama']}",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=COLORS["badge_kritis_fg"]
            ).pack(anchor="w")
            ctk.CTkLabel(
                info,
                text=f"Stok tersisa: {item['stok']}  ·  Harga: {format_rupiah(item['harga'])}  ·  {item['jenis']}",
                font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]
            ).pack(anchor="w")

            ctk.CTkLabel(
                row, text=f"STOK {item['stok']}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=COLORS["kpi_red"]
            ).grid(row=0, column=2, padx=16)

    def _buka_laporan(self, mode: str):
        teks = self.bridge.buat_teks_laporan(mode)
        judul = "Laporan Stok Kritis" if mode == "kritis" else "Laporan Seluruh Stok"
        ModalLaporan(self, judul, teks)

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


class HalamanManajemenKadaluarsa(ctk.CTkFrame):

    def __init__(self, master, bridge: BackendBridge, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.bridge = bridge
        self.hari_batas = 14

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._bangun_header()
        self._bangun_kontrol()
        self._bangun_daftar()
        self.refresh()

    def _bangun_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        buat_label_judul(header, " Manajemen Kedaluwarsa").pack(side="left")
        buat_label_muted(
            header, "Pantau barang yang mendekati atau sudah melewati tanggal kadaluarsa."
        ).pack(side="left", padx=(16, 0))

    def _bangun_kontrol(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        ctk.CTkLabel(
            row, text="Tampilkan yang kadaluarsa dalam",
            font=ctk.CTkFont(size=12), text_color=COLORS["text_dark"]
        ).pack(side="left")

        self.opt_hari = ctk.CTkOptionMenu(
            row, values=["7", "14", "30", "60"],
            width=70, fg_color=COLORS["btn_blue"], button_color=COLORS["btn_blue_hover"],
            command=self._ubah_batas
        )
        self.opt_hari.set("14")
        self.opt_hari.pack(side="left", padx=8)

        ctk.CTkLabel(
            row, text="hari", font=ctk.CTkFont(size=12), text_color=COLORS["text_dark"]
        ).pack(side="left")

        buat_tombol_primer(row, " Refresh", command=self.refresh, width=100).pack(side="right")

        self.lbl_jumlah = ctk.CTkLabel(
            row, text="", font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["kpi_orange"]
        )
        self.lbl_jumlah.pack(side="right", padx=16)

    def _bangun_daftar(self):
        card = buat_card(self)
        card.grid(row=2, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(0, weight=1)

        self.scroll = ctk.CTkScrollableFrame(card, fg_color="transparent")
        self.scroll.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self.scroll.grid_columnconfigure(0, weight=1)

    def _ubah_batas(self, nilai: str):
        self.hari_batas = int(nilai)
        self.refresh()

    def refresh(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        data = self.bridge.ambil_barang_mendekati_kadaluarsa(hari=self.hari_batas)
        self.lbl_jumlah.configure(text=f"{len(data)} item perlu perhatian")

        if not data:
            ctk.CTkLabel(
                self.scroll,
                text=" Tidak ada barang yang mendekati kadaluarsa dalam rentang ini.",
                font=ctk.CTkFont(size=14), text_color=COLORS["kpi_green"]
            ).pack(pady=40)
            return

        # Header
        hdr = ctk.CTkFrame(self.scroll, fg_color=COLORS["header_navy"], corner_radius=6)
        hdr.pack(fill="x", pady=(0, 6))
        for teks, lebar in [
            ("Kode", 70), ("Nama", 160), ("Kadaluarsa", 100),
            ("Sisa Hari", 80), ("Status", 100), ("Stok", 60), ("Harga", 100),
        ]:
            ctk.CTkLabel(
                hdr, text=teks, width=lebar,
                font=ctk.CTkFont(size=11, weight="bold"), text_color="white"
            ).pack(side="left", padx=4, pady=6)

        warna_status = {
            "Sudah lewat": (COLORS["badge_kritis_bg"], COLORS["badge_kritis_fg"]),
            "Kritis": (COLORS["badge_kritis_bg"], COLORS["badge_kritis_fg"]),
            "Mendekati": ("#FEF3C7", "#B45309"),
            "Aman": (COLORS["badge_ok_bg"], COLORS["badge_ok_fg"]),
        }

        for item in data:
            status = item.get("status_kadaluarsa", "-")
            bg, fg = warna_status.get(status, (COLORS["bg_main"], COLORS["text_dark"]))

            row = ctk.CTkFrame(self.scroll, fg_color=bg, corner_radius=6)
            row.pack(fill="x", pady=2)

            nilai = [
                (item["kode"], 70),
                (item["nama"], 160),
                (str(item.get("kadaluarsa", "-")), 100),
                (str(item.get("sisa_hari", "-")), 80),
                (status, 100),
                (str(item["stok"]), 60),
                (format_rupiah(item["harga"]), 100),
            ]
            for teks, lebar in nilai:
                ctk.CTkLabel(
                    row, text=teks, width=lebar,
                    font=ctk.CTkFont(size=12, weight="bold" if teks == status else "normal"),
                    text_color=fg if teks == status else COLORS["text_dark"],
                    anchor="w"
                ).pack(side="left", padx=4, pady=6)

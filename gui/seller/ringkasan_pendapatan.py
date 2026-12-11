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


class HalamanRingkasanPendapatan(ctk.CTkFrame):

    def __init__(self, master, bridge: BackendBridge, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.bridge = bridge

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._bangun_header()
        self._bangun_kpi()
        self._bangun_tabel()
        self.refresh()

    def _bangun_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        buat_label_judul(header, " Ringkasan Pendapatan").pack(side="left")
        buat_label_muted(
            header, "Total pendapatan, jumlah transaksi, dan rincian harian."
        ).pack(side="left", padx=(16, 0))
        buat_tombol_primer(header, " Refresh", command=self.refresh, width=100).pack(side="right")

    def _bangun_kpi(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        for i in range(3):
            row.grid_columnconfigure(i, weight=1)

        self.kpi_total = self._buat_kpi_card(row, 0, "Total Pendapatan", "Rp0", COLORS["kpi_green"])
        self.kpi_trx = self._buat_kpi_card(row, 1, "Jumlah Transaksi", "0", COLORS["kpi_blue"])
        self.kpi_rata = self._buat_kpi_card(row, 2, "Rata-rata / Transaksi", "Rp0", COLORS["kpi_orange"])

    def _buat_kpi_card(self, parent, col, judul, nilai, warna):
        card = buat_card(parent)
        card.grid(row=0, column=col, sticky="ew", padx=6)
        ctk.CTkLabel(
            card, text=judul, font=ctk.CTkFont(size=12),
            text_color=COLORS["text_muted"]
        ).pack(anchor="w", padx=16, pady=(14, 2))
        lbl = ctk.CTkLabel(
            card, text=nilai, font=ctk.CTkFont(size=22, weight="bold"),
            text_color=warna
        )
        lbl.pack(anchor="w", padx=16, pady=(0, 14))
        return lbl

    def _bangun_tabel(self):
        card = buat_card(self)
        card.grid(row=2, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        buat_label_judul(card, "Riwayat Transaksi", size=15).grid(
            row=0, column=0, sticky="w", padx=16, pady=(12, 6)
        )

        self.scroll = ctk.CTkScrollableFrame(card, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)
        self.scroll.grid_columnconfigure(0, weight=1)

        # Header
        hdr = ctk.CTkFrame(self.scroll, fg_color=COLORS["header_navy"], corner_radius=6)
        hdr.pack(fill="x", pady=(0, 4))
        for teks, lebar in [
            ("Tanggal", 120), ("ID Pesanan", 140), ("Customer", 120),
            ("Barang", 140), ("Qty", 50), ("Subtotal", 100),
        ]:
            ctk.CTkLabel(
                hdr, text=teks, width=lebar,
                font=ctk.CTkFont(size=11, weight="bold"), text_color="white"
            ).pack(side="left", padx=4, pady=6)

    def refresh(self):
        data = self.bridge.ringkasan_pendapatan()
        total = data["total_pendapatan"]
        jml = data["jumlah_transaksi"]
        rata = total / jml if jml else 0

        self.kpi_total.configure(text=format_rupiah(total))
        self.kpi_trx.configure(text=str(jml))
        self.kpi_rata.configure(text=format_rupiah(rata))

        # Hapus baris data lama (pertahankan header index 0)
        children = self.scroll.winfo_children()
        for w in children[1:]:
            w.destroy()

        riwayat = data.get("riwayat") or []
        if not riwayat:
            ctk.CTkLabel(
                self.scroll, text="Belum ada transaksi tercatat.",
                font=ctk.CTkFont(size=13), text_color=COLORS["text_muted"]
            ).pack(pady=20)
            return

        for r in riwayat:
            row = ctk.CTkFrame(self.scroll, fg_color=COLORS["bg_main"], corner_radius=4)
            row.pack(fill="x", pady=1)
            nilai = [
                str(r.get("tanggal_transaksi") or r.get("tanggal") or "-")[:16],
                str(r.get("id_pesanan") or "-"),
                str(r.get("nama_customer") or "-"),
                str(r.get("nama_barang") or "-"),
                str(r.get("jumlah_dipesan") or r.get("qty") or "-"),
                format_rupiah(float(r.get("subtotal") or 0)),
            ]
            lebar = [120, 140, 120, 140, 50, 100]
            for teks, w in zip(nilai, lebar):
                ctk.CTkLabel(
                    row, text=teks, width=w, font=ctk.CTkFont(size=11),
                    text_color=COLORS["text_dark"], anchor="w"
                ).pack(side="left", padx=4, pady=4)

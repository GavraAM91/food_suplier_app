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


class HalamanGrafikTren(ctk.CTkFrame):

    def __init__(self, master, bridge: BackendBridge, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.bridge = bridge

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._bangun_header()
        self._bangun_kpi()
        self._bangun_grafik()
        self.refresh()

    def _bangun_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        buat_label_judul(header, "  Grafik Tren Penjualan").pack(side="left")
        buat_label_muted(
            header, "Prediksi tren pendapatan 7 hari ke depan untuk supplier."
        ).pack(side="left", padx=(16, 0))
        buat_tombol_primer(header, "  Muat Prediksi", command=self.refresh, width=130).pack(side="right")

    def _bangun_kpi(self):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        for i in range(2):
            row.grid_columnconfigure(i, weight=1)

        card1 = buat_card(row)
        card1.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkLabel(card1, text="Sumber Prediksi", font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_muted"]).pack(anchor="w", padx=16, pady=(12, 2))
        self.lbl_sumber = ctk.CTkLabel(
            card1, text="-", font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLORS["kpi_blue"]
        )
        self.lbl_sumber.pack(anchor="w", padx=16, pady=(0, 12))

        card2 = buat_card(row)
        card2.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        ctk.CTkLabel(card2, text="Rata-rata Historis / Hari", font=ctk.CTkFont(size=12),
                     text_color=COLORS["text_muted"]).pack(anchor="w", padx=16, pady=(12, 2))
        self.lbl_rata = ctk.CTkLabel(
            card2, text="Rp0", font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLORS["kpi_green"]
        )
        self.lbl_rata.pack(anchor="w", padx=16, pady=(0, 12))

    def _bangun_grafik(self):
        card = buat_card(self)
        card.grid(row=2, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        buat_label_judul(card, "Prediksi 7 Hari ke Depan", size=15).grid(
            row=0, column=0, sticky="w", padx=16, pady=(12, 6)
        )

        self.area_grafik = ctk.CTkFrame(card, fg_color="transparent")
        self.area_grafik.grid(row=1, column=0, sticky="nsew", padx=16, pady=12)
        self.area_grafik.grid_columnconfigure(0, weight=1)

        self.lbl_status = ctk.CTkLabel(
            self.area_grafik, text="Klik 'Muat Prediksi' untuk menampilkan data.",
            font=ctk.CTkFont(size=13), text_color=COLORS["text_muted"]
        )
        self.lbl_status.pack(pady=20)

    def refresh(self):
        for w in self.area_grafik.winfo_children():
            w.destroy()

        hasil = self.bridge.prediksi_tren_7_hari()

        if "error" in hasil and not hasil.get("preview_prediksi_7_hari"):
            ctk.CTkLabel(
                self.area_grafik, text=f"Gagal memuat prediksi: {hasil['error']}",
                font=ctk.CTkFont(size=13), text_color=COLORS["kpi_red"]
            ).pack(pady=20)
            return

        sumber = hasil.get("sumber") or hasil.get("sumber_data") or "AI / Model"
        self.lbl_sumber.configure(text=str(sumber)[:40])

        rata = hasil.get("rata_historis") or 0
        if not rata:
            # coba ambil dari preview
            preview = hasil.get("preview_prediksi_7_hari") or []
            if preview:
                nilai = [float(p.get("prediksi") or p.get("nilai") or 0) for p in preview]
                rata = sum(nilai) / len(nilai) if nilai else 0
        self.lbl_rata.configure(text=format_rupiah(rata))

        preview = hasil.get("preview_prediksi_7_hari") or []
        if not preview:
            ctk.CTkLabel(
                self.area_grafik, text="Tidak ada data prediksi tersedia.",
                font=ctk.CTkFont(size=13), text_color=COLORS["text_muted"]
            ).pack(pady=20)
            return

        # Normalisasi tinggi bar
        nilai_list = []
        for p in preview:
            v = p.get("prediksi") or p.get("nilai") or p.get("total") or 0
            try:
                nilai_list.append(float(v))
            except (TypeError, ValueError):
                nilai_list.append(0.0)

        max_val = max(nilai_list) if nilai_list else 1
        if max_val <= 0:
            max_val = 1

        # Container bar
        bar_container = ctk.CTkFrame(self.area_grafik, fg_color="transparent")
        bar_container.pack(fill="both", expand=True)

        for i, (p, nilai) in enumerate(zip(preview, nilai_list)):
            col = ctk.CTkFrame(bar_container, fg_color="transparent")
            col.pack(side="left", fill="both", expand=True, padx=4)

            tinggi_pct = max(0.08, nilai / max_val)  # minimal 8% biar kelihatan
            tinggi_px = int(180 * tinggi_pct)

            # Spacer atas
            ctk.CTkFrame(col, fg_color="transparent", height=max(10, 200 - tinggi_px)).pack(fill="x")

            bar = ctk.CTkFrame(
                col, fg_color=COLORS["kpi_blue"], corner_radius=6, height=tinggi_px
            )
            bar.pack(fill="x")
            bar.pack_propagate(False)

            ctk.CTkLabel(
                bar, text=format_rupiah(nilai),
                font=ctk.CTkFont(size=10, weight="bold"), text_color="white"
            ).pack(expand=True)

            tgl = str(p.get("tanggal") or f"H+{i+1}")[-5:]  # MM-DD
            ctk.CTkLabel(
                col, text=tgl, font=ctk.CTkFont(size=11),
                text_color=COLORS["text_muted"]
            ).pack(pady=(4, 0))

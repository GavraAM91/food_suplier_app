from __future__ import annotations

import json
import re
import threading
import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox
from typing import Any

import customtkinter as ctk

from gui.seller.analisis_ai_service import (
    SEED_PAYLOAD,
    get_n8n_webhook_url,
    is_webhook_configured,
    kirim_analisis_ai,
)
from gui.seller.bridge import BackendBridge
from gui.seller.theme import (
    COLORS,
    buat_card,
    buat_label_judul,
    buat_label_muted,
    buat_tombol_primer,
    format_rupiah,
)


class HalamanAnalisisAI(ctk.CTkFrame):
    """Halaman Analisis AI Seller untuk mengirim data analitik toko dan menampilkan laporan Markdown."""

    def __init__(self, master, bridge: BackendBridge, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.bridge = bridge

        self._use_preview_seed = ctk.BooleanVar(value=not is_webhook_configured())
        self._show_payload_json = False
        self._show_raw_json = False
        self._is_loading = False
        self._error_msg: str | None = None

        self._last_markdown: str = ""
        self._last_raw_json: dict[str, Any] = {}
        self._current_payload: dict[str, Any] = self._build_payload()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._bangun_header()
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.grid(row=1, column=0, sticky="nsew")
        self.body.grid_columnconfigure(0, weight=1)
        self.body.grid_rowconfigure(0, weight=1)

        self._tampilkan_state_awal()

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------
    def _bangun_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        buat_label_judul(header, "Analisis AI Seller", size=22).pack(side="left")
        buat_label_muted(
            header,
            "Kirim ringkasan performa toko ke AI untuk mendapatkan rekomendasi stok & strategi mingguan.",
        ).pack(side="left", padx=(14, 0))

    # ------------------------------------------------------------------
    # Payload Builder
    # ------------------------------------------------------------------
    def _build_payload(self) -> dict[str, Any]:
        if self._use_preview_seed.get():
            return json.loads(json.dumps(SEED_PAYLOAD))

        # Bangun payload dari data live BackendBridge
        inventaris = (
            self.bridge.ambil_daftar_inventaris()
            if hasattr(self.bridge, "ambil_daftar_inventaris")
            else []
        )
        terjual_map: dict[str, float] = {}
        inv_srv = getattr(self.bridge, "inventaris_srv", None)
        if inv_srv is not None and hasattr(inv_srv, "barang_terjual"):
            try:
                terjual_map = inv_srv.barang_terjual(hari=7) or {}
            except Exception:
                terjual_map = {}

        kritis = [
            {
                "nama": item.get("nama", "-"),
                "sisa_stok": item.get("stok", 0),
                "rata_rata_harian": max(
                    1,
                    int(float(terjual_map.get(item.get("kode", ""), item.get("terjual", 0)) or 0) // 7) or 1,
                ),
            }
            for item in inventaris
            if item.get("stok", 0) <= self.bridge.batas_stok_kritis
        ]
        omzet = sum(
            int(item.get("harga", 0)) * int(float(terjual_map.get(item.get("kode", ""), item.get("terjual", 0)) or 0))
            for item in inventaris
        )
        if omzet == 0 and hasattr(self.bridge, "ringkasan_pendapatan"):
            try:
                omzet = int(self.bridge.ringkasan_pendapatan().get("total_pendapatan", 0) or 0)
            except Exception:
                pass
        gudang = getattr(self.bridge, "gudang", None)
        nama_toko = (
            getattr(gudang, "nama", None)
            or getattr(gudang, "nama_gudang", None)
            or getattr(gudang, "name", None)
            or "Toko Seller"
        )
        area_toko = (
            getattr(gudang, "address", None)
            or getattr(gudang, "alamat", None)
            or "Surabaya"
        )
        return {
            "toko": {
                "nama": nama_toko,
                "area": area_toko,
                "omzet_7_hari": omzet,
                "status_toko": "Gawat Stok" if kritis else "Stabil",
                "urgensi": "Sangat Tinggi" if len(kritis) >= 2 else ("Tinggi" if kritis else "Normal"),
            },
            "stok_kritis": kritis,
            "total_produk": len(inventaris),
            "profil_pelanggan": None,
        }

    def _clear_body(self):
        for w in self.body.winfo_children():
            w.destroy()

    # ------------------------------------------------------------------
    # STATE 1: Halaman Mulai Analisis (2 Kolom sesuai Wireframe)
    # ------------------------------------------------------------------
    def _tampilkan_state_awal(self):
        self._clear_body()
        self._current_payload = self._build_payload()

        container = ctk.CTkFrame(self.body, fg_color="transparent")
        container.grid(row=0, column=0, sticky="nsew")
        container.grid_columnconfigure(0, weight=3)
        container.grid_columnconfigure(1, weight=2)
        container.grid_rowconfigure(0, weight=1)

        # Kolom Kiri: 2 Blok bertumpuk secara vertikal
        kolom_kiri = ctk.CTkScrollableFrame(container, fg_color="transparent")
        kolom_kiri.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        kolom_kiri.grid_columnconfigure(0, weight=1)

        self._bangun_blok_1_toko(kolom_kiri)
        self._bangun_blok_2_stok_menu(kolom_kiri)

        # Kolom Kanan: 1 Card besar Panel Aksi & Pemicu
        self._bangun_panel_aksi_kanan(container)

    def _bangun_blok_1_toko(self, parent):
        card = buat_card(parent)
        card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        card.grid_columnconfigure(0, weight=1)

        toko = self._current_payload.get("toko", {})
        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=(16, 8))

        buat_label_judul(top, "1. Ringkasan Toko & Periode", size=15).pack(side="left")

        # Badge kelengkapan data
        profil_null = self._current_payload.get("profil_pelanggan") is None
        badge_bg = COLORS["badge_kritis_bg"] if profil_null else COLORS["badge_ok_bg"]
        badge_fg = COLORS["badge_kritis_fg"] if profil_null else COLORS["badge_ok_fg"]
        badge_text = "Data Pelanggan: null" if profil_null else "Data Lengkap"
        ctk.CTkLabel(
            top,
            text=f"  {badge_text}  ",
            fg_color=badge_bg,
            text_color=badge_fg,
            corner_radius=8,
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(side="right")

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(fill="x", padx=18, pady=(4, 16))
        info.grid_columnconfigure((0, 1), weight=1)

        self._info_item(info, 0, 0, "Nama Toko", toko.get("nama", "-"))
        self._info_item(info, 0, 1, "Area & Periode", f"{toko.get('area', '-')} • {toko.get('tanggal_laporan', 'Terbaru')}")
        self._info_item(info, 1, 0, "Omzet 7 Hari", format_rupiah(toko.get("omzet_7_hari", 0)), highlight=COLORS["kpi_blue"])
        self._info_item(
            info,
            1,
            1,
            "Status & Urgensi",
            f"{toko.get('status_toko', '-')} ({toko.get('urgensi', '-')})",
            highlight=COLORS["kpi_red"],
        )

    def _bangun_blok_2_stok_menu(self, parent):
        card = buat_card(parent)
        card.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=(16, 8))
        buat_label_judul(top, "2. Stok Kritis & Performa Menu", size=15).pack(side="left")

        btn_toggle = ctk.CTkButton(
            top,
            text="Sembunyikan JSON" if self._show_payload_json else "Lihat Detail JSON",
            width=130,
            height=28,
            corner_radius=8,
            fg_color=COLORS["bg_main"],
            hover_color=COLORS["card_border"],
            text_color=COLORS["text_dark"],
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._toggle_payload_json,
        )
        btn_toggle.pack(side="right")

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=18, pady=(4, 16))

        stok_kritis = self._current_payload.get("stok_kritis", [])
        ctk.CTkLabel(
            content,
            text=f"Stok Kritis ({len(stok_kritis)} item):",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=COLORS["text_dark"],
        ).pack(anchor="w", pady=(0, 4))

        if not stok_kritis:
            buat_label_muted(content, "• Tidak ada item stok kritis.").pack(anchor="w")
        else:
            for item in stok_kritis:
                teks = (
                    f"• {item.get('nama')} — sisa {item.get('sisa_stok')} "
                    f"(rata-rata {item.get('rata_rata_harian')}/hari)"
                )
                ctk.CTkLabel(
                    content,
                    text=teks,
                    font=ctk.CTkFont(size=12),
                    text_color=COLORS["kpi_red"],
                ).pack(anchor="w", padx=(6, 0))

        performa = self._current_payload.get("performa_menu", {})
        if performa:
            ctk.CTkLabel(
                content,
                text="Sorotan Menu:",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLORS["text_dark"],
            ).pack(anchor="w", pady=(10, 4))

            for star in performa.get("star", []):
                detail = (
                    format_rupiah(star["omzet"])
                    if "omzet" in star
                    else f"margin {star.get('margin_persen', 0)}%"
                )
                ctk.CTkLabel(
                    content,
                    text=f"★ {star.get('nama')} ({detail})",
                    font=ctk.CTkFont(size=12),
                    text_color=COLORS["btn_green"],
                ).pack(anchor="w", padx=(6, 0))

            for slow in performa.get("slow_moving", []):
                ctk.CTkLabel(
                    content,
                    text=(
                        f"• Slow-moving: {slow.get('nama')} "
                        f"({slow.get('penjualan_7_hari', 0)} terjual, {slow.get('sisa_stok', 0)} stok, "
                        f"modal terkunci {format_rupiah(slow.get('modal_terkunci', 0))})"
                    ),
                    font=ctk.CTkFont(size=12),
                    text_color=COLORS["text_muted"],
                ).pack(anchor="w", padx=(6, 0))

        if self._show_payload_json:
            tb = ctk.CTkTextbox(
                content,
                height=160,
                font=ctk.CTkFont(family="Consolas", size=11),
                fg_color=COLORS["bg_main"],
                text_color=COLORS["text_dark"],
                corner_radius=8,
            )
            tb.pack(fill="x", pady=(12, 0))
            tb.insert("1.0", json.dumps(self._current_payload, indent=2, ensure_ascii=False))
            tb.configure(state="disabled")

    def _bangun_panel_aksi_kanan(self, parent):
        card = buat_card(parent)
        card.grid(row=0, column=1, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        buat_label_judul(top, "Panel Aksi AI", size=17).pack(anchor="w")
        buat_label_muted(top, "Kirim payload toko ke workflow AI & dapatkan laporan.").pack(anchor="w", pady=(2, 0))

        mid = ctk.CTkFrame(card, fg_color="transparent")
        mid.grid(row=1, column=0, sticky="nsew", padx=20, pady=8)

        # Status koneksi endpoint
        webhook_ok = is_webhook_configured()
        mode_text = "Mode Preview (Data Uji)" if self._use_preview_seed.get() else (
            "Endpoint n8n Terhubung" if webhook_ok else "Endpoint n8n Belum Diatur"
        )
        status_color = COLORS["kpi_blue"] if self._use_preview_seed.get() else (
            COLORS["btn_green"] if webhook_ok else COLORS["kpi_red"]
        )

        status_box = ctk.CTkFrame(mid, fg_color=COLORS["bg_main"], corner_radius=10)
        status_box.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(
            status_box,
            text=f"Status: {mode_text}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=status_color,
        ).pack(anchor="w", padx=12, pady=(10, 2))
        ctk.CTkLabel(
            status_box,
            text="Estimasi proses: ± 10–30 detik",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", padx=12, pady=(0, 10))

        # Switch Mode Preview
        switch = ctk.CTkSwitch(
            mid,
            text="Gunakan Data Uji (Warung Makan & Pedas Nusantara)",
            variable=self._use_preview_seed,
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_dark"],
            command=self._tampilkan_state_awal,
        )
        switch.pack(anchor="w", pady=(4, 12))

        # Loading indicator
        self.loading_frame = ctk.CTkFrame(mid, fg_color="transparent")
        self.progress_bar = ctk.CTkProgressBar(self.loading_frame, mode="indeterminate")
        self.lbl_loading = buat_label_muted(self.loading_frame, "Sedang menganalisis data toko...")

        # Error box
        self.error_frame = ctk.CTkFrame(mid, fg_color=COLORS["badge_kritis_bg"], corner_radius=10)
        self.lbl_error = ctk.CTkLabel(
            self.error_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["badge_kritis_fg"],
            wraplength=280,
            justify="left",
        )
        self.lbl_error.pack(anchor="w", padx=12, pady=(10, 6))
        ctk.CTkButton(
            self.error_frame,
            text="Coba Lagi",
            height=30,
            width=100,
            fg_color=COLORS["btn_red"],
            hover_color=COLORS["btn_red_hover"],
            command=self._mulai_analisis,
        ).pack(anchor="w", padx=12, pady=(0, 10))

        if self._error_msg:
            self.lbl_error.configure(text=self._error_msg)
            self.error_frame.pack(fill="x", pady=(4, 8))

        # Tombol CTA Utama Kuning/Aksen di bagian bawah
        bottom = ctk.CTkFrame(card, fg_color="transparent")
        bottom.grid(row=2, column=0, sticky="ew", padx=20, pady=(8, 20))
        self.btn_mulai = ctk.CTkButton(
            bottom,
            text="Mulai Analisis AI",
            height=48,
            corner_radius=10,
            fg_color="#F59E0B",
            hover_color="#D97706",
            text_color="#0F294A",
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self._mulai_analisis,
        )
        self.btn_mulai.pack(fill="x")

    def _info_item(self, parent, row: int, col: int, label: str, value: str, highlight: str | None = None):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=col, sticky="w", pady=4, padx=(0, 10))
        buat_label_muted(frame, label, size=11).pack(anchor="w")
        ctk.CTkLabel(
            frame,
            text=value,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=highlight or COLORS["text_dark"],
        ).pack(anchor="w")

    def _toggle_payload_json(self):
        self._show_payload_json = not self._show_payload_json
        self._tampilkan_state_awal()

    # ------------------------------------------------------------------
    # Eksekusi Request AI (Async Thread)
    # ------------------------------------------------------------------
    def _mulai_analisis(self):
        if self._is_loading:
            return
        self._is_loading = True
        self._error_msg = None
        self.error_frame.pack_forget()
        self.btn_mulai.configure(state="disabled", text="Menganalisis...")
        self.loading_frame.pack(fill="x", pady=(6, 8))
        self.progress_bar.pack(fill="x", pady=(0, 4))
        self.progress_bar.start()
        self.lbl_loading.pack(anchor="w")

        payload = self._current_payload
        use_mock = self._use_preview_seed.get()

        def worker():
            try:
                md, raw = kirim_analisis_ai(payload, use_mock=use_mock)
                self.after(0, lambda: self._on_analisis_sukses(md, raw))
            except Exception as exc:
                err_text = str(exc)
                self.after(0, lambda: self._on_analisis_gagal(err_text))

        threading.Thread(target=worker, daemon=True).start()

    def _on_analisis_sukses(self, markdown_text: str, raw_json: dict[str, Any]):
        self._is_loading = False
        self._last_markdown = markdown_text
        self._last_raw_json = raw_json
        self._tampilkan_hasil_analisis()

    def _on_analisis_gagal(self, err_text: str):
        self._is_loading = False
        self._error_msg = f"Gagal memproses analisis AI: {err_text}"
        self.progress_bar.stop()
        self.loading_frame.pack_forget()
        self.btn_mulai.configure(state="normal", text="Mulai Analisis AI")
        self.lbl_error.configure(text=self._error_msg)
        self.error_frame.pack(fill="x", pady=(4, 8))

    # ------------------------------------------------------------------
    # STATE 2: Tampilan Hasil Analisa
    # ------------------------------------------------------------------
    def _tampilkan_hasil_analisis(self):
        self._clear_body()

        container = ctk.CTkFrame(self.body, fg_color="transparent")
        container.grid(row=0, column=0, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(2, weight=1)

        # 1. KPI / Alert Strip
        toko = self._current_payload.get("toko", {})
        strip = buat_card(container)
        strip.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        strip_inner = ctk.CTkFrame(strip, fg_color="transparent")
        strip_inner.pack(fill="x", padx=16, pady=12)

        ctk.CTkLabel(
            strip_inner,
            text=f"Omzet 7 Hari: {format_rupiah(toko.get('omzet_7_hari', 0))}",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["kpi_blue"],
        ).pack(side="left", padx=(0, 16))

        ctk.CTkLabel(
            strip_inner,
            text=f"  Status: {toko.get('status_toko', '-')}  ",
            fg_color=COLORS["badge_kritis_bg"],
            text_color=COLORS["badge_kritis_fg"],
            corner_radius=8,
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(
            strip_inner,
            text=f"  Urgensi: {toko.get('urgensi', '-')}  ",
            fg_color="#FEF3C7",
            text_color="#B45309",
            corner_radius=8,
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(side="left")

        # 2. Action Bar
        actions = ctk.CTkFrame(container, fg_color="transparent")
        actions.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        buat_tombol_primer(
            actions, "Analisis Ulang", command=self._tampilkan_state_awal, width=130
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions,
            text="Salin Laporan",
            height=36,
            corner_radius=8,
            fg_color=COLORS["card_bg"],
            hover_color=COLORS["card_border"],
            border_width=1,
            border_color=COLORS["card_border"],
            text_color=COLORS["text_dark"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._salin_laporan,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            actions,
            text="Export TXT",
            height=36,
            corner_radius=8,
            fg_color=COLORS["card_bg"],
            hover_color=COLORS["card_border"],
            border_width=1,
            border_color=COLORS["card_border"],
            text_color=COLORS["text_dark"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._export_txt,
        ).pack(side="left")

        ctk.CTkButton(
            actions,
            text="Sembunyikan Raw JSON" if self._show_raw_json else "Lihat Raw JSON",
            height=36,
            corner_radius=8,
            fg_color=COLORS["bg_main"],
            hover_color=COLORS["card_border"],
            text_color=COLORS["text_muted"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._toggle_raw_json,
        ).pack(side="right")

        # 3. Markdown Report Card (+ optional Raw JSON)
        report_card = buat_card(container)
        report_card.grid(row=2, column=0, sticky="nsew")
        report_card.grid_columnconfigure(0, weight=1)
        report_card.grid_rowconfigure(0, weight=1)

        textbox = ctk.CTkTextbox(
            report_card,
            fg_color="transparent",
            text_color=COLORS["text_dark"],
            font=ctk.CTkFont(size=13),
            wrap="word",
        )
        textbox.grid(row=0, column=0, sticky="nsew", padx=14, pady=14)
        self._render_markdown(textbox, self._last_markdown)

        if self._show_raw_json:
            raw_box = ctk.CTkTextbox(
                container,
                height=140,
                font=ctk.CTkFont(family="Consolas", size=11),
                fg_color=COLORS["card_bg"],
                text_color=COLORS["text_dark"],
                border_width=1,
                border_color=COLORS["card_border"],
                corner_radius=10,
            )
            raw_box.grid(row=3, column=0, sticky="ew", pady=(10, 0))
            raw_box.insert("1.0", json.dumps(self._last_raw_json, indent=2, ensure_ascii=False))
            raw_box.configure(state="disabled")

    def _toggle_raw_json(self):
        self._show_raw_json = not self._show_raw_json
        self._tampilkan_hasil_analisis()

    def _salin_laporan(self):
        self.clipboard_clear()
        self.clipboard_append(self._last_markdown)
        messagebox.showinfo("Disalin", "Laporan analisis AI berhasil disalin ke clipboard.")

    def _export_txt(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")],
            initialfile="laporan_analisis_ai.txt",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._last_markdown)
            messagebox.showinfo("Berhasil", f"Laporan disimpan ke:\n{path}")

    # ------------------------------------------------------------------
    # Safe Markdown Renderer (Tkinter Text Tags - XSS-free)
    # ------------------------------------------------------------------
    def _render_markdown(self, textbox: ctk.CTkTextbox, md: str):
        tw = textbox._textbox
        tw.tag_configure("h1", font=("Segoe UI", 17, "bold"), foreground=COLORS["header_navy"], spacing1=10, spacing3=6)
        tw.tag_configure("h2", font=("Segoe UI", 15, "bold"), foreground=COLORS["header_navy"], spacing1=8, spacing3=4)
        tw.tag_configure("h3", font=("Segoe UI", 14, "bold"), foreground=COLORS["btn_blue"], spacing1=8, spacing3=4)
        tw.tag_configure("bold", font=("Segoe UI", 13, "bold"), foreground=COLORS["text_dark"])
        tw.tag_configure("italic", font=("Segoe UI", 13, "italic"), foreground=COLORS["text_muted"])
        tw.tag_configure("code", font=("Consolas", 12), background="#E2E8F0", foreground="#B91C1C")
        tw.tag_configure("highlight_danger", font=("Segoe UI", 13, "bold"), foreground=COLORS["kpi_red"])
        tw.tag_configure("highlight_warn", font=("Segoe UI", 13, "bold"), foreground="#B45309")
        tw.tag_configure("highlight_money", font=("Segoe UI", 13, "bold"), foreground=COLORS["btn_green"])

        danger_terms = ("Gawat Stok", "Sangat Tinggi", "Solid namun Berisiko")
        token_pattern = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")

        for line in md.splitlines():
            stripped = line.strip()
            if stripped.startswith("### "):
                tw.insert("end", stripped[4:] + "\n", "h3")
            elif stripped.startswith("## "):
                tw.insert("end", stripped[3:] + "\n", "h2")
            elif stripped.startswith("# "):
                tw.insert("end", stripped[2:] + "\n", "h1")
            else:
                if stripped.startswith(("- ", "* ")):
                    tw.insert("end", "  •  ")
                    content = stripped[2:]
                else:
                    content = line

                pos = 0
                for match in token_pattern.finditer(content):
                    if match.start() > pos:
                        tw.insert("end", content[pos:match.start()])
                    tok = match.group(0)
                    if tok.startswith("**") and tok.endswith("**"):
                        inner = tok[2:-2]
                        tag = "bold"
                        if any(t in inner for t in danger_terms):
                            tag = "highlight_danger"
                        elif inner.startswith("Rp") or "%" in inner:
                            tag = "highlight_money"
                        tw.insert("end", inner, tag)
                    elif tok.startswith("*") and tok.endswith("*"):
                        tw.insert("end", tok[1:-1], "italic")
                    elif tok.startswith("`") and tok.endswith("`"):
                        tw.insert("end", f" {tok[1:-1]} ", "code")
                    pos = match.end()

                if pos < len(content):
                    tw.insert("end", content[pos:])
                tw.insert("end", "\n")

        textbox.configure(state="disabled")

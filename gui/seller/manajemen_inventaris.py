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
    buat_tombol_sukses,
)
from gui.seller.bridge import BackendBridge


class HalamanManajemenInventaris(ctk.CTkFrame):

    def __init__(self, master, bridge: BackendBridge, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.bridge = bridge

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._bangun_header()
        self._bangun_tabel()
        self._bangun_form_tambah()
        self.refresh()

    def _bangun_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        buat_label_judul(header, " Manajemen Inventaris").pack(side="left")
        buat_label_muted(
            header, "Kelola stok bahan mentah & bahan jadi, tambah barang, update stok."
        ).pack(side="left", padx=(16, 0))
        buat_tombol_primer(header, " Refresh", command=self.refresh, width=100).pack(side="right")

    def _bangun_tabel(self):
        card = buat_card(self)
        card.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        # Header kolom
        hdr = ctk.CTkFrame(card, fg_color=COLORS["header_navy"], corner_radius=0, height=36)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.grid_propagate(False)
        kolom = [
            ("Kode", 70), ("Nama", 160), ("Jenis", 100),
            ("Stok", 60), ("Harga", 100), ("Kadaluarsa", 100), ("Aksi", 140),
        ]
        for i, (teks, lebar) in enumerate(kolom):
            ctk.CTkLabel(
                hdr, text=teks, width=lebar,
                font=ctk.CTkFont(size=12, weight="bold"), text_color="white"
            ).pack(side="left", padx=6, pady=6)

        self.scroll = ctk.CTkScrollableFrame(card, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=4, pady=4)
        self.scroll.grid_columnconfigure(0, weight=1)

    def _bangun_form_tambah(self):
        card = buat_card(self)
        card.grid(row=2, column=0, sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        buat_label_judul(card, "Tambah Barang Baru", size=15).grid(
            row=0, column=0, sticky="w", padx=16, pady=(12, 6)
        )

        form = ctk.CTkFrame(card, fg_color="transparent")
        form.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 12))
        for i in range(8):
            form.grid_columnconfigure(i, weight=1)

        labels = ["Kode", "Nama", "Harga", "Stok", "Jenis", "Kadaluarsa", "Satuan"]
        self.entries: dict[str, ctk.CTkEntry | ctk.CTkOptionMenu] = {}

        for i, lab in enumerate(labels):
            ctk.CTkLabel(
                form, text=lab, font=ctk.CTkFont(size=11, weight="bold"),
                text_color=COLORS["text_dark"]
            ).grid(row=0, column=i, sticky="w", padx=4)

        self.entries["kode"] = ctk.CTkEntry(form, placeholder_text="PR006")
        self.entries["kode"].grid(row=1, column=0, sticky="ew", padx=4, pady=4)

        self.entries["nama"] = ctk.CTkEntry(form, placeholder_text="Nama barang")
        self.entries["nama"].grid(row=1, column=1, sticky="ew", padx=4, pady=4)

        self.entries["harga"] = ctk.CTkEntry(form, placeholder_text="12000")
        self.entries["harga"].grid(row=1, column=2, sticky="ew", padx=4, pady=4)

        self.entries["stok"] = ctk.CTkEntry(form, placeholder_text="50")
        self.entries["stok"].grid(row=1, column=3, sticky="ew", padx=4, pady=4)

        self.entries["jenis"] = ctk.CTkOptionMenu(
            form, values=["Bahan Mentah", "Bahan Jadi"],
            fg_color=COLORS["btn_blue"], button_color=COLORS["btn_blue_hover"]
        )
        self.entries["jenis"].grid(row=1, column=4, sticky="ew", padx=4, pady=4)

        self.entries["kadaluarsa"] = ctk.CTkEntry(form, placeholder_text="2026-12-31")
        self.entries["kadaluarsa"].grid(row=1, column=5, sticky="ew", padx=4, pady=4)

        self.entries["satuan"] = ctk.CTkOptionMenu(
            form, values=["kg", "gram", "liter", "pcs", "pack"],
            fg_color=COLORS["btn_blue"], button_color=COLORS["btn_blue_hover"]
        )
        self.entries["satuan"].grid(row=1, column=6, sticky="ew", padx=4, pady=4)

        buat_tombol_sukses(form, "➕  Simpan", command=self._simpan_barang, width=100).grid(
            row=1, column=7, sticky="ew", padx=4, pady=4
        )

    def refresh(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        daftar = self.bridge.ambil_daftar_inventaris()
        batas = self.bridge.batas_stok_kritis

        for item in daftar:
            row = ctk.CTkFrame(self.scroll, fg_color=COLORS["bg_main"], corner_radius=6)
            row.pack(fill="x", pady=2, padx=2)

            is_kritis = int(item["stok"]) <= batas
            badge_bg = COLORS["badge_mentah_bg"] if "Mentah" in item["jenis"] else COLORS["badge_jadi_bg"]
            badge_fg = COLORS["badge_mentah_fg"] if "Mentah" in item["jenis"] else COLORS["badge_jadi_fg"]

            ctk.CTkLabel(row, text=item["kode"], width=70, font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=COLORS["text_dark"]).pack(side="left", padx=6, pady=6)
            ctk.CTkLabel(row, text=item["nama"], width=160, font=ctk.CTkFont(size=12),
                         text_color=COLORS["text_dark"], anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(
                row, text=item["jenis"].replace("Bahan ", ""), width=90,
                fg_color=badge_bg, text_color=badge_fg, corner_radius=6,
                font=ctk.CTkFont(size=11, weight="bold")
            ).pack(side="left", padx=4)

            stok_color = COLORS["kpi_red"] if is_kritis else COLORS["text_dark"]
            ctk.CTkLabel(row, text=str(item["stok"]), width=60, font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=stok_color).pack(side="left", padx=4)
            ctk.CTkLabel(row, text=format_rupiah(item["harga"]), width=100, font=ctk.CTkFont(size=12),
                         text_color=COLORS["text_dark"]).pack(side="left", padx=4)
            ctk.CTkLabel(row, text=str(item.get("kadaluarsa", "-")), width=100, font=ctk.CTkFont(size=12),
                         text_color=COLORS["text_muted"]).pack(side="left", padx=4)

            aksi = ctk.CTkFrame(row, fg_color="transparent")
            aksi.pack(side="left", padx=4)
            ctk.CTkButton(
                aksi, text="+Stok", width=55, height=26,
                fg_color=COLORS["btn_green"], hover_color=COLORS["btn_green_hover"],
                font=ctk.CTkFont(size=11),
                command=lambda k=item["kode"]: self._tambah_stok_dialog(k)
            ).pack(side="left", padx=2)
            ctk.CTkButton(
                aksi, text="Edit", width=50, height=26,
                fg_color=COLORS["btn_blue"], hover_color=COLORS["btn_blue_hover"],
                font=ctk.CTkFont(size=11),
                command=lambda it=item: self._edit_barang_dialog(it)
            ).pack(side="left", padx=2)

    def _edit_barang_dialog(self, item: dict):
        """Dialog edit nama, harga, stok, kadaluarsa."""
        win = ctk.CTkToplevel(self)
        win.title(f"Edit {item['kode']}")
        win.geometry("360x320")
        win.grab_set()

        frm = ctk.CTkFrame(win, fg_color="transparent")
        frm.pack(fill="both", expand=True, padx=16, pady=16)

        fields = {}
        for label, key, val in [
            ("Nama", "nama", item.get("nama", "")),
            ("Harga", "harga", str(item.get("harga", ""))),
            ("Stok", "stok", str(item.get("stok", ""))),
            ("Kadaluarsa (YYYY-MM-DD)", "kadaluarsa", str(item.get("kadaluarsa", ""))),
        ]:
            ctk.CTkLabel(frm, text=label, font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w")
            e = ctk.CTkEntry(frm)
            e.insert(0, val)
            e.pack(fill="x", pady=(2, 8))
            fields[key] = e

        def simpan():
            try:
                harga = float(fields["harga"].get().strip())
                stok = int(fields["stok"].get().strip())
            except ValueError:
                messagebox.showerror("Error", "Harga/stok tidak valid.")
                return
            ok, pesan = self.bridge.edit_barang(
                kode=item["kode"],
                nama=fields["nama"].get().strip(),
                harga=harga,
                stok=stok,
                tanggal_kadaluarsa=fields["kadaluarsa"].get().strip(),
            )
            if ok:
                messagebox.showinfo("Berhasil", pesan)
                win.destroy()
                self.refresh()
            else:
                messagebox.showerror("Gagal", pesan)

        ctk.CTkButton(frm, text="Simpan Perubahan", fg_color=COLORS["btn_blue"], command=simpan).pack(fill="x", pady=8)

    def _simpan_barang(self):
        try:
            kode = self.entries["kode"].get().strip()
            nama = self.entries["nama"].get().strip()
            harga = float(self.entries["harga"].get().strip())
            stok = int(self.entries["stok"].get().strip())
            jenis = self.entries["jenis"].get()
            kadaluarsa = self.entries["kadaluarsa"].get().strip()
            satuan = self.entries["satuan"].get()
        except ValueError:
            messagebox.showerror("Error", "Harga & Stok harus angka yang valid.")
            return

        ok, pesan = self.bridge.tambah_barang(
            kode=kode, nama=nama, harga=harga, stok=stok,
            jenis=jenis, tanggal_kadaluarsa=kadaluarsa, satuan=satuan,
        )
        if ok:
            messagebox.showinfo("Berhasil", pesan)
            for key in ("kode", "nama", "harga", "stok", "kadaluarsa"):
                self.entries[key].delete(0, "end")
            self.refresh()
        else:
            messagebox.showerror("Gagal", pesan)

    def _tambah_stok_dialog(self, kode: str):
        dialog = ctk.CTkInputDialog(text=f"Jumlah stok tambahan untuk {kode}:", title="Tambah Stok")
        nilai = dialog.get_input()
        if nilai is None:
            return
        try:
            jumlah = int(nilai)
        except ValueError:
            messagebox.showerror("Error", "Jumlah harus angka bulat.")
            return
        ok, pesan = self.bridge.update_stok(kode, jumlah, mode="tambah")
        if ok:
            messagebox.showinfo("Berhasil", pesan)
            self.refresh()
        else:
            messagebox.showerror("Gagal", pesan)

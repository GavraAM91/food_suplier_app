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
    buat_tombol_bahaya,
)
from gui.seller.bridge import BackendBridge


class HalamanPemesanan(ctk.CTkFrame):
    def __init__(self, master, bridge: BackendBridge, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.bridge = bridge
        self.keranjang: list[dict] = []  # {kode, nama, harga, jumlah, subtotal}

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._bangun_header()
        self._bangun_panel_kiri()
        self._bangun_panel_kanan()
        self._muat_daftar_barang()

    def _bangun_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        buat_label_judul(header, "🛒  Pemesanan Multi-Item").pack(side="left")
        buat_label_muted(
            header,
            "Pilih barang, atur jumlah, total dihitung otomatis, stok divalidasi & diperbarui.",
        ).pack(side="left", padx=(16, 0))

    def _bangun_panel_kiri(self):
        kiri = buat_card(self)
        kiri.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        kiri.grid_columnconfigure(0, weight=1)
        kiri.grid_rowconfigure(2, weight=1)

        buat_label_judul(kiri, "Daftar Barang", size=16).grid(
            row=0, column=0, sticky="w", padx=16, pady=(16, 4)
        )
        buat_label_muted(kiri, "Pilih barang lalu masukkan jumlah").grid(
            row=1, column=0, sticky="w", padx=16, pady=(0, 8)
        )

        # Scroll daftar barang
        self.frame_barang = ctk.CTkScrollableFrame(
            kiri, fg_color="transparent", height=280
        )
        self.frame_barang.grid(row=2, column=0, sticky="nsew", padx=12, pady=4)
        self.frame_barang.grid_columnconfigure(0, weight=1)

        # Form input jumlah
        form = ctk.CTkFrame(kiri, fg_color="transparent")
        form.grid(row=3, column=0, sticky="ew", padx=16, pady=12)
        form.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form, text="Jumlah", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=COLORS["text_dark"]).grid(row=0, column=0, sticky="w")
        self.entry_jumlah = ctk.CTkEntry(form, width=100, placeholder_text="1")
        self.entry_jumlah.grid(row=0, column=1, sticky="w", padx=(8, 0))
        self.entry_jumlah.insert(0, "1")

        self.lbl_barang_terpilih = ctk.CTkLabel(
            form, text="Belum ada barang dipilih",
            font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]
        )
        self.lbl_barang_terpilih.grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))

        buat_tombol_primer(
            form, " Tambah ke Keranjang", command=self._tambah_ke_keranjang, width=200
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))

        self._barang_terpilih: dict | None = None

    def _bangun_panel_kanan(self):
        kanan = buat_card(self)
        kanan.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        kanan.grid_columnconfigure(0, weight=1)
        kanan.grid_rowconfigure(2, weight=1)

        buat_label_judul(kanan, "Keranjang & Checkout", size=16).grid(
            row=0, column=0, sticky="w", padx=16, pady=(16, 4)
        )

        # Form customer
        form_c = ctk.CTkFrame(kanan, fg_color="transparent")
        form_c.grid(row=1, column=0, sticky="ew", padx=16, pady=8)
        form_c.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form_c, text="Nama Customer", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=COLORS["text_dark"]).grid(row=0, column=0, sticky="w")
        self.entry_nama = ctk.CTkEntry(form_c, placeholder_text="Nama pelanggan")
        self.entry_nama.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=2)

        ctk.CTkLabel(form_c, text="Alamat", font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=COLORS["text_dark"]).grid(row=1, column=0, sticky="w")
        self.entry_alamat = ctk.CTkEntry(form_c, placeholder_text="Alamat pengiriman")
        self.entry_alamat.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=2)

        # List keranjang
        self.frame_keranjang = ctk.CTkScrollableFrame(
            kanan, fg_color="transparent", height=200
        )
        self.frame_keranjang.grid(row=2, column=0, sticky="nsew", padx=12, pady=4)
        self.frame_keranjang.grid_columnconfigure(0, weight=1)

        # Total & tombol
        bawah = ctk.CTkFrame(kanan, fg_color="transparent")
        bawah.grid(row=3, column=0, sticky="ew", padx=16, pady=12)
        bawah.grid_columnconfigure(0, weight=1)

        self.lbl_total = ctk.CTkLabel(
            bawah, text="Total: Rp0",
            font=ctk.CTkFont(size=20, weight="bold"), text_color=COLORS["kpi_blue"]
        )
        self.lbl_total.grid(row=0, column=0, sticky="w")

        self.lbl_saldo = ctk.CTkLabel(
            bawah,
            text=f"Saldo Customer: {format_rupiah(self.bridge.user_aktif.get('saldo_customer', 0))}",
            font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]
        )
        self.lbl_saldo.grid(row=1, column=0, sticky="w", pady=(2, 8))

        btn_row = ctk.CTkFrame(bawah, fg_color="transparent")
        btn_row.grid(row=2, column=0, sticky="ew")
        buat_tombol_sukses(btn_row, " Proses Pesanan", command=self._proses_pesanan, width=160).pack(side="left")
        buat_tombol_bahaya(btn_row, " Kosongkan", command=self._kosongkan_keranjang, width=120).pack(side="left", padx=(8, 0))

    def _muat_daftar_barang(self):
        for w in self.frame_barang.winfo_children():
            w.destroy()

        daftar = self.bridge.ambil_daftar_inventaris()
        for item in daftar:
            row = ctk.CTkFrame(self.frame_barang, fg_color=COLORS["bg_main"], corner_radius=8)
            row.grid(sticky="ew", pady=3, padx=2)
            row.grid_columnconfigure(1, weight=1)

            badge_bg = COLORS["badge_mentah_bg"] if "Mentah" in item["jenis"] else COLORS["badge_jadi_bg"]
            badge_fg = COLORS["badge_mentah_fg"] if "Mentah" in item["jenis"] else COLORS["badge_jadi_fg"]

            ctk.CTkLabel(
                row, text=item["kode"], width=50,
                font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_dark"]
            ).grid(row=0, column=0, padx=(8, 4), pady=8)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.grid(row=0, column=1, sticky="w")
            ctk.CTkLabel(
                info, text=item["nama"],
                font=ctk.CTkFont(size=13, weight="bold"), text_color=COLORS["text_dark"]
            ).pack(anchor="w")
            ctk.CTkLabel(
                info,
                text=f"{format_rupiah(item['harga'])}  ·  Stok: {item['stok']}",
                font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]
            ).pack(anchor="w")

            ctk.CTkLabel(
                row, text=item["jenis"].replace("Bahan ", ""),
                fg_color=badge_bg, text_color=badge_fg,
                corner_radius=6, font=ctk.CTkFont(size=10, weight="bold"),
                width=60, height=22
            ).grid(row=0, column=2, padx=4)

            ctk.CTkButton(
                row, text="Pilih", width=60, height=28,
                fg_color=COLORS["btn_blue"], hover_color=COLORS["btn_blue_hover"],
                font=ctk.CTkFont(size=12),
                command=lambda it=item: self._pilih_barang(it)
            ).grid(row=0, column=3, padx=(4, 8), pady=8)

    def _pilih_barang(self, item: dict):
        self._barang_terpilih = item
        self.lbl_barang_terpilih.configure(
            text=f"Terpilih: {item['kode']} — {item['nama']} (stok {item['stok']})",
            text_color=COLORS["text_dark"]
        )

    def _tambah_ke_keranjang(self):
        if not self._barang_terpilih:
            messagebox.showwarning("Peringatan", "Pilih barang terlebih dahulu.")
            return
        try:
            jumlah = int(self.entry_jumlah.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Jumlah harus angka bulat.")
            return
        if jumlah <= 0:
            messagebox.showerror("Error", "Jumlah harus lebih dari 0.")
            return

        item = self._barang_terpilih
        # Cek stok vs yang sudah di keranjang
        sudah = sum(k["jumlah"] for k in self.keranjang if k["kode"] == item["kode"])
        if sudah + jumlah > item["stok"]:
            messagebox.showerror(
                "Stok tidak cukup",
                f"Stok '{item['nama']}' hanya {item['stok']}. "
                f"Di keranjang sudah {sudah}, diminta tambahan {jumlah}."
            )
            return

        # Gabung jika kode sama
        for k in self.keranjang:
            if k["kode"] == item["kode"]:
                k["jumlah"] += jumlah
                k["subtotal"] = k["harga"] * k["jumlah"]
                self._render_keranjang()
                return

        self.keranjang.append({
            "kode": item["kode"],
            "nama": item["nama"],
            "harga": item["harga"],
            "jumlah": jumlah,
            "subtotal": item["harga"] * jumlah,
        })
        self._render_keranjang()

    def _render_keranjang(self):
        for w in self.frame_keranjang.winfo_children():
            w.destroy()

        total = 0.0
        for idx, k in enumerate(self.keranjang):
            total += k["subtotal"]
            row = ctk.CTkFrame(self.frame_keranjang, fg_color=COLORS["bg_main"], corner_radius=6)
            row.grid(sticky="ew", pady=2)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row, text=f"{k['nama']} × {k['jumlah']}",
                font=ctk.CTkFont(size=12), text_color=COLORS["text_dark"]
            ).grid(row=0, column=0, padx=8, pady=6, sticky="w")
            ctk.CTkLabel(
                row, text=format_rupiah(k["subtotal"]),
                font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_dark"]
            ).grid(row=0, column=1, padx=4, sticky="e")
            ctk.CTkButton(
                row, text="✕", width=28, height=28,
                fg_color=COLORS["btn_red"], hover_color=COLORS["btn_red_hover"],
                command=lambda i=idx: self._hapus_item(i)
            ).grid(row=0, column=2, padx=6)

        self.lbl_total.configure(text=f"Total: {format_rupiah(total)}")

    def _hapus_item(self, index: int):
        if 0 <= index < len(self.keranjang):
            self.keranjang.pop(index)
            self._render_keranjang()

    def _kosongkan_keranjang(self):
        self.keranjang.clear()
        self._render_keranjang()

    def _proses_pesanan(self):
        nama = self.entry_nama.get().strip()
        alamat = self.entry_alamat.get().strip()
        if not self.keranjang:
            messagebox.showwarning("Peringatan", "Keranjang masih kosong.")
            return

        berhasil, pesan, bukti = self.bridge.proses_pesanan_multi_item(
            nama_customer=nama,
            alamat=alamat,
            items=[{"kode": k["kode"], "nama": k["nama"], "harga": k["harga"], "jumlah": k["jumlah"]}
                   for k in self.keranjang],
        )

        if berhasil and bukti:
            # Tampilkan bukti transaksi
            baris = [
                f"ID Pesanan : {bukti['id_pesanan']}",
                f"Tanggal    : {bukti['tanggal']}",
                f"Customer   : {bukti['customer']}",
                f"Alamat     : {bukti['alamat']}",
                "-" * 40,
            ]
            for it in bukti["items"]:
                baris.append(
                    f"  {it['nama']} × {it['jumlah']} = {format_rupiah(it['subtotal'])}"
                )
            baris += [
                "-" * 40,
                f"TOTAL      : {format_rupiah(bukti['total'])}",
                f"Sisa Saldo : {format_rupiah(bukti['sisa_saldo'])}",
                "",
                pesan,
            ]
            messagebox.showinfo("Bukti Transaksi", "\n".join(baris))
            self._kosongkan_keranjang()
            self.lbl_saldo.configure(
                text=f"Saldo Customer: {format_rupiah(self.bridge.user_aktif.get('saldo_customer', 0))}"
            )
            self._muat_daftar_barang()  # refresh stok
        else:
            messagebox.showerror("Gagal Memproses", pesan)

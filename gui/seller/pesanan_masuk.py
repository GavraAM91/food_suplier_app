"""
Pesanan masuk dari customer.
Seller bisa: Acc manual, Kirim pesanan, pantau yang sedang dalam perjalanan (auto-refresh).
"""

from __future__ import annotations

import customtkinter as ctk
import tkinter.messagebox as messagebox

from gui.order_store import status_label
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


class HalamanPesananMasuk(ctk.CTkFrame):
    REFRESH_MS = 3000

    def __init__(self, master, bridge: BackendBridge, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.bridge = bridge
        self._job = None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        buat_label_judul(header, "Pesanan Masuk").pack(side="left")
        buat_label_muted(header, "Acc · Pesanan di Antar · Realtime").pack(side="left", padx=12)
        buat_tombol_primer(header, "Refresh", command=self.refresh, width=100).pack(side="right")

        tabs = ctk.CTkFrame(self, fg_color="transparent")
        tabs.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self.filter_var = ctk.StringVar(value="all")
        for key, label in [
            ("all", "Semua"),
            ("pending", "Menunggu Acc"),
            ("accepted", "Sedang di Proses"),
            ("shipped", "Sedang di Antar"),
            ("completed", "Paket Diterima"),
        ]:
            ctk.CTkRadioButton(
                tabs,
                text=label,
                variable=self.filter_var,
                value=key,
                command=self.refresh,
            ).pack(side="left", padx=8)

        card = buat_card(self)
        card.grid(row=2, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(0, weight=1)

        self.scroll = ctk.CTkScrollableFrame(card, fg_color="transparent")
        self.scroll.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.scroll.grid_columnconfigure(0, weight=1)

        self.bind("<Destroy>", self._on_destroy)
        self.refresh()
        self._schedule()

    def _on_destroy(self, _event=None):
        if self._job:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None

    def _schedule(self):
        if not self.winfo_exists():
            return
        self._job = self.after(self.REFRESH_MS, self._tick)

    def _tick(self):
        if not self.winfo_exists():
            return
        self.refresh()
        self._schedule()

    def refresh(self):
        if not self.winfo_exists():
            return
        for w in self.scroll.winfo_children():
            w.destroy()

        data = self.bridge.ambil_pesanan_masuk()
        f = self.filter_var.get()
        if f != "all":
            data = [r for r in data if str(r.get("status", "pending")).lower() in self._status_group(f)]

        if not data:
            ctk.CTkLabel(
                self.scroll,
                text="Belum ada pesanan di filter ini.",
                font=ctk.CTkFont(size=13),
                text_color=COLORS["text_muted"],
            ).pack(pady=30)
            return

        for row in data:
            self._render_row(row)

    def _status_group(self, key: str) -> set[str]:
        if key == "pending":
            return {"pending", "paid", "processing"}
        if key == "accepted":
            return {"accepted"}
        if key == "shipped":
            return {"shipped"}
        if key == "completed":
            return {"completed", "rejected"}
        return set()

    def _render_row(self, row: dict):
        box = ctk.CTkFrame(self.scroll, fg_color=COLORS["bg_main"], corner_radius=10)
        box.pack(fill="x", pady=4)

        oid = str(row.get("order_id") or row.get("order_code") or "-")
        ocode = row.get("order_code") or oid
        tgl = row.get("ordered_at") or row.get("updated_at") or "-"
        cust = row.get("customer_id") or row.get("nama_customer") or "-"
        total = row.get("total_amount") or row.get("total") or 0
        status = str(row.get("status") or "pending").lower()
        alamat = row.get("shipping_address") or "-"

        try:
            total_f = float(total)
        except (TypeError, ValueError):
            total_f = 0.0

        color_map = {
            "pending": COLORS.get("kpi_orange", "#F8B856"),
            "paid": COLORS.get("kpi_orange", "#F8B856"),
            "accepted": COLORS.get("kpi_blue", "#3886EE"),
            "shipped": COLORS.get("btn_blue", "#2563EB"),
            "completed": COLORS.get("kpi_green", "#55BD84"),
            "rejected": COLORS.get("kpi_red", "#EF4444"),
        }
        st_color = color_map.get(status, COLORS["text_muted"])

        top = ctk.CTkFrame(box, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(10, 2))
        ctk.CTkLabel(
            top, text=str(ocode), font=ctk.CTkFont(size=13, weight="bold"), text_color=COLORS["text_dark"]
        ).pack(side="left")
        ctk.CTkLabel(
            top, text=status_label(status), font=ctk.CTkFont(size=11, weight="bold"), text_color=st_color
        ).pack(side="right")

        ctk.CTkLabel(
            box,
            text=f"{tgl}  ·  Customer: {cust}  ·  Total: {format_rupiah(total_f)}",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", padx=12)
        ctk.CTkLabel(
            box, text=f"Alamat: {alamat}", font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]
        ).pack(anchor="w", padx=12, pady=(0, 4))

        items = row.get("items") or []
        if items:
            lines = []
            for it in items:
                nama = it.get("nama") or it.get("nama_barang") or it.get("kode")
                jml = it.get("jumlah") or it.get("jumlah_dipesan") or 0
                sub = it.get("subtotal") or 0
                try:
                    sub_s = format_rupiah(float(sub))
                except (TypeError, ValueError):
                    sub_s = str(sub)
                lines.append(f"  • {nama} x{jml} = {sub_s}")
            ctk.CTkLabel(
                box, text="\n".join(lines), font=ctk.CTkFont(size=11), text_color=COLORS["text_dark"], justify="left"
            ).pack(anchor="w", padx=12, pady=(0, 6))

        btn_row = ctk.CTkFrame(box, fg_color="transparent")
        btn_row.pack(fill="x", padx=12, pady=(0, 10))

        if status in ("pending", "paid", "processing"):
            buat_tombol_sukses(btn_row, "✓  Acc Pesanan", command=lambda o=oid: self._acc(o), width=130).pack(
                side="left", padx=(0, 8)
            )
            ctk.CTkButton(
                btn_row,
                text="Tolak",
                width=80,
                height=36,
                fg_color=COLORS.get("btn_red", "#DC2626"),
                hover_color=COLORS.get("btn_red_hover", "#B91C1C"),
                command=lambda o=oid: self._tolak(o),
            ).pack(side="left")
        elif status == "accepted":
            buat_tombol_primer(btn_row, "🚚  Pesanan di Antar", command=lambda o=oid: self._kirim(o), width=160).pack(
                side="left"
            )
            ctk.CTkLabel(
                btn_row,
                text="Status: Sedang di Proses — siap dikirim",
                font=ctk.CTkFont(size=11),
                text_color=COLORS.get("kpi_blue", "#3886EE"),
            ).pack(side="left", padx=12)
        elif status == "shipped":
            ctk.CTkLabel(
                btn_row,
                text="Pesanan sedang di antar — menunggu konfirmasi customer",
                font=ctk.CTkFont(size=11),
                text_color=COLORS.get("kpi_blue", "#3886EE"),
            ).pack(side="left")
        elif status == "completed":
            ctk.CTkLabel(
                btn_row,
                text="Paket sudah diterima customer",
                font=ctk.CTkFont(size=11),
                text_color=COLORS.get("kpi_green", "#55BD84"),
            ).pack(side="left")

    def _acc(self, order_id: str):
        ok, msg = self.bridge.update_status_pesanan(order_id, "accepted", note="Seller Acc — Sedang di Proses")
        (messagebox.showinfo if ok else messagebox.showerror)("Acc Pesanan", msg)
        self.refresh()

    def _tolak(self, order_id: str):
        if not messagebox.askyesno("Tolak", "Yakin tolak pesanan ini?"):
            return
        ok, msg = self.bridge.update_status_pesanan(order_id, "rejected", note="Seller reject")
        (messagebox.showinfo if ok else messagebox.showerror)("Tolak", msg)
        self.refresh()

    def _kirim(self, order_id: str):
        ok, msg = self.bridge.update_status_pesanan(order_id, "shipped", note="Seller — Pesanan di Antar")
        (messagebox.showinfo if ok else messagebox.showerror)("Kirim Pesanan", msg)
        self.refresh()

    def _selesai(self, order_id: str):
        ok, msg = self.bridge.update_status_pesanan(order_id, "completed", note="Delivered")
        (messagebox.showinfo if ok else messagebox.showerror)("Selesai", msg)
        self.refresh()

import customtkinter as ctk
from gui.theme import COLORS, get_font


class BottomNavigation(ctk.CTkFrame):
    """Navigasi bawah Customer: Beranda, Pesanan, Keranjang, Profil (sesuai Desain 01, 03, 10, 16)."""

    TABS = [
        ("catalog", "🏠", "Beranda"),
        ("order_history", "📄", "Pesanan"),
        ("cart", "🛒", "Keranjang"),
        ("profile", "👤", "Profil"),
    ]

    def __init__(self, parent, on_navigate):
        super().__init__(parent, height=62, corner_radius=0, fg_color=COLORS["bg_surface"])
        self.grid_propagate(False)
        self.on_navigate = on_navigate
        self.active_tab = "catalog"
        self._tabs: dict[str, tuple[ctk.CTkFrame, ctk.CTkLabel, ctk.CTkLabel]] = {}
        self._cart_badge: ctk.CTkLabel | None = None

        ctk.CTkFrame(self, height=1, fg_color=COLORS["divider"]).pack(fill="x", side="top")

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="both", expand=True)
        for col in range(len(self.TABS)):
            row.grid_columnconfigure(col, weight=1, uniform="bnav")
        row.grid_rowconfigure(0, weight=1)

        for idx, (key, icon, label) in enumerate(self.TABS):
            cell = ctk.CTkFrame(row, fg_color="transparent", cursor="hand2")
            cell.grid(row=0, column=idx, sticky="nsew")

            top_bar = ctk.CTkFrame(
                cell,
                height=3,
                width=32,
                corner_radius=2,
                fg_color=COLORS["primary"] if key == self.active_tab else "transparent",
            )
            top_bar.pack(pady=(0, 3))

            active = key == self.active_tab
            icon_lbl = ctk.CTkLabel(
                cell,
                text=icon,
                font=get_font(17),
                text_color=COLORS["primary"] if active else COLORS["text_dark"],
            )
            icon_lbl.pack()

            text_lbl = ctk.CTkLabel(
                cell,
                text=label,
                font=get_font(10, "bold" if active else "normal"),
                text_color=COLORS["primary"] if active else COLORS["text_muted"],
            )
            text_lbl.pack(pady=(0, 3))

            if key == "cart":
                badge = ctk.CTkLabel(
                    cell,
                    text="",
                    width=16,
                    height=16,
                    corner_radius=8,
                    fg_color=COLORS["primary"],
                    text_color="white",
                    font=get_font(9, "bold"),
                )
                self._cart_badge = badge

            for w in (cell, top_bar, icon_lbl, text_lbl):
                w.bind("<Button-1>", lambda _e, k=key: self.on_navigate(k))

            self._tabs[key] = (top_bar, icon_lbl, text_lbl)

    def set_active(self, page_key: str):
        self.active_tab = page_key
        for key, (top_bar, icon_lbl, text_lbl) in self._tabs.items():
            active = key == page_key
            top_bar.configure(fg_color=COLORS["primary"] if active else "transparent")
            icon_lbl.configure(text_color=COLORS["primary"] if active else COLORS["text_dark"])
            text_lbl.configure(
                text_color=COLORS["primary"] if active else COLORS["text_muted"],
                font=get_font(10, "bold" if active else "normal"),
            )

    def update_cart_count(self, total_qty: int):
        if self._cart_badge is None:
            return
        if total_qty > 0:
            self._cart_badge.configure(text=str(total_qty if total_qty < 100 else "99"))
            self._cart_badge.place(relx=0.68, rely=0.18, anchor="center")
        else:
            self._cart_badge.place_forget()
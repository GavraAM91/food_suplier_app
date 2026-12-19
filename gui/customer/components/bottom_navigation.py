import customtkinter as ctk
from gui.theme import COLORS, get_font


class BottomNavigation(ctk.CTkFrame):
    """Navigasi bawah Customer: Beranda, Pesanan, Keranjang, Profil."""

    # Format: (key, icon, label)
    TABS = [
        ("catalog", "Beranda"),
        ("order_history", "Pesanan"),
        ("cart", "Keranjang"),
        ("profile", "Profil"),
    ]

    _DEFAULT_ICONS = {
        "catalog": "🏠",
        "order_history": "📄",
        "cart": "🛒",
        "profile": "👤",
        "home": "🏠",
        "orders": "📄",
        "keranjang": "🛒",
        "profil": "👤",
    }

    def __init__(self, parent, on_navigate):
        super().__init__(
            parent,
            height=62,
            corner_radius=0,
            fg_color=COLORS.get("bg_surface", COLORS.get("card_bg", "#FFFFFF")),
        )
        self.grid_propagate(False)
        self.on_navigate = on_navigate
        self.active_tab = "catalog"
        self._tabs: dict[str, tuple] = {}
        self._cart_badge: ctk.CTkLabel | None = None

        ctk.CTkFrame(self, height=1, fg_color=COLORS.get("divider", "#E2E8F0")).pack(
            fill="x", side="top"
        )

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="both", expand=True)

        normalized = self._normalize_tabs(self.TABS)
        for col in range(len(normalized)):
            row.grid_columnconfigure(col, weight=1, uniform="bnav")
        row.grid_rowconfigure(0, weight=1)

        for idx, (key, icon, label) in enumerate(normalized):
            cell = ctk.CTkFrame(row, fg_color="transparent", cursor="hand2")
            cell.grid(row=0, column=idx, sticky="nsew")

            top_bar = ctk.CTkFrame(
                cell,
                height=3,
                width=32,
                corner_radius=2,
                fg_color=COLORS.get("primary", "#2563EB")
                if key == self.active_tab
                else "transparent",
            )
            top_bar.pack(pady=(0, 3))

            active = key == self.active_tab
            icon_lbl = ctk.CTkLabel(
                cell,
                text=icon,
                font=get_font(17),
                text_color=COLORS.get("primary", "#2563EB")
                if active
                else COLORS.get("text_dark", "#0F172A"),
            )
            icon_lbl.pack()

            text_lbl = ctk.CTkLabel(
                cell,
                text=label,
                font=get_font(10, "bold" if active else "normal"),
                text_color=COLORS.get("primary", "#2563EB")
                if active
                else COLORS.get("text_muted", "#64748B"),
            )
            text_lbl.pack(pady=(0, 3))

            if key == "cart":
                badge = ctk.CTkLabel(
                    cell,
                    text="",
                    width=16,
                    height=16,
                    corner_radius=8,
                    fg_color=COLORS.get("primary", "#2563EB"),
                    text_color="white",
                    font=get_font(9, "bold"),
                )
                self._cart_badge = badge

            for w in (cell, top_bar, icon_lbl, text_lbl):
                w.bind("<Button-1>", lambda _e, k=key: self.on_navigate(k))

            self._tabs[key] = (top_bar, icon_lbl, text_lbl)

    @classmethod
    def _normalize_tabs(cls, tabs):
        """Terima (key, icon, label) atau (key, label)."""
        out = []
        for item in tabs:
            if not isinstance(item, (list, tuple)):
                continue
            if len(item) >= 3:
                key, icon, label = item[0], item[1], item[2]
            elif len(item) == 2:
                key, second = item[0], item[1]
                if isinstance(second, str) and len(second) <= 2:
                    icon, label = second, key.replace("_", " ").title()
                else:
                    icon = cls._DEFAULT_ICONS.get(str(key), "•")
                    label = second
            else:
                key = item[0]
                icon = cls._DEFAULT_ICONS.get(str(key), "•")
                label = str(key).replace("_", " ").title()
            out.append((str(key), str(icon), str(label)))
        return out

    def set_active(self, page_key: str):
        self.active_tab = page_key
        for key, (top_bar, icon_lbl, text_lbl) in self._tabs.items():
            active = key == page_key
            top_bar.configure(
                fg_color=COLORS.get("primary", "#2563EB") if active else "transparent"
            )
            icon_lbl.configure(
                text_color=COLORS.get("primary", "#2563EB")
                if active
                else COLORS.get("text_dark", "#0F172A")
            )
            text_lbl.configure(
                text_color=COLORS.get("primary", "#2563EB")
                if active
                else COLORS.get("text_muted", "#64748B"),
                font=get_font(10, "bold" if active else "normal"),
            )

    def update_cart_count(self, total_qty: int):
        if self._cart_badge is None:
            return
        if total_qty > 0:
            self._cart_badge.configure(
                text=str(total_qty if total_qty < 100 else "99")
            )
            self._cart_badge.place(relx=0.68, rely=0.18, anchor="center")
        else:
            self._cart_badge.place_forget()
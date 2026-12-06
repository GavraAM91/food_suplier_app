import customtkinter as ctk

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

COLORS = {
    "bg_main": "#EEF3F9",
    "sidebar_bg": "#15305B",
    "sidebar_hover": "#1E427A",
    "sidebar_active": "#3B82F6",
    "card_bg": "#FFFFFF",
    "card_border": "#DCE4EE",
    "header_navy": "#15305B",
    "banner_bg": "#CFE2FC",
    "text_dark": "#0F294A",
    "text_muted": "#64748B",
    "kpi_blue": "#3886EE",
    "kpi_green": "#55BD84",
    "kpi_orange": "#F8B856",
    "kpi_red": "#EF4444",
    "btn_blue": "#2563EB",
    "btn_blue_hover": "#1D4ED8",
    "btn_green": "#229A56",
    "btn_green_hover": "#197A43",
    "btn_red": "#DC2626",
    "btn_red_hover": "#B91C1C",
    "btn_orange": "#EA580C",
    "btn_orange_hover": "#C2410C",
    "badge_mentah_bg": "#DBEAFE",
    "badge_mentah_fg": "#1D4ED8",
    "badge_jadi_bg": "#DCFCE7",
    "badge_jadi_fg": "#15803D",
    "badge_kritis_bg": "#FEE2E2",
    "badge_kritis_fg": "#B91C1C",
    "badge_ok_bg": "#DCFCE7",
    "badge_ok_fg": "#15803D",
}


def format_rupiah(nominal: int | float) -> str:
    """Format angka menjadi string Rupiah (Rp1.234.567)."""
    return f"Rp{int(nominal):,}".replace(",", ".")


def buat_card(parent, **kwargs) -> ctk.CTkFrame:
    """Helper membuat kartu putih standar."""
    defaults = {
        "fg_color": COLORS["card_bg"],
        "corner_radius": 14,
        "border_width": 1,
        "border_color": COLORS["card_border"],
    }
    defaults.update(kwargs)
    return ctk.CTkFrame(parent, **defaults)


def buat_label_judul(parent, text: str, size: int = 20) -> ctk.CTkLabel:
    return ctk.CTkLabel(
        parent,
        text=text,
        font=ctk.CTkFont(size=size, weight="bold"),
        text_color=COLORS["text_dark"],
    )


def buat_label_muted(parent, text: str, size: int = 12) -> ctk.CTkLabel:
    return ctk.CTkLabel(
        parent,
        text=text,
        font=ctk.CTkFont(size=size),
        text_color=COLORS["text_muted"],
    )


def buat_tombol_primer(parent, text: str, command=None, **kwargs) -> ctk.CTkButton:
    defaults = {
        "fg_color": COLORS["btn_blue"],
        "hover_color": COLORS["btn_blue_hover"],
        "text_color": "white",
        "font": ctk.CTkFont(size=13, weight="bold"),
        "height": 36,
        "corner_radius": 8,
    }
    defaults.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **defaults)


def buat_tombol_sukses(parent, text: str, command=None, **kwargs) -> ctk.CTkButton:
    defaults = {
        "fg_color": COLORS["btn_green"],
        "hover_color": COLORS["btn_green_hover"],
        "text_color": "white",
        "font": ctk.CTkFont(size=13, weight="bold"),
        "height": 36,
        "corner_radius": 8,
    }
    defaults.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **defaults)


def buat_tombol_bahaya(parent, text: str, command=None, **kwargs) -> ctk.CTkButton:
    defaults = {
        "fg_color": COLORS["btn_red"],
        "hover_color": COLORS["btn_red_hover"],
        "text_color": "white",
        "font": ctk.CTkFont(size=13, weight="bold"),
        "height": 36,
        "corner_radius": 8,
    }
    defaults.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **defaults)

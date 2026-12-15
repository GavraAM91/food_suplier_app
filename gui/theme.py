import customtkinter as ctk

MOBILE_WIDTH = 400
MOBILE_HEIGHT = 680
MOBILE_MIN_WIDTH = 360
MOBILE_MIN_HEIGHT = 640

COLORS = {
    "bg_main": "#F4F7FC",
    "bg_surface": "#FFFFFF",
    "bg_subtle": "#F8FAFC",
    "card_bg": "#FFFFFF",
    "card_border": "#E2E8F0",
    "divider": "#E2E8F0",

    "primary": "#1B56E0",
    "primary_hover": "#1646B8",
    "primary_soft": "#EBF2FE",
    "primary_border": "#93C5FD",

    "text_dark": "#0F172A",
    "text_body": "#334155",
    "text_muted": "#64748B",
    "text_light": "#94A3B8",

    "success": "#16A34A",
    "success_bright": "#22C55E",
    "success_hover": "#15803D",
    "success_soft": "#DCFCE7",
    "success_text": "#15803D",

    "warning": "#F59E0B",
    "warning_soft": "#FEF3C7",
    "warning_text": "#92400E",

    "error": "#EF4444",
    "error_hover": "#DC2626",
    "error_soft": "#FEE2E2",
    "error_text": "#DC2626",

    "badge_mentah_bg": "#EBF2FE",
    "badge_mentah_fg": "#1B56E0",
    "badge_jadi_bg": "#DCFCE7",
    "badge_jadi_fg": "#15803D",
    "badge_done_bg": "#EBF2FE",
    "badge_done_fg": "#1B56E0",

    "btn_outline_bg": "#FFFFFF",
    "btn_outline_hover": "#F1F5F9",
    "btn_disabled_bg": "#E2E8F0",
    "btn_disabled_fg": "#94A3B8",
}

INITIAL_BADGE_PALETTE = [
    ("#EBF2FE", "#1B56E0"),  # Blue (Beras / default)
    ("#FEF3C7", "#B45309"),  # Amber (Minyak)
    ("#DCFCE7", "#15803D"),  # Green (Telur)
    ("#F3E8FF", "#7E22CE"),  # Purple
    ("#FFE4E6", "#BE123C"),  # Rose
]

FONT_FAMILY = "Segoe UI"


def get_font(size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)


def get_initial_colors(name: str) -> tuple[str, str]:
    ch = (name or "P").strip()[:1].upper()
    if ch == "B":
        return INITIAL_BADGE_PALETTE[0]
    if ch == "M":
        return INITIAL_BADGE_PALETTE[1]
    if ch == "T":
        return INITIAL_BADGE_PALETTE[2]
    idx = ord(ch) % len(INITIAL_BADGE_PALETTE)
    return INITIAL_BADGE_PALETTE[idx]

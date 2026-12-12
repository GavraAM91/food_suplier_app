import os
from PIL import Image
import customtkinter as ctk
from gui.theme import COLORS, get_font


ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
_IMAGE_CACHE: dict[tuple[str, tuple[int, int]], ctk.CTkImage] = {}


def load_asset_image(filename: str, size: tuple[int, int]) -> ctk.CTkImage | None:
    key = (filename, size)
    if key in _IMAGE_CACHE:
        return _IMAGE_CACHE[key]
    path = os.path.join(ASSETS_DIR, filename)
    if not os.path.isfile(path):
        return None
    try:
        with Image.open(path) as img:
            rgba = img.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
        ctk_img = ctk.CTkImage(light_image=rgba, dark_image=rgba, size=size)
        _IMAGE_CACHE[key] = ctk_img
        return ctk_img
    except Exception:
        return None


class MobileHeaderBar(ctk.CTkFrame):
    """Header mobile: tombol kembali, judul tengah, dan aksi kanan opsional."""

    def __init__(self, parent, title: str, on_back=None, right_text: str | None = None, on_right=None):
        super().__init__(parent, height=48, fg_color="transparent")
        self.pack_propagate(False)

        if on_back is not None:
            ctk.CTkButton(
                self,
                text="←",
                width=36,
                height=36,
                corner_radius=18,
                fg_color=COLORS["card_bg"],
                hover_color=COLORS["primary_soft"],
                text_color=COLORS["text_dark"],
                font=get_font(16, "bold"),
                command=on_back,
            ).place(relx=0.0, rely=0.5, anchor="w")

        ctk.CTkLabel(
            self,
            text=title,
            font=get_font(16, "bold"),
            text_color=COLORS["text_dark"],
        ).place(relx=0.5, rely=0.5, anchor="center")

        if right_text is not None and on_right is not None:
            ctk.CTkButton(
                self,
                text=right_text,
                width=36,
                height=36,
                corner_radius=18,
                fg_color="transparent",
                hover_color=COLORS["primary_soft"],
                text_color=COLORS["text_dark"],
                font=get_font(15, "bold"),
                command=on_right,
            ).place(relx=1.0, rely=0.5, anchor="e")


class CustomerDialogBase(ctk.CTkToplevel):
    """Dialog dasar terpusat terhadap window aplikasi mobile."""

    def __init__(self, parent, title: str, width: int = 342, height: int = 310):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.configure(fg_color=COLORS["card_bg"])
        self.transient(parent)
        self.grab_set()
        self._center(parent, width, height)

    def _center(self, parent, width: int, height: int):
        self.update_idletasks()
        try:
            px = parent.winfo_rootx()
            py = parent.winfo_rooty()
            pw = parent.winfo_width()
            ph = parent.winfo_height()
            x = px + max((pw - width) // 2, 0)
            y = py + max((ph - height) // 2, 0)
            self.geometry(f"{width}x{height}+{x}+{y}")
        except Exception:
            self.geometry(f"{width}x{height}")


class MobileToast(ctk.CTkFrame):
    """Notifikasi singkat melayang setelah aksi pengguna."""

    STYLES = {
        "success": (COLORS["success"], "✓"),
        "error": (COLORS["error"], "✕"),
        "warning": (COLORS["warning"], "⚠"),
        "info": (COLORS["primary"], "ℹ"),
    }

    def __init__(self, master, message: str, kind: str = "success", duration_ms: int = 2400):
        bg, icon = self.STYLES.get(kind, self.STYLES["info"])
        super().__init__(master, fg_color=bg, corner_radius=12)
        self._after_id = None

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=9)
        ctk.CTkLabel(row, text=icon, font=get_font(12, "bold"), text_color="white").pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            row, text=message, font=get_font(11, "bold"), text_color="white", wraplength=280, justify="left"
        ).pack(side="left")

        self.place(relx=0.5, y=54, anchor="n", relwidth=0.9)
        self.lift()
        self._after_id = self.after(duration_ms, self.dismiss)

    def dismiss(self):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        if self.winfo_exists():
            self.destroy()

import customtkinter as ctk
from gui.theme import COLORS, get_font


class QuantityControl(ctk.CTkFrame):
    """Kontrol jumlah +/− reusable untuk Detail Barang & Keranjang."""

    def __init__(
        self,
        parent,
        quantity: int = 1,
        on_decrement=None,
        on_increment=None,
        variant: str = "pill",  # "pill" (keranjang) | "circle" (detail barang)
        enabled: bool = True,
    ):
        if variant == "circle":
            super().__init__(parent, fg_color="transparent")
            ctk.CTkButton(
                self,
                text="−",
                width=40,
                height=40,
                corner_radius=20,
                fg_color=COLORS["primary_soft"],
                hover_color="#DBEAFE",
                text_color=COLORS["primary"],
                font=get_font(18, "bold"),
                state="normal" if enabled else "disabled",
                command=on_decrement,
            ).pack(side="left")

            self.lbl_qty = ctk.CTkLabel(
                self,
                text=str(quantity),
                width=46,
                font=get_font(17, "bold"),
                text_color=COLORS["text_dark"],
            )
            self.lbl_qty.pack(side="left")

            ctk.CTkButton(
                self,
                text="+",
                width=40,
                height=40,
                corner_radius=20,
                fg_color=COLORS["primary_soft"],
                hover_color="#DBEAFE",
                text_color=COLORS["primary"],
                font=get_font(18, "bold"),
                state="normal" if enabled else "disabled",
                command=on_increment,
            ).pack(side="left")
        else:
            super().__init__(parent, fg_color=COLORS["primary_soft"], corner_radius=14, height=28)
            ctk.CTkButton(
                self,
                text="−",
                width=26,
                height=26,
                corner_radius=13,
                fg_color="transparent",
                hover_color="#DBEAFE",
                text_color=COLORS["text_dark"],
                font=get_font(13, "bold"),
                state="normal" if enabled else "disabled",
                command=on_decrement,
            ).pack(side="left", padx=(2, 0))

            self.lbl_qty = ctk.CTkLabel(
                self,
                text=str(quantity),
                width=26,
                font=get_font(12, "bold"),
                text_color=COLORS["text_dark"],
            )
            self.lbl_qty.pack(side="left")

            ctk.CTkButton(
                self,
                text="+",
                width=26,
                height=26,
                corner_radius=13,
                fg_color="transparent",
                hover_color="#DBEAFE",
                text_color=COLORS["primary"],
                font=get_font(13, "bold"),
                state="normal" if enabled else "disabled",
                command=on_increment,
            ).pack(side="left", padx=(0, 2))

    def set_quantity(self, quantity: int):
        self.lbl_qty.configure(text=str(quantity))

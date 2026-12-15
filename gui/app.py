import os
import customtkinter as ctk

from gui.bridge import SharedBridge
from gui.customer import CustomerShell
from gui.theme import COLORS, MOBILE_HEIGHT, MOBILE_MIN_HEIGHT, MOBILE_MIN_WIDTH, MOBILE_WIDTH


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class OctaFoodApp(ctk.CTk):
    """Window utama aplikasi Customer Mobile Octa Food (400x680)."""

    def __init__(
        self,
        api_base_url: str | None = None,
        customer_id: str | None = None,
        active_user: dict | None = None,
        folder_data: str | None = None,
        on_logout_callback=None,
    ):
        super().__init__()
        root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_dir = folder_data or os.path.join(root_dir, "data")

        self.title("Octa Food — Customer")
        self.geometry(f"{MOBILE_WIDTH}x{MOBILE_HEIGHT}")
        self.minsize(MOBILE_MIN_WIDTH, MOBILE_MIN_HEIGHT)
        self.resizable(False, True)
        self.configure(fg_color=COLORS["bg_main"])

        self.bridge = SharedBridge(
            api_base_url=api_base_url,
            customer_id=customer_id,
            active_user=active_user,
            folder_data=data_dir,
            on_logout_callback=on_logout_callback,
        )
        self.customer_shell = CustomerShell(self, bridge=self.bridge)
        self.customer_shell.pack(fill="both", expand=True)


def run_customer_app(**kwargs):
    app = OctaFoodApp(**kwargs)
    app.mainloop()
    return app


if __name__ == "__main__":
    run_customer_app()

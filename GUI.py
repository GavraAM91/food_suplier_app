"""
Entry point GUI terpadu Octa Food.
Login sekali → diarahkan ke dashboard Customer atau Seller sesuai role.

Jalankan dari root project:
    python GUI.py
"""

from __future__ import annotations

import os
import sys
import traceback

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.chdir(ROOT)

try:
    import customtkinter as ctk
except ModuleNotFoundError:
    print("Install dulu: pip install customtkinter Pillow bcrypt python-dotenv")
    raise SystemExit(1)

from gui.auth.login_frame import LoginFrame
from gui.auth.signup_frame import SignupFrame
from gui.auth.local_auth import LocalAuthStore
from gui.theme import COLORS

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class UnifiedAuth:
    """Auth: coba PostgreSQL dulu, jika gagal pakai data/users.json."""

    def __init__(self):
        self.local = LocalAuthStore(folder_data=os.path.join(ROOT, "data"))
        self.db_auth = None
        try:
            from repositories.user_repository import UserRepository
            from services.auth_services import Authentication

            repo = UserRepository()
            repo.cari_dengan_email("___ping_not_exist___@octa.food")
            self.db_auth = Authentication(repo)
        except Exception:
            self.db_auth = None

    def login(self, email: str, password: str) -> dict:
        # Utamakan lokal (akun demo pasti ada). Jika DB tersedia, coba DB dulu lalu fallback lokal.
        if self.db_auth is not None:
            try:
                return self.db_auth.login(email, password)
            except Exception:
                pass
        return self.local.login(email, password)

    def signup(self, **kwargs) -> dict:
        if self.db_auth is not None:
            try:
                return self.db_auth.signup(**kwargs)
            except Exception:
                pass
        return self.local.signup(**kwargs)


class AuthApp(ctk.CTk):
    """Jendela login/signup saja. Setelah sukses, mainloop berhenti dan role-app dibuka."""

    def __init__(self, auth: UnifiedAuth):
        super().__init__()
        self.auth = auth
        self.result_user: dict | None = None

        self.title("Octa Food — Login")
        self.geometry("480x640")
        self.minsize(420, 560)
        self.configure(fg_color=COLORS.get("bg_main", "#EEF3F9"))

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.show_login()

    def _on_close(self):
        self.result_user = None
        self.destroy()

    def _clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    def show_login(self):
        self._clear()
        LoginFrame(
            self.container,
            on_login_success=self._on_auth_ok,
            on_go_signup=self.show_signup,
            auth_service=self.auth,
        ).grid(row=0, column=0, sticky="nsew")

    def show_signup(self):
        self._clear()
        SignupFrame(
            self.container,
            on_signup_success=self._on_auth_ok,
            on_go_login=self.show_login,
            auth_service=self.auth,
        ).grid(row=0, column=0, sticky="nsew")

    def _on_auth_ok(self, user: dict):
        # Simpan user lalu hentikan mainloop (jangan destroy di sini —
        # destroy dilakukan setelah mainloop selesai agar window berikutnya stabil)
        self.result_user = user
        self.quit()


def open_customer(user: dict):
    from gui.app import OctaFoodApp

    app = OctaFoodApp(
        active_user=user,
        customer_id=user.get("user_id"),
        folder_data=os.path.join(ROOT, "data"),
        on_logout_callback=None,
    )
    try:
        app.update_idletasks()
        app.deiconify()
        app.lift()
        app.focus_force()
    except Exception:
        pass
    app.mainloop()


def open_seller(user: dict):
    from gui.seller.app import FoodSupplierApp
    from gui.seller.bridge import BackendBridge

    bridge = BackendBridge()
    bridge.user_aktif = {
        "nama": user.get("name") or user.get("nama") or "Seller",
        "role": "Seller",
        "email": user.get("email", ""),
        "user_id": user.get("user_id", ""),
        "saldo_customer": 0,
    }
    app = FoodSupplierApp(bridge)
    try:
        app.update_idletasks()
        app.deiconify()
        app.lift()
        app.focus_force()
    except Exception:
        pass
    app.mainloop()


def main():
    # Loop: login → app role → (tutup app) → bisa login lagi
    while True:
        auth = UnifiedAuth()
        login_win = AuthApp(auth)
        login_win.mainloop()

        user = getattr(login_win, "result_user", None)
        try:
            login_win.destroy()
        except Exception:
            pass

        if not user:
            break  # user menutup jendela login

        role = str(user.get("role", "")).lower()
        print(f"[Octa Food] Login OK sebagai {user.get('name')} ({role}) — membuka dashboard...")
        try:
            if role == "customer":
                open_customer(user)
            else:
                open_seller(user)
        except Exception:
            # Tampilkan error di konsol + dialog sederhana
            err = traceback.format_exc()
            print(err)
            try:
                import tkinter.messagebox as mb
                import tkinter as tk

                root = tk.Tk()
                root.withdraw()
                mb.showerror("Gagal membuka aplikasi", err[-800:])
                root.destroy()
            except Exception:
                pass
            # kembali ke login
            continue


if __name__ == "__main__":
    main()

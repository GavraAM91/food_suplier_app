"""Frame login terpadu — Customer / Seller / Admin."""

from __future__ import annotations

import customtkinter as ctk

from gui.theme import COLORS


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_login_success, on_go_signup, auth_service=None, **kwargs):
        super().__init__(master, fg_color=COLORS.get("bg_main", "#EEF3F9"), **kwargs)
        self.on_login_success = on_login_success
        self.on_go_signup = on_go_signup
        self.auth_service = auth_service

        self.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=16, border_width=1, border_color="#DCE4EE")
        card.grid(row=0, column=0, padx=40, pady=40, sticky="n")

        ctk.CTkLabel(card, text="Octa Food", font=ctk.CTkFont(size=26, weight="bold"), text_color="#15305B").pack(
            padx=32, pady=(28, 4)
        )
        ctk.CTkLabel(
            card,
            text="Login akun Customer atau Seller",
            font=ctk.CTkFont(size=13),
            text_color="#64748B",
        ).pack(padx=32, pady=(0, 16))

        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(fill="x", padx=32, pady=8)

        ctk.CTkLabel(form, text="Email", font=ctk.CTkFont(size=12, weight="bold"), text_color="#0F294A").pack(anchor="w")
        self.entry_email = ctk.CTkEntry(form, width=280, height=36, placeholder_text="email@contoh.com")
        self.entry_email.pack(fill="x", pady=(4, 10))

        ctk.CTkLabel(form, text="Password", font=ctk.CTkFont(size=12, weight="bold"), text_color="#0F294A").pack(anchor="w")
        self.entry_password = ctk.CTkEntry(form, width=280, height=36, show="*", placeholder_text="Minimal 6 karakter")
        self.entry_password.pack(fill="x", pady=(4, 10))

        self.lbl_error = ctk.CTkLabel(form, text="", font=ctk.CTkFont(size=12), text_color="#DC2626")
        self.lbl_error.pack(anchor="w", pady=(0, 8))

        ctk.CTkButton(
            form,
            text="Masuk",
            height=40,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._submit,
        ).pack(fill="x", pady=(4, 8))

        ctk.CTkButton(
            form,
            text="Belum punya akun? Daftar",
            height=32,
            fg_color="transparent",
            text_color="#2563EB",
            hover_color="#DBEAFE",
            command=self.on_go_signup,
        ).pack(fill="x", pady=(0, 12))

        hint = ctk.CTkFrame(card, fg_color="#F1F5F9", corner_radius=10)
        hint.pack(fill="x", padx=32, pady=(0, 24))
        ctk.CTkLabel(
            hint,
            text="Akun:\nCustomer: dika@octa.food / dika123\nSeller: okta@octa.food / okta123",
            font=ctk.CTkFont(size=11),
            text_color="#475569",
            justify="left",
        ).pack(anchor="w", padx=12, pady=10)

        self.entry_password.bind("<Return>", lambda _e: self._submit())

    def _submit(self):
        email = self.entry_email.get().strip()
        password = self.entry_password.get().strip()
        self.lbl_error.configure(text="")

        if not email or not password:
            self.lbl_error.configure(text="Email dan password wajib diisi.")
            return

        try:
            if self.auth_service is not None:
                user = self.auth_service.login(email, password)
            else:
                from gui.auth.local_auth import LocalAuthStore
                user = LocalAuthStore().login(email, password)
            self.on_login_success(user)
        except Exception as e:
            self.lbl_error.configure(text=str(e))

"""Frame registrasi — pilih role Customer atau Seller."""

from __future__ import annotations

import customtkinter as ctk

from gui.theme import COLORS


class SignupFrame(ctk.CTkFrame):
    def __init__(self, master, on_signup_success, on_go_login, auth_service=None, **kwargs):
        super().__init__(master, fg_color=COLORS.get("bg_main", "#EEF3F9"), **kwargs)
        self.on_signup_success = on_signup_success
        self.on_go_login = on_go_login
        self.auth_service = auth_service

        self.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=16, border_width=1, border_color="#DCE4EE")
        card.grid(row=0, column=0, padx=40, pady=30, sticky="n")

        ctk.CTkLabel(card, text="Daftar Akun", font=ctk.CTkFont(size=24, weight="bold"), text_color="#15305B").pack(
            padx=32, pady=(24, 4)
        )
        ctk.CTkLabel(card, text="Pilih peran lalu isi data akun", font=ctk.CTkFont(size=13), text_color="#64748B").pack(
            padx=32, pady=(0, 12)
        )

        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(fill="x", padx=32, pady=8)

        fields = [
            ("Nama", "entry_nama", "Nama lengkap"),
            ("Email", "entry_email", "email@contoh.com"),
            ("Password", "entry_password", "Minimal 6 karakter"),
            ("Telepon", "entry_phone", "08xxxxxxxxxx"),
            ("Alamat", "entry_address", "Alamat lengkap"),
        ]
        self.entries = {}
        for label, key, ph in fields:
            ctk.CTkLabel(form, text=label, font=ctk.CTkFont(size=12, weight="bold"), text_color="#0F294A").pack(anchor="w")
            show = "*" if key == "entry_password" else ""
            ent = ctk.CTkEntry(form, width=300, height=34, placeholder_text=ph, show=show)
            ent.pack(fill="x", pady=(2, 8))
            self.entries[key] = ent

        ctk.CTkLabel(form, text="Daftar sebagai", font=ctk.CTkFont(size=12, weight="bold"), text_color="#0F294A").pack(anchor="w")
        self.role_var = ctk.StringVar(value="customer")
        role_row = ctk.CTkFrame(form, fg_color="transparent")
        role_row.pack(fill="x", pady=(4, 10))
        ctk.CTkRadioButton(role_row, text="Customer", variable=self.role_var, value="customer").pack(side="left", padx=(0, 16))
        ctk.CTkRadioButton(role_row, text="Seller", variable=self.role_var, value="seller").pack(side="left")

        self.lbl_error = ctk.CTkLabel(form, text="", font=ctk.CTkFont(size=12), text_color="#DC2626")
        self.lbl_error.pack(anchor="w", pady=(0, 6))

        ctk.CTkButton(
            form,
            text="Daftar",
            height=40,
            fg_color="#229A56",
            hover_color="#197A43",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._submit,
        ).pack(fill="x", pady=(4, 8))

        ctk.CTkButton(
            form,
            text="Sudah punya akun? Login",
            height=32,
            fg_color="transparent",
            text_color="#2563EB",
            hover_color="#DBEAFE",
            command=self.on_go_login,
        ).pack(fill="x", pady=(0, 20))

    def _submit(self):
        self.lbl_error.configure(text="")
        data = {k: e.get().strip() for k, e in self.entries.items()}
        role = self.role_var.get()

        if not data["entry_nama"] or not data["entry_email"] or not data["entry_password"]:
            self.lbl_error.configure(text="Nama, email, dan password wajib diisi.")
            return
        if len(data["entry_password"]) < 6:
            self.lbl_error.configure(text="Password minimal 6 karakter.")
            return

        try:
            if self.auth_service is not None:
                user = self.auth_service.signup(
                    nama=data["entry_nama"],
                    email=data["entry_email"],
                    password=data["entry_password"],
                    phone=data["entry_phone"] or "-",
                    role=role,
                    address=data["entry_address"] or "-",
                )
            else:
                from gui.auth.local_auth import LocalAuthStore
                user = LocalAuthStore().signup(
                    nama=data["entry_nama"],
                    email=data["entry_email"],
                    password=data["entry_password"],
                    phone=data["entry_phone"] or "-",
                    role=role,
                    address=data["entry_address"] or "-",
                )
            if isinstance(user, dict) and "password" in user:
                user = {k: v for k, v in user.items() if k != "password"}
            self.on_signup_success(user)
        except Exception as e:
            self.lbl_error.configure(text=str(e))

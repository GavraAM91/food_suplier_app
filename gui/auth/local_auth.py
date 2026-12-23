from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

try:
    import bcrypt
except Exception:  # pragma: no cover
    bcrypt = None


class LocalAuthStore:
    def __init__(self, folder_data: str | None = None):
        root = Path(__file__).resolve().parents[2]
        self.folder = Path(folder_data) if folder_data else root / "data"
        self.folder.mkdir(parents=True, exist_ok=True)
        self.path = self.folder / "users.json"
        self._ensure_seed()

    def _hash(self, password: str) -> str:
        if bcrypt is None:
            return f"plain:{password}"
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def _verify(self, password: str, password_hash: str) -> bool:
        if password_hash.startswith("plain:"):
            return password_hash[6:] == password
        if bcrypt is None:
            return False
        try:
            return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except Exception:
            return False

    def _load(self) -> list[dict]:
        if not self.path.exists():
            return []
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _save(self, users: list[dict]) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=2)

    def _ensure_seed(self) -> None:
        users = self._load()
        wanted = {
            "dika@octa.food": {
                "user_id": "CUS001",
                "name": "Dika",
                "email": "dika@octa.food",
                "password": self._hash("dika123"),
                "phone": "081234567890",
                "role": "customer",
                "address": "Jl. Dika No. 1",
                "saldo": 2_000_000,
            },
            "okta@octa.food": {
                "user_id": "SEL001",
                "name": "Okta",
                "email": "okta@octa.food",
                "password": self._hash("okta123"),
                "phone": "081298765432",
                "role": "seller",
                "address": "Gudang Okta Pusat",
                "saldo": 0,
            },
        }
        by_email = {str(u.get("email", "")).lower(): u for u in users}
        changed = False
        for email, row in wanted.items():
            if email not in by_email:
                users.append(row)
                changed = True
            else:
                # pastikan nama/role akun utama benar
                u = by_email[email]
                if u.get("name") in (None, "", "Customer Demo", "Seller Demo") or u.get("role") != row["role"]:
                    u["name"] = row["name"]
                    u["role"] = row["role"]
                    u["password"] = row["password"]
                    u["address"] = row["address"]
                    changed = True
        if not users:
            users = list(wanted.values())
            changed = True
        if changed:
            self._save(users)

    def login(self, email: str, password: str) -> dict:
        email_n = email.strip().lower()
        for u in self._load():
            if str(u.get("email", "")).lower() == email_n:
                if not self._verify(password, str(u.get("password", ""))):
                    raise ValueError("Password salah!")
                return {k: v for k, v in u.items() if k != "password"}
        raise ValueError("Email tidak ditemukan! Silakan buat akun terlebih dahulu."    )

    def signup(
        self,
        nama: str,
        email: str,
        password: str,
        phone: str,
        role: str,
        address: str,
    ) -> dict:
        users = self._load()
        email_n = email.strip().lower()
        for u in users:
            if str(u.get("email", "")).lower() == email_n:
                raise ValueError(f"Email : {email} Sudah Terdaftar!")

        role_n = role.strip().lower()
        if role_n not in ("customer", "seller", "admin", "supplier"):
            raise ValueError("Role tidak valid.")

        prefix = "CUS" if role_n == "customer" else "SEL" if role_n == "seller" else "USR"
        user = {
            "user_id": f"{prefix}{uuid.uuid4().hex[:6].upper()}",
            "name": nama.strip(),
            "email": email_n,
            "password": self._hash(password),
            "phone": phone or "-",
            "role": role_n,
            "address": address or "-",
            "saldo": 2_000_000 if role_n == "customer" else 0,
        }
        users.append(user)
        self._save(users)
        return {k: v for k, v in user.items() if k != "password"}

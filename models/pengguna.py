from abc import ABC, abstractmethod

ROLE_VALID = ["customer", "admin", "seller", "supplier"]


class Pengguna(ABC):
    def __init__(self, nama, email, password, role):
        self.nama = nama
        self.email = email
        self.__password = password

        role_norm = str(role).strip().lower()
        if role_norm not in ROLE_VALID:
            raise ValueError(f"Role tidak valid. Pilih salah satu: {ROLE_VALID}")
        self.role = role_norm

    # email
    @property
    def email(self):
        return self._email

    # new email
    @email.setter
    def email(self, email_baru: str):
        if "@" in email_baru:
            self._email = email_baru
        else:
            raise ValueError("Format email tidak valid")

    # password
    def check_password(self, password_input: str) -> bool:
        return self.__password == password_input

    def ubah_password(self, password_lama: str, password_baru: str):
        if self.check_password(password_lama):
            self.__password = password_baru
            print("Password berhasil diubah.")
        else:
            raise ValueError("Password lama salah!")

    # info profil
    @abstractmethod
    def info_profil(self):
        pass
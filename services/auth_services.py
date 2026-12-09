from models.pengguna import ROLE_VALID
from repositories import UserRepository
from utils.validasi import validasi_email, validasi_nama_pengguna, validasi_password


class Authentication:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository
        self.user_aktif: dict | None = None

    # signup
    def signup(self, nama: str, email: str, password: str, phone: str, role: str, address: str):
        validasi_nama_pengguna(nama)
        validasi_email(email)
        validasi_password(password)

        role_norm = str(role).strip().lower()
        if role_norm not in ROLE_VALID:
            raise ValueError(f"Role Tidak Valid, pilih salah satu : {ROLE_VALID}")

        if self.user_repository.cari_dengan_email(email):
            raise ValueError(f"Email : {email} Sudah Terdaftar! ")

        affected = self.user_repository.tambah_pengguna(
            nama=nama,
            email=email,
            password=password,
            role=role_norm,
            address=address,
            phone=phone,
        )
        if affected <= 0:
            raise RuntimeError("Gagal mendaftarkan pengguna baru.")
    
        return self.user_repository.cari_dengan_email(email)

    # login
    def login(self, email: str, password: str) -> dict:
        validasi_email(email)
        validasi_password(password)

        user = self.user_repository.cari_dengan_email(email)
        if not user:
            raise ValueError("Email tidak ditemukan! Silakan buat akun terlebih dahulu.")

        if not self.user_repository.verifiy_password(password, user["password"]):
            raise ValueError("Password salah!")

        self.user_aktif = {k: v for k, v in user.items() if k != "password"}
        return self.user_aktif

    # logout
    def logout(self):
        self.user_aktif = None

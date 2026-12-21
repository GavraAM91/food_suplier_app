import uuid
import bcrypt
from storage.database import Database as DB


class UserRepository:
    def __init__(self):
        pass

    # hash password
    @staticmethod
    def hash_password(password: str) -> str:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    # check password
    @staticmethod
    def verifiy_password(password: str, password_hash: str) -> bool:
        if not password_hash:
            return False
        if password_hash.startswith(("$2a$", "$2b$", "$2y$")):
            return bcrypt.checkpw(
                password.encode("utf-8"),
                password_hash.encode("utf-8"),
            )
        return password == password_hash

    # generate user_id unik
    @staticmethod
    def _generate_user_id() -> str:
        return f"USR-{uuid.uuid4().hex[:8].upper()}"

    # cari by email
    def cari_dengan_email(self, email: str) -> dict | None:
        query = "SELECT * FROM users WHERE email = %s"
        return DB.select_one(query, (email,))

    # cari by id
    def cari_dengan_id(self, id_user: str) -> dict | None:
        query = "SELECT * FROM users WHERE user_id = %s"
        return DB.select_one(query, (id_user,))

    # tambah user
    def tambah_pengguna(
        self,
        nama: str,
        email: str,
        password: str,
        role: str,
        address: str,
        phone: str,
        user_id: str | None = None,
    ) -> int:
        hashed_password = self.hash_password(password)
        uid = user_id or self._generate_user_id()

        query = """
            INSERT INTO users (user_id, name, email, password, role, address, phone)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        return DB.execute(query, (uid, nama, email, hashed_password, role.lower(), address, phone))

    # check all user
    def check_semua_pengguna(self) -> list[dict]:
        query = "SELECT user_id, name, email, role, address, phone, created_at FROM users ORDER BY created_at DESC"
        return DB.select(query)

    # update profil customer (nama, email, phone) tanpa mengubah password
    def update_profil(self, id_user: str, nama: str, email: str, phone: str) -> int:
        query = """
            UPDATE users
            SET name = %s, email = %s, phone = %s
            WHERE user_id = %s
        """
        return DB.execute(query, (nama, email, phone, id_user))

    # update alamat akun customer
    def update_alamat(self, id_user: str, address: str) -> int:
        query = "UPDATE users SET address = %s WHERE user_id = %s"
        return DB.execute(query, (address, id_user))

    # update saldo customer (memerlukan kolom saldo pada tabel users)
    def update_saldo(self, id_user: str, saldo_baru: float) -> int:
        query = "UPDATE users SET saldo = %s WHERE user_id = %s"
        return DB.execute(query, (saldo_baru, id_user))

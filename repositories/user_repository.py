from storage.database import Database as DB
import bcrypt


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
        return bcrypt.checkpw(
            password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )

    # cari by email
    def cari_dengan_email(self, email: str) -> dict | None:
        query = "SELECT * FROM users WHERE email = %s"
        return DB.select_one(query, (email,))

    # cari by id
    def cari_dengan_id(self, id_user: str) -> dict | None:
        query = "SELECT * FROM users WHERE user_id = %s"
        return DB.select_one(query, (id_user,))

    # tambah user
    def tambah_pengguna(self, nama: str, email: str, password: str, role: str, address: str, phone: str) -> int:
        hashed_password = self.hash_password(password)

        query = "INSERT INTO users (name, email, password, role, address, phone) VALUES (%s, %s, %s, %s, %s, %s)"
        return DB.execute(query, (nama, email, hashed_password, role, address, phone))

    # check all user
    def check_semua_pengguna(self) -> list[dict]:
        query = "SELECT user_id, name, email, role, address, phone FROM users"
        return DB.select(query)

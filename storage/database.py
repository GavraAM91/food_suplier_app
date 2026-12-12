import os
from contextlib import contextmanager
from dotenv import load_dotenv

try:
    import psycopg2 as pdb
    from psycopg2.extras import RealDictCursor
except ImportError:
    pdb = None
    RealDictCursor = None

load_dotenv()


class Database:
    CONFIG = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "5432")),
        "dbname": os.getenv("DB_NAME", "db_octa_food"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", ""),
    }

    @classmethod
    def is_available(cls) -> bool:
        if pdb is None:
            return False
        try:
            conn = cls.connect()
            conn.close()
            return True
        except Exception:
            return False

    @classmethod
    def connect(cls):
        if pdb is None:
            raise ConnectionError("Driver psycopg2 belum terinstal.")
        return pdb.connect(**cls.CONFIG)

    @classmethod
    @contextmanager
    def transaction(cls):
        conn = cls.connect()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                yield conn, cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @classmethod
    def select(cls, query: str, params: tuple = ()) -> list[dict]:
        with cls.connect() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]

    @classmethod
    def select_one(cls, query: str, params: tuple = ()) -> dict | None:
        with cls.connect() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                row = cursor.fetchone()
                return dict(row) if row else None

    @classmethod
    def execute(cls, query: str, params: tuple = ()) -> int:
        with cls.connect() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                conn.commit()
                return cursor.rowcount

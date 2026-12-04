import psycopg2 as pdb
from psycopg2.extras import RealDictCursor

class Database:
    CONFIG = {
        "host": "localhost",
        "port": 5432,
        "dbname": "db_octa_food",
        "user": "postgres",
        "password": "postgreGavra"
    }

    @classmethod
    def connect(cls):
        return pdb.connect(**cls.CONFIG)

    @classmethod
    def select(cls, query:str, params: tuple = ()) -> list[dict]:
        with cls.connect() as conn:
            with conn.cursor(cursor_factory = RealDictCursor) as cursor:
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]

    @classmethod
    def select_one(cls, query:str, params:tuple = ()) -> dict | None:
        with cls.connect() as conn:
            with conn.cursor(cursor_factory = RealDictCursor) as cursor:
                cursor.execute(query, params)
                row = cursor.fetchone()
                return dict(row) if row else None

    @classmethod
    def execute(cls, query:str, params:tuple = ()) -> int:
        with cls.connect() as conn:
            with conn.cursor(cursor_factory = RealDictCursor) as cursor:
                cursor.execute(query, params)
                conn.commit()
                return cursor.rowcount
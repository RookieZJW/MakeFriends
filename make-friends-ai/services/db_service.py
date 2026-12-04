import pymysql
import pymysql.cursors
from contextlib import contextmanager
from config import get_settings

settings = get_settings()


@contextmanager
def get_db():
    conn = pymysql.connect(
        host=settings.MYSQL_HOST,
        port=settings.MYSQL_PORT,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
        database=settings.MYSQL_DATABASE,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )
    try:
        yield conn
    finally:
        conn.close()


def query_one(sql: str, args: tuple = None) -> dict | None:
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchone()


def query_all(sql: str, args: tuple = None) -> list:
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()


def execute(sql: str, args: tuple = None) -> int:
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.lastrowid
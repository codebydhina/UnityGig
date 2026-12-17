
import os
import mysql.connector
from mysql.connector import pooling
from config import Config

_pool = None


def init_db_pool():
    global _pool

    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="unitygig_pool",
            pool_size=int(os.getenv("DB_POOL_SIZE", "3")),
            pool_reset_session=True,
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset="utf8mb4",
            collation="utf8mb4_unicode_ci",
            autocommit=False,
            connection_timeout=10,
        )

    return _pool


def get_db_connection():
    pool = init_db_pool()
    return pool.get_connection()


def query_one(sql, params=None):
    conn = get_db_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        return cursor.fetchone()

    finally:
        if cursor:
            cursor.close()
        conn.close()


def query_all(sql, params=None):
    conn = get_db_connection()
    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        return cursor.fetchall()

    finally:
        if cursor:
            cursor.close()
        conn.close()


def execute_write(sql, params=None):
    conn = get_db_connection()
    cursor = None

    try:
        cursor = conn.cursor()
        cursor.execute(sql, params or ())
        conn.commit()

        return cursor.lastrowid

    except Exception:
        conn.rollback()
        raise

    finally:
        if cursor:
            cursor.close()
        conn.close()

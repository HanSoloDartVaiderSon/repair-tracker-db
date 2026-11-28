# -*- coding: utf-8 -*-
"""
Доступ к данным «Учёт заявок на ремонт бытовой техники».

Режимы:
  * MySQL — включите DB_USE_MYSQL=1 в backend/.env. Требует установленный
    MySQL и созданную базу (db/schema.sql). Использует PyMySQL.
  * По умолчанию — автономный в-memory режим (см. store.py), подключение
    к базе данных НЕ требуется. Весь API продолжает работать.

Сигнатуры единые для обоих режимов:
  * dict_rows(conn, sql, params=None) -> list[dict]
  * execute(conn, sql, params=None) -> (affected_rows, last_insert_id)
"""
import os
import threading

USE_MYSQL = os.getenv("DB_USE_MYSQL", "0") == "1"

if USE_MYSQL:
    import pymysql

    DB_CONFIG = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "repair_tracker"),
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor,
        "autocommit": True,
    }

_db_lock = threading.RLock()


def get_connection():
    """Возвращает новое подключение к MySQL."""
    if not USE_MYSQL:
        raise RuntimeError("MySQL выключен. Задайте DB_USE_MYSQL=1 в backend/.env.")
    return pymysql.connect(**DB_CONFIG)


def dict_rows(conn, sql, params=None):
    """Выполняет SELECT и возвращает список словарей."""
    with conn.cursor() as cur:
        cur.execute(sql, params or ())
        return cur.fetchall()


def execute(conn, sql, params=None):
    """Выполняет INSERT/UPDATE/DELETE, возвращает (affected, last_id)."""
    with conn.cursor() as cur:
        affected = cur.execute(sql, params or ())
        last_id = cur.lastrowid
    conn.commit()
    return affected, last_id
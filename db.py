# -*- coding: utf-8 -*-
"""
Подключение к базе данных MySQL через MySQL Connector/Python.

Параметры приходят из .env (MYSQL_*, DB_HOST, DB_PORT, SECRET_KEY) —
см. файл .env.example. Пароли и секреты в Git не публикуются.
"""

import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return mysql.connector.connect(
        host=os.environ['DB_HOST'],
        port=int(os.environ['DB_PORT']),
        user=os.environ['MYSQL_USER'],
        password=os.environ['MYSQL_PASSWORD'],
        database=os.environ['MYSQL_DATABASE'],
        charset='utf8mb4',
    )


if __name__ == '__main__':
    with get_connection() as conn:
        print('MySQL connected:', conn.is_connected())
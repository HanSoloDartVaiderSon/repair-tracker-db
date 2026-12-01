# -*- coding: utf-8 -*-
"""
Создание учётной записи пользователя (безопасный способ).
Пример использования:
    python seed_users.py
Роль выбирается интерактивно (client / operator / master / manager).
Пароль хешируется через werkzeug, в открытом виде не хранится.
Запускается ответственным оператором/администратором вне публичной формы.
"""

from getpass import getpass

from werkzeug.security import generate_password_hash

from db import get_connection

role = input('Role code (client/operator/master/manager): ').strip()
login = input('Login: ').strip()
name = input('Full name: ').strip()
phone = input('Phone: ').strip()
password = getpass('Password: ')

with get_connection() as conn:
    with conn.cursor(dictionary=True) as cur:
        cur.execute('SELECT id FROM roles WHERE code=%s', (role,))
        row = cur.fetchone()
        if not row or not login or not name or len(password) < 8:
            raise ValueError('Check role, name, login and password (min 8 chars)')
        cur.execute(
            'INSERT INTO users (role_id, login, full_name, phone, password_hash) '
            'VALUES (%s, %s, %s, %s, %s)',
            (row['id'], login, name, phone, generate_password_hash(password)))
        conn.commit()
        print('Пользователь создан:', login)
# -*- coding: utf-8 -*-
"""
Импорт данных заказчика из файлов import (папка import/) в базу repair_db.

Файлы:
  import/Пользователи.csv   (userID; fio; phone; login; password; type)
  import/Заявки.csv         (requestID; startDate; homeTechType; homeTechModel;
                             problemDescryption; requestStatus; completionDate;
                             repairParts; masterID; clientID)
  import/Комментарии.csv    (commentID; message; masterID; requestID)

Логика переноса:
  * Роли справочника отображаются по текстовому типу из файла
    (Заказчик->client, Оператор->operator, Мастер->master, Менеджер->manager).
  * Вид техники и модель заявки сводятся в справочники equipment_types
    и equipment_models (в 3НФ вид/модель не дублируются в заявке).
  * Статус заявки отображается по тексту из файла.
  * Модель техники записывается прямо в поле заявки как text (for отчёта).
  * Пароли хешируются через werkzeug (не хранятся в открытом виде).

Запуск: python import/import_data.py  (после создания схемы sql/schema.sql)
Не создаёт и не удаляет таблицы — работает только с существующей схемой.
"""

import csv
import os
from datetime import datetime

from werkzeug.security import generate_password_hash

# Разрешаем запуск как из корня проекта, так и из папки import/.
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import get_connection  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

ROLE_BY_TYPE = {
    'Заказчик': 'client',
    'Оператор': 'operator',
    'Мастер': 'master',
    'Менеджер': 'manager',
}

STATUS_BY_TEXT = {
    'Новая заявка': 'new',
    'В процессе ремонта': 'in_progress',
    'Ожидание запчастей': 'waiting_parts',
    'Готова к выдаче': 'ready',
}


def read_rows(name):
    """Читает CSV из папки import/ (разделитель ';', кодировка utf-8)."""
    path = os.path.join(HERE, name)
    with open(path, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh, delimiter=';'))


def to_date(value):
    """'2023-06-06' -> date либо None для пустых/'-'/'null'."""
    if not value:
        return None
    v = value.strip().lower()
    if v in ('', '-', 'null', 'none'):
        return None
    try:
        return datetime.strptime(v[:10], '%Y-%m-%d').date()
    except ValueError:
        return None


def to_time(value):
    """Короткая дата -> полночь (datetime), иначе None."""
    d = to_date(value)
    return datetime.combine(d, datetime.min.time()) if d else None


class ImportError_(Exception):
    pass


def import_all(conn):
    cur = conn.cursor(dictionary=True)

    def scalar(sql, params):
        cur.execute(sql, params)
        row = cur.fetchone()
        return row[list(row)[0]] if row else None

    def query_list(sql):
        cur.execute(sql)
        return cur.fetchall()

    # --- Справочники: роли, статусы, типы/модели техники, неисправности ---
    role_ids = {r['code']: r['id'] for r in query_list('SELECT id, code FROM roles')}
    status_ids = {s['code']: s['id'] for s in query_list('SELECT id, code FROM statuses')}
    type_ids = {t['name']: t['id'] for t in query_list('SELECT id, name FROM equipment_types')}
    fault_ids = {f['name']: f['id'] for f in query_list('SELECT id, name FROM fault_types')}

    def ensure_role(code):
        if code not in role_ids:
            cur.execute('INSERT INTO roles (code, name) VALUES (%s, %s)', (code, code))
            role_ids[code] = cur.lastrowid
        return role_ids[code]

    def ensure_status(code):
        if code not in status_ids:
            cur.execute('INSERT INTO statuses (code, name) VALUES (%s, %s)', (code, code))
            status_ids[code] = cur.lastrowid
        return status_ids[code]

    def ensure_type(name):
        if name not in type_ids:
            cur.execute('INSERT INTO equipment_types (name) VALUES (%s)', (name,))
            type_ids[name] = cur.lastrowid
        return type_ids[name]

    def ensure_model(type_id, name):
        cur.execute('SELECT id FROM equipment_models WHERE type_id=%s AND name=%s',
                    (type_id, name))
        row = cur.fetchone()
        if row:
            return row['id']
        cur.execute('INSERT INTO equipment_models (type_id, name) VALUES (%s, %s)',
                    (type_id, name))
        return cur.lastrowid

    def ensure_fault(name):
        name = (name or 'Другое').strip() or 'Другое'
        if name not in fault_ids:
            cur.execute('INSERT INTO fault_types (name) VALUES (%s)', (name,))
            fault_ids[name] = cur.lastrowid
        return fault_ids[name]

    # --- Пользователи ---
    user_rows = read_rows('Пользователи.csv')
    user_id_map = {}
    for u in user_rows:
        role_code = ROLE_BY_TYPE.get(u['type'], 'client')
        role_id = ensure_role(role_code)
        password = u['password'] or 'change_me'
        cur.execute(
            'INSERT INTO users (role_id, full_name, phone, login, password_hash) '
            'VALUES (%s, %s, %s, %s, %s)',
            (role_id, u['fio'], u['phone'], u['login'], generate_password_hash(password)))
        new_id = cur.lastrowid
        user_id_map[int(u['userID'])] = new_id
        print(f'Пользователь: {u["login"]} ({u["type"]}) -> id {new_id}')

    # --- Заявки ---
    req_rows = read_rows('Заявки.csv')
    req_id_map = {}
    for r in req_rows:
        type_name = r['homeTechType'] or 'Другое'
        model_name = r['homeTechModel'] or 'Не указана'
        type_id = ensure_type(type_name)
        model_id = ensure_model(type_id, model_name)
        status_code = STATUS_BY_TEXT.get(r['requestStatus'], 'new')
        status_id = ensure_status(status_code)
        fault_id = ensure_fault(None)  # тип неисправности не задан в файле -> Другое

        client_id = user_id_map.get(int(r['clientID'])) if r['clientID'] not in ('', 'null') else None
        if client_id is None:
            raise ValueError(f'Заявка {r["requestID"]}: нет валидного clientID')
        master_id = user_id_map.get(int(r['masterID'])) if r['masterID'] not in ('', 'null') else None

        created = to_time(r['startDate']) or datetime.now()
        completed = to_time(r['completionDate'])

        cur.execute(
            'INSERT INTO requests (request_number, created_at, model_id, client_id, '
            'master_id, status_id, fault_type_id, description, completed_at, work_report) '
            'VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)',
            (str(r['requestID']), created, model_id,
             client_id,  # клиент обязателен: проверяется выше, fallback не нужен
             master_id, status_id, fault_id, r['problemDescryption'],
             completed, None if not r['repairParts'] else r['repairParts']))
        new_id = cur.lastrowid
        req_id_map[int(r['requestID'])] = new_id
        print(f'Заявка: {r["requestID"]} ({r["requestStatus"]}) -> id {new_id}')

        # Запчасть из строки repairParts -> имя строки в request_parts (qty=1)
        if r['repairParts']:
            cur.execute(
                'INSERT INTO request_parts (request_id, name, quantity) VALUES (%s, %s, %s)',
                (new_id, r['repairParts'], 1))

    # --- Комментарии ---
    for c in read_rows('Комментарии.csv'):
        req_id = req_id_map.get(int(c['requestID']))
        author_id = user_id_map.get(int(c['masterID']))
        if req_id is None or author_id is None:
            print(f'Пропущен комментарий {c["commentID"]}: нет связи')
            continue
        cur.execute(
            'INSERT INTO comments (request_id, author_id, body) VALUES (%s, %s, %s)',
            (req_id, author_id, c['message']))
        print(f'Комментарий: {c["commentID"]}')

    conn.commit()


if __name__ == '__main__':
    import_all(get_connection())
    print('Импорт завершён успешно.')
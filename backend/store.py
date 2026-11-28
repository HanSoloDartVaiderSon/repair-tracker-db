# -*- coding: utf-8 -*-
"""
Хранимая в памяти реляционная модель (автономный режим, без MySQL).

Этот модуль позволяет запускать всё приложение БЕЗ подключения к базе данных.
Структура таблиц и связей полностью повторяет db/schema.sql (3НФ), поэтому
логика API и формат ответов идентичны версии с MySQL.

Переключатель на настоящую БД: задайте DB_USE_MYSQL=1 в backend/.env —
эндпоинты при этом не меняются.
"""
from datetime import datetime, timedelta
from threading import RLock

# Справочники
ROLES = [
    {"id": 1, "name": "Администратор"},
    {"id": 2, "name": "Диспетчер"},
    {"id": 3, "name": "Мастер"},
    {"id": 4, "name": "Менеджер"},
]

REQUEST_STATUSES = [
    {"id": 1, "cache_code": "NEW",       "name": "Новая"},
    {"id": 2, "cache_code": "WORK",      "name": "В работе"},
    {"id": 3, "cache_code": "DONE",      "name": "Выполнена"},
    {"id": 4, "cache_code": "CANCELLED", "name": "Отменена"},
]

APPLIANCE_TYPES = [
    {"id": 1, "name": "Холодильник"},
    {"id": 2, "name": "Стиральная машина"},
    {"id": 3, "name": "Плита"},
    {"id": 4, "name": "Телевизор"},
    {"id": 5, "name": "Посудомоечная машина"},
]

# Основные таблицы (аналог db/seed_data.sql)
USERS = [
    {"id": 1, "login": "admin",      "password_hash": "hash:admin",      "full_name": "Админов Админ Админович",        "role_id": 1},
    {"id": 2, "login": "dispatcher", "password_hash": "hash:dispatcher",  "full_name": "Диспетчерова Дарья Диспетчеровна",  "role_id": 2},
    {"id": 3, "login": "master1",    "password_hash": "hash:master",      "full_name": "Мастеров Максим Мастерович",      "role_id": 3},
    {"id": 4, "login": "manager",    "password_hash": "hash:manager",     "full_name": "Менеджерова Мария Менеджеровна", "role_id": 4},
]

MASTERS = [
    {"id": 1, "user_id": 3, "specialization": "Холодильная техника, стиральные машины"},
]

CLIENTS = [
    {"id": 1, "last_name": "Иванов",   "first_name": "Иван",   "middle_name": "Иванович",   "phone": "+7 (900) 111-22-33", "email": "ivanov@example.ru",  "address": "г. Москва, ул. Ленина, д. 1, кв. 5"},
    {"id": 2, "last_name": "Петрова", "first_name": "Ольга", "middle_name": "Сергеевна", "phone": "+7 (901) 222-33-44", "email": "petrova@example.ru", "address": "г. Москва, ул. Гагарина, д. 10, кв. 2"},
    {"id": 3, "last_name": "Сидоров", "first_name": "Павел", "middle_name": "Андреевич", "phone": "+7 (902) 333-44-55", "email": "sidorov@example.ru", "address": "г. Москва, ул. Центральная, д. 3, кв. 18"},
]

APPLIANCES = [
    {"id": 1, "client_id": 1, "appliance_type_id": 1, "brand": "LG",      "model": "GC-B509", "serial_number": "LX1111", "warranty_end": "2025-05-01"},
    {"id": 2, "client_id": 2, "appliance_type_id": 2, "brand": "Bosch",   "model": "WHA200",  "serial_number": "BX2222", "warranty_end": "2024-10-01"},
    {"id": 3, "client_id": 3, "appliance_type_id": 4, "brand": "Samsung", "model": "UE-50",   "serial_number": "SH3333", "warranty_end": None},
    {"id": 4, "client_id": 1, "appliance_type_id": 3, "brand": "Gorenje", "model": "EC51",    "serial_number": "GR4444", "warranty_end": "2026-01-01"},
]

SERVICES = [
    {"id": 1, "name": "Замена компрессора",                 "price": 4500.0},
    {"id": 2, "name": "Заправка фреона",                    "price": 2500.0},
    {"id": 3, "name": "Ремонт электронного модуля",       "price": 3200.0},
    {"id": 4, "name": "Замена подшипника",                  "price": 3800.0},
    {"id": 5, "name": "Диагностика",                        "price": 500.0},
    {"id": 6, "name": "Замена подсветки",                   "price": 2000.0},
]

# Заявки: даты рассчитываются относительно момента запуска (как NOW() - INTERVAL).
_requests = [
    {"id": 1, "client_id": 1, "appliance_id": 1, "status_id": 3, "master_id": 1, "created_at": None, "planned_start": None, "start_repair": None, "finish_repair": None, "description": "Холодильник не морозит."},
    {"id": 2, "client_id": 2, "appliance_id": 2, "status_id": 3, "master_id": 1, "created_at": None, "planned_start": None, "start_repair": None, "finish_repair": None, "description": "Шум при отжиме."},
    {"id": 3, "client_id": 3, "appliance_id": 3, "status_id": 2, "master_id": 1, "created_at": None, "planned_start": None, "start_repair": None, "finish_repair": None, "description": "Не горит экран."},
    {"id": 4, "client_id": 1, "appliance_id": 4, "status_id": 1, "master_id": None, "created_at": None, "planned_start": None, "start_repair": None, "finish_repair": None, "description": "Плита не включается."},
    {"id": 5, "client_id": 3, "appliance_id": 3, "status_id": 4, "master_id": None, "created_at": None, "planned_start": None, "start_repair": None, "finish_repair": None, "description": "Передумал ремонтировать."},
]

_REQUEST_SERVICES = [
    {"id": 1, "request_id": 1, "service_id": 1, "quantity": 1, "unit_price": 4500.0},
    {"id": 2, "request_id": 1, "service_id": 2, "quantity": 1, "unit_price": 2500.0},
    {"id": 3, "request_id": 1, "service_id": 5, "quantity": 1, "unit_price": 500.0},
    {"id": 4, "request_id": 2, "service_id": 4, "quantity": 1, "unit_price": 3800.0},
    {"id": 5, "request_id": 2, "service_id": 5, "quantity": 1, "unit_price": 500.0},
    {"id": 6, "request_id": 3, "service_id": 5, "quantity": 1, "unit_price": 500.0},
]

_now = datetime.now().replace(microsecond=0)
def _days(d): return _now - timedelta(days=d)
def _hours(h): return _now - timedelta(hours=h)

_created = {1: _days(12), 2: _days(8), 3: _days(3), 4: _hours(5), 5: _days(20)}
_start = {1: _days(11), 2: _days(7), 3: _days(2)}
_finish = {1: _days(10), 2: _days(6)}

for _r in _requests:
    _r["created_at"] = _created[_r["id"]]
    _r["start_repair"] = _start.get(_r["id"])
    _r["finish_repair"] = _finish.get(_r["id"])


class Store:
    """Потокобезопасное in-memory хранилище, повторяющее схему MySQL."""

    def __init__(self):
        self.lock = RLock()
        self.roles = [dict(r) for r in ROLES]
        self.statuses = [dict(s) for s in REQUEST_STATUSES]
        self.appliance_types = [dict(t) for t in APPLIANCE_TYPES]
        self.users = [dict(u) for u in USERS]
        self.masters = [dict(m) for m in MASTERS]
        self.clients = [dict(c) for c in CLIENTS]
        self.appliances = [dict(a) for a in APPLIANCES]
        self.services = [dict(s) for s in SERVICES]
        self.requests = [dict(r) for r in _requests]
        self.request_services = [dict(rs) for rs in _REQUEST_SERVICES]
        self._seq = {
            "user": 100, "master": 100, "client": 100,
            "appliance": 100, "service": 100,
            "request": 100, "request_service": 100,
        }

    def next_id(self, table):
        with self.lock:
            self._seq[table] += 1
            return self._seq[table]

    def get_user_by_login(self, login):
        with self.lock:
            for u in self.users:
                if u["login"] == login:
                    return dict(u)
        return None

    def get_by_id(self, table, row_id):
        with self.lock:
            for r in getattr(self, table):
                if r["id"] == row_id:
                    return dict(r)
        return None

    def list(self, table):
        with self.lock:
            return [dict(r) for r in getattr(self, table)]


store = Store()
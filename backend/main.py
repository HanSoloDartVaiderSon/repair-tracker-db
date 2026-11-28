# -*- coding: utf-8 -*-
"""
Главный модуль FastAPI-бекенда «Учёт заявок на ремонт бытовой техники».

Режимы работы:
  1. Автономный (по умолчанию) — данные лежат в in-memory хранилище (backend/store.py),
     подключение к базе данных НЕ требуется. Достаточно установить зависимости и запустить.
  2. MySQL — опционально. Задайте DB_USE_MYSQL=1 в backend/.env. Тогда используется
     прямое подключение к MySQL через PyMySQL (схема в db/schema.sql).

Эндпоинты реализуют принципы REST и корректно классифицируют коды ответов:
  200/201/204 — успех; 400 — ошибка валидации; 404 — не найдено;
  409 — конфликт (дубликат/нарушение целостности); 422 — невалидное тело;
  500 — внутренняя ошибка.

Модуль 4: таблица users + роли/уровни доступа.
Модуль 5: заявки, справочники, жизненный цикл статусов, отчёты.
"""
import os
import re
from datetime import datetime

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import store as mem
import db as dblib

# ---------------------------------------------------------------------------
# Выбор источника данных: автономный (in-memory) или MySQL.
# ---------------------------------------------------------------------------
USE_MYSQL = os.getenv("DB_USE_MYSQL", "0") == "1"

app = FastAPI(
    title="Учёт заявок на ремонт бытовой техники",
    description="API для приёма и учёта заявок на ремонт, справочников, "
                "пользователей и отчётов. По умолчанию работает автономно (in-memory), "
                "без подключения к базе данных.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Регулярка дат (заодно покрывает CHK на уровне API).
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}([T ]\d{2}:\d{2}(:\d{2})?)?$")
ALLOWED_STATUSES = {"NEW", "WORK", "DONE", "CANCELLED"}


class UserIn(BaseModel):
    login: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=4, max_length=128)
    full_name: str = Field(min_length=2, max_length=128)
    role_id: int


class ServiceIn(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    price: float = Field(ge=0)


class ClientIn(BaseModel):
    last_name: str = Field(min_length=1, max_length=64)
    first_name: str = Field(min_length=1, max_length=64)
    middle_name: str | None = None
    phone: str = Field(min_length=5, max_length=32)
    email: str | None = None
    address: str | None = None


class ApplianceIn(BaseModel):
    client_id: int
    appliance_type_id: int
    brand: str = Field(min_length=1, max_length=64)
    model: str | None = None
    serial_number: str | None = None
    warranty_end: str | None = None


class RequestIn(BaseModel):
    client_id: int
    appliance_id: int
    description: str | None = None
    master_id: int | None = None
    planned_start: str | None = None


class StatusIn(BaseModel):
    status: str


# ---------------------------------------------------------------------------
# Специфичные для in-memory операторы
# ---------------------------------------------------------------------------
def _seq_next(table):
    return mem.store.next_id(table)


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------
def _must_exist(table, row_id, what="запись"):
    """Проверить существование записи, иначе 404."""
    if USE_MYSQL:
        row = dblib.dict_rows(_mysql_conn(), f"SELECT id FROM {table} WHERE id=%s", (row_id,))
    else:
        row = mem.store.get_by_id(table, row_id)
    if not row:
        raise HTTPException(404, f"{what.capitalize()} с id={row_id} не найден.")


def _mysql_conn():
    return dblib.get_connection()


# ---------------------------------------------------------------------------
# Справочники
# ---------------------------------------------------------------------------
@app.get("/api/health", tags=["system"])
def health():
    return {"status": "ok"}


@app.get("/api/roles", tags=["system"])
def list_roles():
    if USE_MYSQL:
        return dblib.dict_rows(_mysql_conn(), "SELECT id, name FROM role ORDER BY id")
    return mem.store.roles


@app.get("/api/statuses", tags=["system"])
def list_statuses():
    if USE_MYSQL:
        return dblib.dict_rows(
            _mysql_conn(), "SELECT id, cache_code AS code, name FROM request_status ORDER BY id")
    return [{"id": s["id"], "code": s["cache_code"], "name": s["name"]}
            for s in mem.store.statuses]


@app.get("/api/appliance-types", tags=["system"])
def list_appliance_types():
    if USE_MYSQL:
        return dblib.dict_rows(_mysql_conn(), "SELECT id, name FROM appliance_type ORDER BY name")
    return mem.store.appliance_types


# ---------------------------------------------------------------------------
# Пользователи (модуль 4: таблица users, роли/доступ)
# ---------------------------------------------------------------------------
@app.get("/api/users", tags=["users"])
def list_users():
    if USE_MYSQL:
        conn = _mysql_conn()
        return dblib.dict_rows(
            conn,
            "SELECT u.id, u.login, u.full_name, r.name AS role "
            "FROM user u JOIN role r ON r.id=u.role_id ORDER BY u.id",
        )
    return [
        {"id": u["id"], "login": u["login"], "full_name": u["full_name"],
         "role": _role_name(u["role_id"])}
        for u in mem.store.users
    ]


def _role_name(role_id):
    for r in mem.store.roles:
        if r["id"] == role_id:
            return r["name"]
    return None


@app.post("/api/users", status_code=status.HTTP_201_CREATED, tags=["users"])
def create_user(data: UserIn):
    if USE_MYSQL:
        return _create_user_mysql(data)
    # in-memory
    _must_exist("roles", data.role_id, "роль")
    if mem.store.get_user_by_login(data.login):
        raise HTTPException(409, f"Пользователь с логином «{data.login}» уже существует.")
    new_id = _seq_next("user")
    mem.store.users.append({
        "id": new_id, "login": data.login,
        "password_hash": f"hash:{data.password}",
        "full_name": data.full_name, "role_id": data.role_id,
    })
    return {"id": new_id, "login": data.login, "full_name": data.full_name,
            "role": _role_name(data.role_id)}


def _create_user_mysql(data):
    conn = _mysql_conn()
    _must_exist("role", data.role_id, "роль")
    try:
        _, last_id = dblib.execute(
            conn,
            "INSERT INTO user(login, password_hash, full_name, role_id) VALUES (%s,%s,%s,%s)",
            (data.login, f"hash:{data.password}", data.full_name, data.role_id),
        )
    except Exception as err:
        if "Duplicate" in str(err):
            raise HTTPException(409, f"Пользователь с логином «{data.login}» уже существует.")
        raise HTTPException(500, "Ошибка целостности данных базы.")
    row = dblib.dict_rows(
        conn,
        "SELECT u.id, u.login, u.full_name, r.name AS role "
        "FROM user u JOIN role r ON r.id=u.role_id WHERE u.id=%s", (last_id,),
    )
    return row[0]


@app.delete("/api/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["users"])
def delete_user(user_id: int):
    if USE_MYSQL:
        conn = _mysql_conn()
        affected, _ = dblib.execute(
            conn,
            "DELETE FROM user WHERE id=%s AND id NOT IN (SELECT user_id FROM master)",
            (user_id,),
        )
        if affected == 0:
            raise HTTPException(409, "Пользователь не найден или является мастером — удаление запрещено.")
        return None
    with mem.store.lock:
        user = mem.store.get_by_id("users", user_id)
        if not user:
            raise HTTPException(409, "Пользователь не найден или является мастером — удаление запрещено.")
        for m in mem.store.masters:
            if m["user_id"] == user_id:
                raise HTTPException(409, "Пользователь не найден или является мастером — удаление запрещено.")
        mem.store.users = [u for u in mem.store.users if u["id"] != user_id]
    return None


# ---------------------------------------------------------------------------
# Справочник услуг (CRUD)
# ---------------------------------------------------------------------------
@app.get("/api/services", tags=["services"])
def list_services():
    if USE_MYSQL:
        return dblib.dict_rows(_mysql_conn(), "SELECT id, name, price FROM service ORDER BY name")
    return mem.store.services


@app.post("/api/services", status_code=status.HTTP_201_CREATED, tags=["services"])
def create_service(data: ServiceIn):
    if USE_MYSQL:
        conn = _mysql_conn()
        try:
            _, last_id = dblib.execute(
                conn, "INSERT INTO service(name, price) VALUES (%s,%s)",
                (data.name, data.price))
        except Exception as err:
            if "Duplicate" in str(err):
                raise HTTPException(409, f"Услуга «{data.name}» уже существует.")
            raise HTTPException(500, "Ошибка сохранения услуги.")
        return dblib.dict_rows(conn, "SELECT id, name, price FROM service WHERE id=%s", (last_id,))[0]
    if any(s["name"] == data.name for s in mem.store.services):
        raise HTTPException(409, f"Услуга «{data.name}» уже существует.")
    new_id = _seq_next("service")
    mem.store.services.append({"id": new_id, "name": data.name, "price": data.price})
    return {"id": new_id, "name": data.name, "price": data.price}


@app.put("/api/services/{service_id}", tags=["services"])
def update_service(service_id: int, data: ServiceIn):
    if USE_MYSQL:
        conn = _mysql_conn()
        _must_exist("service", service_id, "услуга")
        dblib.execute(conn, "UPDATE service SET name=%s, price=%s WHERE id=%s",
                      (data.name, data.price, service_id))
        return dblib.dict_rows(conn, "SELECT id, name, price FROM service WHERE id=%s", (service_id,))[0]
    with mem.store.lock:
        for s in mem.store.services:
            if s["id"] == service_id:
                s["name"] = data.name
                s["price"] = data.price
                return {"id": s["id"], "name": s["name"], "price": s["price"]}
    raise HTTPException(404, "Услуга не найдена.")


@app.delete("/api/services/{service_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["services"])
def delete_service(service_id: int):
    if USE_MYSQL:
        conn = _mysql_conn()
        try:
            affected, _ = dblib.execute(conn, "DELETE FROM service WHERE id=%s", (service_id,))
        except Exception as err:
            if "foreign key" in str(err).lower():
                raise HTTPException(409, "Нельзя удалить услугу: она используется в заявках.")
            raise HTTPException(500, "Ошибка удаления.")
        if affected == 0:
            raise HTTPException(404, "Услуга не найдена.")
        return None
    with mem.store.lock:
        used = any(rs["service_id"] == service_id for rs in mem.store.request_services)
        if used:
            raise HTTPException(409, "Нельзя удалить услугу: она используется в заявках.")
        new_list = [s for s in mem.store.services if s["id"] != service_id]
        if len(new_list) == len(mem.store.services):
            raise HTTPException(404, "Услуга не найдена.")
        mem.store.services = new_list
    return None


# ---------------------------------------------------------------------------
# Клиенты и техника (модуль 5)
# ---------------------------------------------------------------------------
@app.get("/api/clients", tags=["clients"])
def list_clients():
    if USE_MYSQL:
        conn = _mysql_conn()
        return dblib.dict_rows(
            conn,
            "SELECT id, last_name, first_name, middle_name, phone, email, address "
            "FROM client ORDER BY last_name",
        )
    return mem.store.clients


@app.post("/api/clients", status_code=status.HTTP_201_CREATED, tags=["clients"])
def create_client(data: ClientIn):
    if USE_MYSQL:
        conn = _mysql_conn()
        _, last_id = dblib.execute(
            conn,
            "INSERT INTO client(last_name, first_name, middle_name, phone, email, address) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (data.last_name, data.first_name, data.middle_name, data.phone, data.email, data.address),
        )
        return dblib.dict_rows(conn, "SELECT * FROM client WHERE id=%s", (last_id,))[0]
    new_id = _seq_next("client")
    row = {"id": new_id, "last_name": data.last_name, "first_name": data.first_name,
           "middle_name": data.middle_name, "phone": data.phone, "email": data.email,
           "address": data.address}
    mem.store.clients.append(row)
    return row


@app.get("/api/appliances", tags=["clients"])
def list_appliances(client_id: int | None = None):
    if USE_MYSQL:
        conn = _mysql_conn()
        sql = ("SELECT a.id, a.client_id, a.brand, a.model, a.serial_number, a.warranty_end, "
               "t.name AS type_name FROM appliance a "
               "JOIN appliance_type t ON t.id=a.appliance_type_id")
        params = ()
        if client_id:
            sql += " WHERE a.client_id=%s"
            params = (client_id,)
        sql += " ORDER BY a.brand"
        return dblib.dict_rows(conn, sql, params)
    rows = []
    for a in mem.store.appliances:
        if client_id and a["client_id"] != client_id:
            continue
        tname = next((t["name"] for t in mem.store.appliance_types
                      if t["id"] == a["appliance_type_id"]), "")
        rows.append({"id": a["id"], "client_id": a["client_id"], "brand": a["brand"],
                     "model": a["model"], "serial_number": a["serial_number"],
                     "warranty_end": a["warranty_end"], "type_name": tname})
    rows.sort(key=lambda r: r["brand"])
    return rows


@app.post("/api/appliances", status_code=status.HTTP_201_CREATED, tags=["clients"])
def create_appliance(data: ApplianceIn):
    if data.warranty_end and not DATE_RE.match(data.warranty_end):
        raise HTTPException(400, "Неверный формат даты (ожидается YYYY-MM-DD).")
    if USE_MYSQL:
        conn = _mysql_conn()
        _must_exist("client", data.client_id, "клиент")
        _must_exist("appliance_type", data.appliance_type_id, "тип техники")
        try:
            _, last_id = dblib.execute(
                conn,
                "INSERT INTO appliance(client_id, appliance_type_id, brand, model, serial_number, warranty_end) "
                "VALUES (%s,%s,%s,%s,%s,%s)",
                (data.client_id, data.appliance_type_id, data.brand, data.model,
                 data.serial_number, data.warranty_end),
            )
        except Exception as err:
            if "Duplicate" in str(err):
                raise HTTPException(409, "Прибор с таким серийным номером уже зарегистрирован.")
            raise HTTPException(500, "Ошибка сохранения техники.")
        return dblib.dict_rows(conn, "SELECT * FROM appliance WHERE id=%s", (last_id,))[0]
    _must_exist("clients", data.client_id, "клиент")
    _must_exist("appliance_types", data.appliance_type_id, "тип техники")
    if data.serial_number and any(a["serial_number"] == data.serial_number
                                  for a in mem.store.appliances):
        raise HTTPException(409, "Прибор с таким серийным номером уже зарегистрирован.")
    new_id = _seq_next("appliance")
    row = {"id": new_id, "client_id": data.client_id, "appliance_type_id": data.appliance_type_id,
           "brand": data.brand, "model": data.model, "serial_number": data.serial_number,
           "warranty_end": data.warranty_end}
    mem.store.appliances.append(row)
    return row


# ---------------------------------------------------------------------------
# Заявки на ремонт
# ---------------------------------------------------------------------------
def _request_join_sql():
    return (
        "SELECT r.id, r.created_at, r.planned_start, r.start_repair, r.finish_repair, "
        "r.description, rs.cache_code AS status_code, rs.name AS status, "
        "c.last_name, c.first_name, c.middle_name, c.phone, c.address, "
        "a.brand, a.model, a.serial_number, t.name AS type_name, "
        "u.full_name AS master, m.specialization AS specialization "
        "FROM request r "
        "JOIN client c ON c.id=r.client_id "
        "JOIN appliance a ON a.id=r.appliance_id "
        "JOIN appliance_type t ON t.id=a.appliance_type_id "
        "JOIN request_status rs ON rs.id=r.status_id "
        "LEFT JOIN master m ON m.id=r.master_id "
        "LEFT JOIN user u ON u.id=m.user_id"
    )


def _row_to_dict(row):
    return {
        "id": row["id"],
        "created_at": _fmt_dt(row.get("created_at")),
        "planned_start": _fmt_dt(row.get("planned_start")),
        "start_repair": _fmt_dt(row.get("start_repair")),
        "finish_repair": _fmt_dt(row.get("finish_repair")),
        "description": row.get("description"),
        "status": row.get("status"),
        "status_code": row.get("status_code"),
        "client": {
            "first_name": row.get("first_name"),
            "last_name": row.get("last_name"),
            "middle_name": row.get("middle_name"),
            "phone": row.get("phone"),
            "address": row.get("address"),
        },
        "appliance": {
            "brand": row.get("brand"),
            "model": row.get("model"),
            "serial_number": row.get("serial_number"),
            "type": row.get("type_name"),
        },
        "master": row.get("master"),
        "specialization": row.get("specialization"),
    }


def _fmt_dt(value):
    if value is None:
        return None
    return value.strftime("%Y-%m-%dT%H:%M:%S") if isinstance(value, datetime) else str(value)


def _status_code_by_id(status_id):
    for s in mem.store.statuses:
        if s["id"] == status_id:
            return s["cache_code"], s["name"]
    return None, None


def _mem_request_dict(r):
    code, name = _status_code_by_id(r["status_id"])
    c = mem.store.get_by_id("clients", r["client_id"]) or {}
    a = mem.store.get_by_id("appliances", r["appliance_id"]) or {}
    tname = ""
    for t in mem.store.appliance_types:
        if t["id"] == a.get("appliance_type_id"):
            tname = t["name"]
    master_name = None
    spec = None
    if r["master_id"]:
        m = mem.store.get_by_id("masters", r["master_id"])
        if m:
            u = mem.store.get_by_id("users", m["user_id"])
            master_name = u["full_name"] if u else None
            spec = m["specialization"]
    return {
        "id": r["id"],
        "created_at": _fmt_dt(r["created_at"]),
        "planned_start": _fmt_dt(r["planned_start"]),
        "start_repair": _fmt_dt(r["start_repair"]),
        "finish_repair": _fmt_dt(r["finish_repair"]),
        "description": r["description"],
        "status": name,
        "status_code": code,
        "client": {"first_name": c.get("first_name"), "last_name": c.get("last_name"),
                   "middle_name": c.get("middle_name"), "phone": c.get("phone"),
                   "address": c.get("address")},
        "appliance": {"brand": a.get("brand"), "model": a.get("model"),
                      "serial_number": a.get("serial_number"), "type": tname},
        "master": master_name,
        "specialization": spec,
    }


@app.get("/api/requests", tags=["requests"])
def list_requests(status: str | None = None, client_id: int | None = None):
    if USE_MYSQL:
        conn = _mysql_conn()
        sql = _request_join_sql()
        params = []
        where = []
        if status:
            where.append("rs.name=%s")
            params.append(status)
        if client_id:
            where.append("r.client_id=%s")
            params.append(client_id)
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY r.created_at DESC"
        rows = dblib.dict_rows(conn, sql, tuple(params))
        return [_row_to_dict(r) for r in rows]
    rows = []
    for r in mem.store.requests:
        if status and status != _status_code_by_id(r["status_id"])[1]:
            continue
        if client_id and r["client_id"] != client_id:
            continue
        rows.append(_mem_request_dict(r))
    rows.sort(key=lambda x: x["created_at"] or "", reverse=True)
    return rows


@app.get("/api/requests/{request_id}", tags=["requests"])
def get_request(request_id: int):
    if USE_MYSQL:
        conn = _mysql_conn()
        rows = dblib.dict_rows(conn, _request_join_sql() + " WHERE r.id=%s", (request_id,))
        if not rows:
            raise HTTPException(404, "Заявка не найдена.")
        d = _row_to_dict(rows[0])
        d["services"] = dblib.dict_rows(
            conn,
            "SELECT s.name, rs.quantity, rs.unit_price "
            "FROM request_service rs JOIN service s ON s.id=rs.service_id "
            "WHERE rs.request_id=%s", (request_id,),
        )
        return d
    r = mem.store.get_by_id("requests", request_id)
    if not r:
        raise HTTPException(404, "Заявка не найдена.")
    d = _mem_request_dict(r)
    d["services"] = [
        {"name": next((s["name"] for s in mem.store.services if s["id"] == rs["service_id"]), ""),
         "quantity": rs["quantity"], "unit_price": rs["unit_price"]}
        for rs in mem.store.request_services if rs["request_id"] == request_id
    ]
    return d


@app.post("/api/requests", status_code=status.HTTP_201_CREATED, tags=["requests"])
def create_request(data: RequestIn):
    if data.description and len(data.description) > 500:
        raise HTTPException(400, "Описание слишком длинное (максимум 500 символов).")
    if data.planned_start and not DATE_RE.match(data.planned_start):
        raise HTTPException(400, "Неверный формат planned_start (YYYY-MM-DD[ HH:MM]).")
    if USE_MYSQL:
        conn = _mysql_conn()
        _must_exist("client", data.client_id, "клиент")
        _must_exist("appliance", data.appliance_id, "техника")
        if data.master_id:
            _must_exist("master", data.master_id, "мастер")
        status_id = dblib.dict_rows(
            conn, "SELECT id FROM request_status WHERE cache_code='NEW'")[0]["id"]
        _, last_id = dblib.execute(
            conn,
            "INSERT INTO request(client_id, appliance_id, status_id, master_id, created_at, planned_start, description) "
            "VALUES (%s,%s,%s,%s,NOW(),%s,%s)",
            (data.client_id, data.appliance_id, status_id, data.master_id,
             data.planned_start, data.description),
        )
        return get_request(last_id)
    _must_exist("clients", data.client_id, "клиент")
    _must_exist("appliances", data.appliance_id, "техника")
    if data.master_id and not mem.store.get_by_id("masters", data.master_id):
        raise HTTPException(404, "Мастер не найден.")
    new_id = _seq_next("request")
    status_id = next(s["id"] for s in mem.store.statuses if s["cache_code"] == "NEW")
    row = {"id": new_id, "client_id": data.client_id, "appliance_id": data.appliance_id,
           "status_id": status_id, "master_id": data.master_id,
           "created_at": datetime.now().replace(microsecond=0),
           "planned_start": data.planned_start, "start_repair": None,
           "finish_repair": None, "description": data.description}
    mem.store.requests.append(row)
    return _mem_request_dict(row)


@app.patch("/api/requests/{request_id}/status", tags=["requests"])
def change_status(request_id: int, data: StatusIn):
    code = data.status.upper()
    if code not in ALLOWED_STATUSES:
        raise HTTPException(400, "Недопустимый статус. Допустимо: " + ", ".join(sorted(ALLOWED_STATUSES)))
    status_id = next((s["id"] for s in mem.store.statuses if s["cache_code"] == code), None)
    if not status_id:
        raise HTTPException(400, "Статус не найден в справочнике.")
    if USE_MYSQL:
        conn = _mysql_conn()
        row = dblib.dict_rows(conn, "SELECT id, start_repair FROM request WHERE id=%s", (request_id,))
        if not row:
            raise HTTPException(404, "Заявка не найдена.")
        new_start = datetime.now() if code in ("WORK", "DONE") and row[0]["start_repair"] is None else None
        new_finish = datetime.now() if code == "DONE" else None
        updates, params = ["status_id=%s"], [status_id]
        if new_start is not None:
            updates.append("start_repair=%s"); params.append(new_start)
        if new_finish is not None:
            updates.append("finish_repair=%s"); params.append(new_finish)
        params.append(request_id)
        dblib.execute(conn, f"UPDATE request SET {', '.join(updates)} WHERE id=%s", tuple(params))
        return get_request(request_id)
    with mem.store.lock:
        found = next((r for r in mem.store.requests if r["id"] == request_id), None)
        if not found:
            raise HTTPException(404, "Заявка не найдена.")
        if code in ("WORK", "DONE") and found["start_repair"] is None:
            found["start_repair"] = datetime.now().replace(microsecond=0)
        if code == "DONE":
            found["finish_repair"] = datetime.now().replace(microsecond=0)
        found["status_id"] = status_id
    return _mem_request_dict(found)


@app.delete("/api/requests/{request_id}", status_code=status.HTTP_200_OK, tags=["requests"])
def cancel_request(request_id: int):
    """Мягкая отмена: заявка не удаляется, статус становится CANCELLED."""
    if USE_MYSQL:
        conn = _mysql_conn()
        row = dblib.dict_rows(conn, "SELECT id FROM request WHERE id=%s", (request_id,))
        if not row:
            raise HTTPException(404, "Заявка не найдена.")
        cancelled_id = dblib.dict_rows(
            conn, "SELECT id FROM request_status WHERE cache_code='CANCELLED'")[0]["id"]
        dblib.execute(conn, "UPDATE request SET status_id=%s WHERE id=%s", (cancelled_id, request_id))
        d = get_request(request_id)
        return {"id": d["id"], "status": "CANCELLED", "status_name": d["status"]}
    with mem.store.lock:
        found = next((r for r in mem.store.requests if r["id"] == request_id), None)
        if not found:
            raise HTTPException(404, "Заявка не найдена.")
        cancelled_id = next(s["id"] for s in mem.store.statuses if s["cache_code"] == "CANCELLED")
        found["status_id"] = cancelled_id
    d = _mem_request_dict(found)
    return {"id": d["id"], "status": "CANCELLED", "status_name": d["status"]}


# ---------------------------------------------------------------------------
# Отчёты / аналитика (модуль 1 + 2: запросы)
# ---------------------------------------------------------------------------
@app.get("/api/reports/summary", tags=["reports"])
def summary():
    if USE_MYSQL:
        conn = _mysql_conn()
        total = dblib.dict_rows(conn, "SELECT COUNT(*) AS n FROM request")[0]["n"]
        by_status = dblib.dict_rows(
            conn,
            "SELECT rs.name, COUNT(r.id) AS n FROM request_status rs "
            "LEFT JOIN request r ON r.status_id=rs.id GROUP BY rs.id, rs.name",
        )
        avg_hours = dblib.dict_rows(
            conn,
            "SELECT AVG(TIMESTAMPDIFF(HOUR, start_repair, finish_repair)) AS avg_h "
            "FROM request WHERE finish_repair IS NOT NULL AND start_repair IS NOT NULL",
        )[0]["avg_h"]
        return {"total": total, "by_status": by_status,
                "avg_repair_hours": round(avg_hours, 2) if avg_hours else None}
    total = len(mem.store.requests)
    by_status = []
    for s in mem.store.statuses:
        n = sum(1 for r in mem.store.requests if r["status_id"] == s["id"])
        by_status.append({"name": s["name"], "n": n})
    durations = []
    for r in mem.store.requests:
        if r["start_repair"] and r["finish_repair"]:
            durations.append((r["finish_repair"] - r["start_repair"]).total_seconds() / 3600.0)
    avg_h = sum(durations) / len(durations) if durations else None
    return {"total": total, "by_status": by_status,
            "avg_repair_hours": round(avg_h, 2) if avg_h else None}
# Учёт заявок на ремонт бытовой техники

Решение демонстрационного экзамена **09.02.07 Информационные системы и
программирование**, вариант **В1_КОД 09.02.07-2-2024-ПУ** (профильный уровень,
квалификация «Программист»).

Заказчик: ООО «БытСервис». Исполнитель: Сервисный центр «IT-Com».

## 🚀 Демонстрация — максимально просто (2 кнопки)

> ### 🔗 Адрес сайта (открыть в GitHub): 
> **https://hansolodartvaiderson.github.io/repair-tracker-db/** — страница проекта
> **https://hansolodartvaiderson.github.io/repair-tracker-db/demo/** — демо интерфейса (открывается сразу)

| | |
|---|---|
| **🖥️ ОТКРЫТЬ САЙТ — демо интерфейса** <br> Список заявок, статусы, роли по заданию. Открывается мгновенно, без сервера | [**https://hansolodartvaiderson.github.io/repair-tracker-db/demo/**](https://hansolodartvaiderson.github.io/repair-tracker-db/demo/) |
| **🚀 ЗАПУСТИТЬ СЕРВЕР** <br> Живой сервер с БД — GitHub сам поднимет MySQL + Flask | [**Create codespace on main**](https://github.com/HanSoloDartVaiderSon/repair-tracker-db/codespaces) |

### Как показать на защите (30 секунд)

1. ✅ Нажмите кнопку **«Открыть сайт»** — демо интерфейса по заданию открывается сразу на любом экране.
2. 🚀 Нажмите **«Запустить сервер»** → GitHub создаст облачный сервер, поднимет **MySQL 8.0 в Docker** и запустит **Flask**.
3. 🕐 Подождите **1–3 минуты** — порт `5000` откроется автоматически (`Open in Browser`), и сайт покажет **страницу входа** `/login`.
4. 🔐 Войдите под своей ролью (логины — в разделе «Учётные записи» ниже).

> GitHub Pages показывает статичную обложку, а живой сайт с базой данных запускается кнопкой **«Запустить сервер»** (Codespaces). Адрес открывается на любом устройстве, в любой сети. Конфиг — в `.devcontainer/`.

## 📦 Что где лежит (прямые ссылки для проверки)

Всё открывается прямо в браузере, устанавливать ничего не нужно:

| Пункт задания | Файл / ссылка |
|---|---|
| **Алгоритм по ГОСТ 19.701** (основной) | [`docs/algorithm_main.png`](docs/algorithm_main.png) · [`.drawio`](docs/algorithm_main.drawio) |
| **Алгоритм по ГОСТ 19.701** (среднее время) | [`docs/algorithm_avg.png`](docs/algorithm_avg.png) · [`.drawio`](docs/algorithm_avg.drawio) |
| **ER-диаграмма (3НФ)** | [`docs/ER_диаграмма.png`](docs/ER_диаграмма.png) · [`.pdf`](docs/ER_диаграмма.pdf) · [`.drawio`](docs/ER_диаграмма.drawio) |
| **Руководство системного программиста** | [`docs/Руководство_системного_программиста.docx`](docs/Руководство_системного_программиста.docx) |
| **Код бэкенда** | [`app.py`](app.py) · [`db.py`](db.py) |
| **Код фронтенда** | [`templates/`](templates) · [`static/`](static) |
| **SQL**: схема, Модуль 3, отчёты | [`sql/schema.sql`](sql/schema.sql) · [`sql/module3.sql`](sql/module3.sql) · [`sql/reports.sql`](sql/reports.sql) |
| **README (запуск проекта)** | раздел [«Как поднять проект»](#как-поднять-проект) ниже |
| **Спецификация** | [`docs/specification.docx`](docs/specification.docx) |
| **Протокол тестирования** | [`docs/Протокол_тестирования.md`](docs/Протокол_тестирования.md) |
| **Отчёт о качестве кода** | [`docs/Отчёт_о_качестве_кода.md`](docs/Отчёт_о_качестве_кода.md) |
| **Предложения по модификации** | [`docs/Предложения_по_модификации.md`](docs/Предложения_по_модификации.md) |

## Архитектура

```
Браузер → Flask (Python, локально) → MySQL Connector/Python → MySQL 8.0 (Docker)
                                  ↘ MySQL Workbench (та же база напрямую)
```

- **Docker** запускает **только MySQL** (см. `compose.yaml`) — без backend,
  frontend, Redis и других сервисов.
- **Flask-приложение** запускается локально в виртуальном окружении.
- **MySQL Workbench** подключается к той же базе напрямую (`127.0.0.1:3307`).

## Стек

| Слой | Технология |
|---|---|
| База данных | MySQL 8.0 (Docker), 3-я нормальная форма, ссылочная целостность |
| Бекенд | Python + Flask + MySQL Connector/Python |
| Фронтенд | HTML (Jinja2) + CSS |
| Администрирование БД | MySQL Workbench |
| Тестирование | pytest |
| Диаграммы | draw.io (.drawio + PNG) |

## Состав репозитория

- `sql/schema.sql` — DDL базы `repair_db` (3НФ, включая структуры Модуля 3).
- `sql/module3.sql` — доработка схемы (роль «Менеджер», `request_assistants`,
  `deadline_changes`).
- `sql/reports.sql` — запросы отчётности.
- `app.py` — Flask-приложение (маршруты, авторизация, роли, обработка ошибок).
- `db.py` — подключение к MySQL.
- `import/` — исходные файлы заказчика (CSV) и скрипт импорта.
- `templates/`, `static/` — интерфейс.
- `docs/` — спецификация, алгоритмы по ГОСТ 19.701, ER-диаграмма,
  Руководство системного программиста.
- `compose.yaml` — контейнер MySQL 8.0.
- `.env.example` — шаблон конфигурации с условными значениями (публикуется).
  Реальный `.env` создаётся локально из шаблона и в Git не попадает.

## Как поднять проект

> Используйте файлы `.sql` через **MySQL Workbench** (или `cmd` с
> `--default-character-set=utf8mb4`), чтобы кириллица не повредилась.

### 1. Требования

Python 3.11/3.12, Git, Docker Desktop, MySQL Workbench.

### 2. Настройка окружения

```bash
git clone https://github.com/HanSoloDartVaiderSon/repair-tracker-db.git repair-service
cd repair-service
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Создайте локальный конфиг из шаблона и при желании смените секрет:

```bash
# Windows PowerShell:
Copy-Item .env.example .env
# macOS / Linux:
cp .env.example .env

# Новый секрет для Flask-сессии:
python -c "import secrets; print(secrets.token_hex(32))"
```

Полученное значение вставьте в `.env` в переменную `SECRET_KEY`. Файл `.env`
в Git не публикуется — реальные пароли остаются на вашей машине. В репозиторий
выложен только `.env.example` с настройками локального подключения
(`DB_HOST=127.0.0.1`, `DB_PORT=3307`).

### 3. Запуск MySQL в Docker

```bash
docker compose config --quiet
docker compose up -d
docker compose ps
docker compose logs --tail=50 mysql
```

Дождитесь сообщения `ready for connections`. Порт `3307` снаружи пробрасывается
на `3306` внутри контейнера. **Не выполняйте** `docker compose down -v` — он
удалит том с данными.

При первом запуске на пустом томе MySQL **автоматически** выполняет
`sql/schema.sql` (он смонтирован в `/docker-entrypoint-initdb.d/`), поэтому база
`repair_db` и все таблицы создаются сами.

### 4. Проверка схемы в MySQL Workbench

1. В MySQL Workbench создайте подключение: `127.0.0.1:3307`, пользователь
   `root`, пароль из `MYSQL_ROOT_PASSWORD`.
2. Убедитесь, что база `repair_db` и таблицы на месте (Refresh в Schemas).
3. При необходимости `sql/schema.sql` можно выполнить вручную — скрипт
   идемпотентен и не создаст дубликатов. Отчёты — `sql/reports.sql`.

### 5. Импорт данных заказчика

```bash
python import/import_data.py
```

Скрипт читает CSV из папки `import/`, приводит к схеме (роли, техника, модели,
статусы) и хеширует пароли.

### 6. Генерация QR-кода (Модуль 3)

```bash
python generate_qr.py
```

Создаётся `static/feedback_qr.png` — ссылка на Google Form об оценке качества.

### 7. Запуск приложения

```bash
python -m flask --app app run --debug
```

Откройте http://127.0.0.1:5000/login.

Учётные записи (демонстрационные, данные обезличены; пароль у всех — `demo1234`):

| Логин | Роль |
|---|---|
| `kasoo` | Менеджер |
| `murashov123` | Мастер |
| `perinaAD` | Оператор |
| `login2` | Заказчик |

> `import/Пользователи.csv` содержит обезличенные демонстрационные данные
> (условные ФИО, телефоны вида `+7 (900) 000-00-XX` и единый пароль
> `demo1234`). При импорте пароль хешируется через
> `werkzeug.security.generate_password_hash` и в открытом виде не хранится.

### 8. Автотесты

```bash
python -m pytest -v
```

## Отчётность

Запросы в `sql/reports.sql`: количество выполненных заявок, среднее время
выполнения (часы), статистика по типам неисправностей, просроченные заявки
(Менеджер).

## Резервное копирование

В Workbench: **Server → Data Export → repair_db → Dump Structure and Data** →
`backups/repair_db.sql`. Дампы в Git не публикуются.

## Документация

- `docs/specification.docx` — краткая спецификация.
- `docs/algorithm_main.drawio/.png` — основной алгоритм (ГОСТ 19.701).
- `docs/algorithm_avg.drawio/.png` — расчёт среднего времени (ГОСТ 19.701).
- `docs/ER_диаграмма.drawio/.png` — ER-диаграмма БД (3НФ).
- `docs/Руководство_системного_программиста.docx` — руководство (ЕСПД, ГОСТ 19.503).

## Лицензия

MIT
#!/usr/bin/env bash
# Автозапуск для GitHub Codespaces: поднимает MySQL в Docker и запускает Flask.
set -e
cd "$(dirname "$0")/.."

echo "==> GitHub Codespaces: запуск repair-tracker-db"

# 0) Если .env нет — создаём его из .env.example (секреты в Git не хранятся).
if [ ! -f .env ]; then
  echo "==> .env не найден — создаю из .env.example"
  cp .env.example .env
fi

# Значения для локального контейнера (совпадают с .env.example по умолчанию).
MYSQL_ROOT_PASSWORD="${MYSQL_ROOT_PASSWORD:-change_root_password}"

# 1) Поднимаем MySQL 8.0 в Docker (порт 3307 на localhost)
echo "==> Поднимаю MySQL 8.0 в Docker..."
docker compose up -d mysql

echo "==> Ожидаю готовности MySQL..."
for i in $(seq 1 30); do
  if docker exec repair_db_mysql mysqladmin ping -h localhost -u root -p"$MYSQL_ROOT_PASSWORD" --silent >/dev/null 2>&1; then
    echo "==> MySQL готов (127.0.0.1:3307)"
    break
  fi
  sleep 2
done

# 2) Устанавливаем зависимости
pip install -q -r requirements.txt 2>/dev/null || true

# 3) Запускаем Flask-приложение
echo "==> Запускаю Flask на http://127.0.0.1:5000"
exec python -m flask --app app run --host 0.0.0.0 --port 5000

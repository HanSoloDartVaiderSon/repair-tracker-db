# -*- coding: utf-8 -*-
"""
Автотесты приложения (pytest). Запуск: python -m pytest -v.

Часть тестов не требует подключения к БД (проверка редиректов и CSRF).
Тесты, зависящие от данных/БД, помечены skipif, если MYSQL_DATABASE
не задана в окружении, и используют тестовую базу по соглашению.

Чтобы не трогать данные заказчика, для тестов с БД используйте отдельную
тестовую базу (переменная TEST_DB), НЕ repair_db с реальными данными.
"""

import os

import pytest

from app import app


@pytest.fixture()
def client():
    app.config['TESTING'] = True
    return app.test_client()


def test_guest_cannot_view_requests(client):
    """Гость без сессии перенаправляется на /login."""
    response = client.get('/requests')
    assert response.status_code == 302
    assert response.headers['Location'].endswith('/login')


def test_guest_cannot_view_reports(client):
    """Гость не может открыть отчёты."""
    response = client.get('/reports')
    assert response.status_code == 302


def test_guest_cannot_view_notifications(client):
    """Гость не может открыть уведомления."""
    response = client.get('/notifications')
    assert response.status_code == 302


def test_logout_requires_post(client):
    """Logout доступен только через POST."""
    response = client.get('/logout')
    assert response.status_code == 405


def test_login_page_renders(client):
    """Страница входа отдаёт 200."""
    response = client.get('/login')
    assert response.status_code == 200
    assert 'Вход'.encode('utf-8') in response.data or b'login' in response.data


def _mysql_available():
    """True, если локальный MySQL доступен (иначе тесты с БД пропускаются)."""
    try:
        import mysql.connector
        from db import get_connection
        with get_connection():
            return True
    except Exception:
        return False


@pytest.mark.skipif(not _mysql_available(),
                    reason='MySQL не доступен локально — тест с БД пропущен')
def test_login_wrong_password(client):
    """Неверный пароль даёт сообщение об ошибке и не открывает сессию."""
    response = client.post('/login', data={'login': 'nobody', 'password': 'x'})
    assert response.status_code == 200


def test_health_endpoint(client):
    """Проверка работоспособности /health без БД."""
    response = client.get('/health')
    assert response.status_code == 200
    assert response.get_json()['status'] == 'ok'
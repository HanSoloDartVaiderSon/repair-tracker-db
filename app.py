# -*- coding: utf-8 -*-
"""
Flask-приложение «Учёт заявок на ремонт бытовой техники».
Демонстрационный экзамен 09.02.07, вариант В1_КОД 09.02.07-2-2024-ПУ.

Архитектура: Браузер -> Flask (Python, локально) -> MySQL Connector/Python
-> MySQL 8.0 (Docker). MySQL Workbench подключается к той же базе напрямую.
Docker запускает ТОЛЬКО MySQL (см. compose.yaml). Приложение на живёт внутри
контейнера — Flask запускается локально виртуальным окружением.

Роли: client (Заказчик), operator (Оператор), master (Мастер),
manager (Менеджер — добавлен в Модуле 3).
"""

import os
from datetime import datetime

from flask import (Flask, flash, redirect, render_template, request,
                   session, url_for, abort)
from werkzeug.security import check_password_hash

from db import get_connection

app = Flask(__name__)
app.secret_key = os.environ['SECRET_KEY']
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'


# ----------------------------------------------------------------------
# Вспомогательные функции
# ----------------------------------------------------------------------

def require_login():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return None


def require_role(*roles):
    if session.get('role') not in roles:
        abort(403)


def run_query(sql, params=None):
    """Выполняет SELECT и возвращает список словарей."""
    with get_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        return cur.fetchall()


def run_insert(sql, params=None):
    """Выполняет запись и возвращает (last_row_id, affected)."""
    with get_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        conn.commit()
        return cur.lastrowid, cur.rowcount


def get_status_by_code(code):
    rows = run_query('SELECT id FROM statuses WHERE code=%s', (code,))
    return rows[0]['id'] if rows else None


def notify(conn, cur, request_id, recipient_id, message):
    """Создаёт уведомление внутри текущей транзакции conn."""
    cur.execute(
        'INSERT INTO notifications (request_id, recipient_id, message) '
        'VALUES (%s, %s, %s)',
        (request_id, recipient_id, message))


def fetch_request_or_404(request_id, for_whom=None):
    """Загружает заявку; лимитирует видимость по роли (для_мастера/клиента)."""
    sql = ('SELECT r.*, m.name AS model_name, t.name AS type_name, '
           's.name AS status_name, s.code AS status_code, '
           'c.full_name AS client_name, c.phone AS client_phone, '
           'u.full_name AS master_name '
           'FROM requests r '
           'JOIN equipment_models m ON m.id = r.model_id '
           'JOIN equipment_types t ON t.id = m.type_id '
           'JOIN statuses s ON s.id = r.status_id '
           'JOIN users c ON c.id = r.client_id '
           'LEFT JOIN users u ON u.id = r.master_id '
           'WHERE r.id=%s')
    params = [request_id]
    if for_whom == 'client':
        sql += ' AND r.client_id=%s'
        params.append(session['user_id'])
    elif for_whom == 'master':
        sql += (' AND (r.master_id=%s OR EXISTS (SELECT 1 FROM request_assistants a '
                'WHERE a.request_id=r.id AND a.master_id=%s))')
        params += [session['user_id'], session['user_id']]
    return run_query(sql, params)


def is_assistant(conn, cur, request_id, master_id):
    cur.execute('SELECT 1 FROM request_assistants WHERE request_id=%s AND master_id=%s',
                (request_id, master_id))
    return cur.fetchone() is not None


# ----------------------------------------------------------------------
# Аутентификация
# ----------------------------------------------------------------------

@app.route('/')
def index():
    # При открытии сервера сразу показываем интерфейс (страница входа). Удобно для демонстрации.
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_value = request.form.get('login', '').strip()
        password = request.form.get('password', '')
        rows = run_query(
            'SELECT u.id, u.password_hash, r.code FROM users u '
            'JOIN roles r ON r.id=u.role_id WHERE u.login=%s', (login_value,))
        user = rows[0] if rows else None
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            session['role'] = user['code']
            return redirect(url_for('requests_list'))
        flash('Неверный логин или пароль', 'error')
    return render_template('login.html')


@app.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ----------------------------------------------------------------------
# Заявки
# ----------------------------------------------------------------------

@app.get('/requests')
def requests_list():
    redir = require_login()
    if redir:
        return redir
    require_role('client', 'operator', 'master', 'manager')

    q = request.args.get('q', '').strip()
    status = request.args.get('status', '').strip()

    sql = ('SELECT r.id, r.request_number, r.created_at, r.description, '
           's.name AS status, m.name AS model, t.name AS type_name '
           'FROM requests r '
           'JOIN statuses s ON s.id=r.status_id '
           'JOIN equipment_models m ON m.id=r.model_id '
           'JOIN equipment_types t ON t.id=m.type_id WHERE 1=1')
    params = []

    if q:
        sql += ' AND r.request_number LIKE %s'
        params.append('%' + q + '%')
    if status:
        sql += ' AND s.code=%s'
        params.append(status)

    role = session['role']
    if role == 'client':
        sql += ' AND r.client_id=%s'
        params.append(session['user_id'])
    elif role == 'master':
        sql += (' AND (r.master_id=%s OR EXISTS (SELECT 1 FROM request_assistants a '
                'WHERE a.request_id=r.id AND a.master_id=%s))')
        params += [session['user_id'], session['user_id']]

    rows = run_query(sql + ' ORDER BY r.created_at DESC', params)
    role = session['role']
    return render_template('requests.html', rows=rows, q=q, status=status, role=role)


@app.route('/requests/new', methods=['GET', 'POST'])
def request_new():
    redir = require_login()
    if redir:
        return redir
    require_role('client', 'operator')

    if request.method == 'POST':
        request_number = request.form.get('request_number', '').strip()
        model_id = request.form.get('model_id', '')
        description = request.form.get('description', '').strip()
        fault_type_id = request.form.get('fault_type_id', '')
        # Серверная проверка прав: клиент не может подставить чужой client_id.
        if session['role'] == 'client':
            client_id = session['user_id']
        else:
            client_id = request.form.get('client_id', '').strip()
            if not client_id or not client_id.isdigit():
                flash('Выберите клиента (только оператор имеет право)', 'error')
                client_id = None

        if not request_number or not description or not model_id or client_id is None:
            flash('Заполните номер, технику и описание проблемы', 'error')
        else:
            status_new_id = get_status_by_code('new')
            try:
                new_id, _ = run_insert(
                    'INSERT INTO requests (request_number, model_id, client_id, '
                    'status_id, fault_type_id, description) VALUES (%s,%s,%s,%s,%s,%s)',
                    (request_number, model_id, int(client_id), status_new_id,
                     int(fault_type_id or 1), description))
                flash('Заявка создана', 'success')
                return redirect(url_for('request_view', request_id=new_id))
            except Exception as exc:  # IntegrityError и др.
                flash(f'Ошибка при сохранении: {exc}', 'error')

    models = run_query('SELECT m.id, m.name, t.name AS type_name '
                       'FROM equipment_models m JOIN equipment_types t ON t.id=m.type_id '
                       'ORDER BY t.name, m.name')
    clients = run_query('SELECT id, full_name, phone FROM users WHERE role_id='
                        '(SELECT id FROM roles WHERE code=%s) ORDER BY full_name', ('client',))
    faults = run_query('SELECT * FROM fault_types ORDER BY name')
    return render_template('request_form.html', models=models, clients=clients,
                           faults=faults, mode='new', request_value=None)


@app.get('/requests/<int:request_id>')
def request_view(request_id):
    redir = require_login()
    if redir:
        return redir
    require_role('client', 'operator', 'master', 'manager')

    scope = 'client' if session['role'] == 'client' else 'master' if session['role'] == 'master' else None
    rows = fetch_request_or_404(request_id, for_whom=scope)
    if not rows:
        abort(404)
    req = rows[0]

    parts = run_query('SELECT * FROM request_parts WHERE request_id=%s ORDER BY id', (request_id,))
    comments = run_query('SELECT c.*, u.full_name FROM comments c '
                         'JOIN users u ON u.id=c.author_id '
                         'WHERE c.request_id=%s ORDER BY c.created_at', (request_id,))
    assistants = run_query('SELECT u.id, u.full_name FROM request_assistants a '
                           'JOIN users u ON u.id=a.master_id WHERE a.request_id=%s', (request_id,))
    statuses = run_query('SELECT * FROM statuses ORDER BY id')
    masters_available = run_query('SELECT id, full_name FROM users WHERE role_id='
                                  '(SELECT id FROM roles WHERE code=%s) '
                                  'AND id != %s ORDER BY full_name',
                                  ('master', req['master_id'] if req['master_id'] else 0))
    return render_template('request_detail.html', req=req, parts=parts,
                           comments=comments, assistants=assistants,
                           statuses=statuses, masters_available=masters_available)


@app.route('/requests/<int:request_id>/edit', methods=['GET', 'POST'])
def request_edit(request_id):
    redir = require_login()
    if redir:
        return redir
    role = session['role']
    require_role('client', 'operator')

    scope = 'client' if role == 'client' else None
    rows = fetch_request_or_404(request_id, for_whom=scope)
    if not rows:
        abort(404)
    req = rows[0]

    if request.method == 'POST':
        with get_connection() as conn:
            cur = conn.cursor(dictionary=True)
            if role == 'operator':
                # Оператор: назначает мастера и меняет описание.
                new_master = request.form.get('master_id')
                new_status = request.form.get('status_id')
                description = request.form.get('description', req['description'])
                new_fault = request.form.get('fault_type_id', req['fault_type_id'])
                if new_master:
                    cur.execute('SELECT id FROM users WHERE id=%s AND role_id='
                                '(SELECT id FROM roles WHERE code=%s)', (new_master, 'master'))
                    if not cur.fetchone():
                        flash('Выберите пользователя с ролью Мастер', 'error')
                        return redirect(url_for('request_edit', request_id=request_id))
                cur.execute('UPDATE requests SET description=%s, fault_type_id=%s '
                            'WHERE id=%s', (description, new_fault, request_id))
                if new_master and new_master != str(req['master_id'] or ''):
                    cur.execute('UPDATE requests SET master_id=%s WHERE id=%s',
                                (new_master, request_id))
                    msg = 'Вам назначена заявка на ремонт'
                    notify(conn, cur, request_id, int(new_master), msg)
                if new_status and str(new_status) != str(req['status_id']):
                    cur.execute('UPDATE requests SET status_id=%s WHERE id=%s',
                                (new_status, request_id))
            elif role == 'client':
                # Клиент: меняет описание своей незавершённой заявки.
                if req['status_code'] == 'ready':
                    flash('Завершённая заявка доступна только для просмотра', 'error')
                    return redirect(url_for('request_view', request_id=request_id))
                cur.execute('UPDATE requests SET description=%s WHERE id=%s',
                            (request.form.get('description', req['description']), request_id))
            conn.commit()
        flash('Изменения сохранены', 'success')
        return redirect(url_for('request_view', request_id=request_id))

    models = run_query('SELECT m.id, m.name, t.name AS type_name FROM equipment_models m '
                       'JOIN equipment_types t ON t.id=m.type_id ORDER BY t.name, m.name')
    masters = run_query('SELECT id, full_name FROM users WHERE role_id='
                        '(SELECT id FROM roles WHERE code=%s) ORDER BY full_name', ('master',))
    statuses = run_query('SELECT * FROM statuses ORDER BY id')
    faults = run_query('SELECT * FROM fault_types ORDER BY name')
    return render_template('request_edit.html', req=req, models=models,
                           masters=masters, statuses=statuses, faults=faults, role=role)


# ----------------------------------------------------------------------
# Статусы (мастер), комментарии, запчасти
# ----------------------------------------------------------------------

@app.post('/requests/<int:request_id>/status')
def request_status(request_id):
    redir = require_login()
    if redir:
        return redir
    require_role('master')

    new_status = request.form.get('status_id')
    work_report = request.form.get('work_report', '').strip()
    rows = fetch_request_or_404(request_id, for_whom='master')
    if not rows:
        abort(404)
    req = rows[0]

    new_status_row = run_query('SELECT id, code, name FROM statuses WHERE id=%s', (new_status,))
    if not new_status_row:
        flash('Некорректный статус', 'error')
        return redirect(url_for('request_view', request_id=request_id))
    new_status_row = new_status_row[0]

    # Правило перехода: завершённая доступна только для просмотра.
    if req['status_code'] == 'ready':
        flash('Завершённая заявка доступна только для просмотра', 'error')
        return redirect(url_for('request_view', request_id=request_id))

    try:
        with get_connection() as conn:
            cur = conn.cursor(dictionary=True)
            update_sql = 'UPDATE requests SET status_id=%s'
            params = [new_status_row['id']]
            ts_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if new_status_row['code'] == 'in_progress' and not req['repair_started_at']:
                update_sql += ', repair_started_at=%s'
                params.append(ts_str)
            if new_status_row['code'] == 'ready':
                update_sql += ', completed_at=%s, work_report=%s'
                params += [ts_str, work_report]
            update_sql += ' WHERE id=%s'
            params.append(request_id)
            cur.execute(update_sql, params)

            msg = f'Статус заявки изменён: {new_status_row["name"]}'
            notify(conn, cur, request_id, req['client_id'], msg)
            conn.commit()
        flash('Статус обновлён', 'success')
    except Exception as exc:
        flash(f'Ошибка обновления статуса: {exc}', 'error')
    return redirect(url_for('request_view', request_id=request_id))


@app.post('/requests/<int:request_id>/comments')
def request_comment(request_id):
    redir = require_login()
    if redir:
        return redir
    require_role('master')

    body = request.form.get('body', '').strip()
    rows = fetch_request_or_404(request_id, for_whom='master')
    if not rows:
        abort(404)
    if not body:
        flash('Комментарий не может быть пустым', 'error')
    else:
        run_insert('INSERT INTO comments (request_id, author_id, body) VALUES (%s,%s,%s)',
                   (request_id, session['user_id'], body))
        flash('Комментарий добавлен', 'success')
    return redirect(url_for('request_view', request_id=request_id))


@app.post('/requests/<int:request_id>/parts')
def request_part(request_id):
    redir = require_login()
    if redir:
        return redir
    require_role('master')

    name = request.form.get('name', '').strip()
    quantity = request.form.get('quantity', '1')
    rows = fetch_request_or_404(request_id, for_whom='master')
    if not rows:
        abort(404)
    try:
        quantity = int(quantity)
    except ValueError:
        quantity = 0
    if not name or quantity <= 0:
        flash('Укажите название запчасти и количество больше 0', 'error')
    else:
        run_insert('INSERT INTO request_parts (request_id, name, quantity) VALUES (%s,%s,%s)',
                   (request_id, name, quantity))
        flash('Запчасть добавлена', 'success')
    return redirect(url_for('request_view', request_id=request_id))


# ----------------------------------------------------------------------
# Уведомления
# ----------------------------------------------------------------------

@app.get('/notifications')
def notifications_list():
    redir = require_login()
    if redir:
        return redir
    rows = run_query('SELECT * FROM notifications WHERE recipient_id=%s '
                     'ORDER BY is_read ASC, created_at DESC', (session['user_id'],))
    return render_template('notifications.html', notifications=rows)


@app.post('/notifications/<int:notification_id>/read')
def notification_read(notification_id):
    redir = require_login()
    if redir:
        return redir
    run_insert('UPDATE notifications SET is_read=TRUE WHERE id=%s AND recipient_id=%s',
               (notification_id, session['user_id']))
    return redirect(url_for('notifications_list'))


# ----------------------------------------------------------------------
# Отчёты
# ----------------------------------------------------------------------

@app.get('/reports')
def reports():
    redir = require_login()
    if redir:
        return redir
    require_role('operator', 'manager')

    completed = run_query('SELECT COUNT(*) AS cnt FROM requests r '
                          'JOIN statuses s ON s.id=r.status_id WHERE s.code=%s', ('ready',))
    avg_hours = run_query('SELECT ROUND(AVG(TIMESTAMPDIFF(MINUTE, r.created_at, '
                          'r.completed_at))/60.0, 2) AS avg_hours FROM requests r '
                          'JOIN statuses s ON s.id=r.status_id '
                          'WHERE s.code=%s AND r.completed_at IS NOT NULL', ('ready',))
    by_fault = run_query('SELECT f.name AS fault_type, COUNT(r.id) AS request_count '
                         'FROM fault_types f LEFT JOIN requests r ON r.fault_type_id=f.id '
                         'GROUP BY f.id, f.name ORDER BY request_count DESC')

    overdue = []
    if session['role'] == 'manager':
        overdue = run_query('SELECT r.id, r.request_number, r.due_at FROM requests r '
                            'JOIN statuses s ON s.id=r.status_id '
                            'WHERE r.due_at IS NOT NULL AND r.due_at < NOW() '
                            'AND s.code != %s ORDER BY r.due_at', ('ready',))

    return render_template('reports.html',
                           completed=completed[0]['cnt'] if completed else 0,
                           avg_hours=avg_hours[0]['avg_hours'] if avg_hours else None,
                           by_fault=by_fault, overdue=overdue)


# ----------------------------------------------------------------------
# Модуль 3. Менеджер по качеству
# ----------------------------------------------------------------------

@app.post('/requests/<int:request_id>/assist')
def request_assist(request_id):
    redir = require_login()
    if redir:
        return redir
    require_role('manager')

    master_id = request.form.get('master_id')
    rows = fetch_request_or_404(request_id)
    if not rows:
        abort(404)
    req = rows[0]
    if req['status_code'] == 'ready':
        flash('Нельзя привлечь мастера к завершённой заявке', 'error')
        return redirect(url_for('request_view', request_id=request_id))
    if not master_id or master_id == str(req['master_id'] or ''):
        flash('Выберите другого мастера, отличного от основного', 'error')
        return redirect(url_for('request_view', request_id=request_id))

    with get_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute('SELECT id FROM users WHERE id=%s AND role_id='
                    '(SELECT id FROM roles WHERE code=%s)', (master_id, 'master'))
        if not cur.fetchone():
            flash('Выбранный пользователь не является мастером', 'error')
            return redirect(url_for('request_view', request_id=request_id))
        if is_assistant(conn, cur, request_id, master_id):
            flash('Этот мастер уже привлечён к заявке', 'error')
            return redirect(url_for('request_view', request_id=request_id))
        cur.execute('INSERT INTO request_assistants (request_id, master_id, assigned_by) '
                    'VALUES (%s,%s,%s)', (request_id, master_id, session['user_id']))
        notify(conn, cur, request_id, int(master_id), 'Вы привлечены как доп. мастер')
        conn.commit()
    flash('Дополнительный мастер привлечён', 'success')
    return redirect(url_for('request_view', request_id=request_id))


@app.post('/requests/<int:request_id>/extend')
def request_extend(request_id):
    redir = require_login()
    if redir:
        return redir
    require_role('manager')

    new_due = request.form.get('new_due')
    agreement = request.form.get('agreement', '').strip()
    rows = fetch_request_or_404(request_id)
    if not rows:
        abort(404)
    req = rows[0]
    if req['status_code'] == 'ready':
        flash('Нельзя продлить завершённую заявку', 'error')
        return redirect(url_for('request_view', request_id=request_id))
    if not new_due:
        flash('Укажите новый срок', 'error')
        return redirect(url_for('request_view', request_id=request_id))
    if not agreement:
        flash('Укажите подтверждение согласования с клиентом', 'error')
        return redirect(url_for('request_view', request_id=request_id))
    if req['due_at'] and new_due <= req['due_at'].strftime('%Y-%m-%dT%H:%M'):
        flash('Новый срок должен быть позже текущего', 'error')
        return redirect(url_for('request_view', request_id=request_id))

    old_due = req['due_at'] or req['completed_at'] or datetime.now()
    with get_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute('SELECT * FROM requests WHERE id=%s FOR UPDATE', (request_id,))
        cur.execute('INSERT INTO deadline_changes (request_id, manager_id, old_due_at, '
                    'new_due_at, agreement_note) VALUES (%s,%s,%s,%s,%s)',
                    (request_id, session['user_id'], old_due, new_due, agreement))
        cur.execute('UPDATE requests SET due_at=%s WHERE id=%s', (new_due, request_id))
        notify(conn, cur, request_id, req['client_id'], 'Срок заявки продлён')
        if req['master_id']:
            notify(conn, cur, request_id, req['master_id'], 'Срок заявки продлён')
        conn.commit()
    flash('Срок заявки продлён', 'success')
    return redirect(url_for('request_view', request_id=request_id))


@app.get('/health')
def health():
    return {'status': 'ok'}


if __name__ == '__main__':
    app.run(debug=True, port=5000)
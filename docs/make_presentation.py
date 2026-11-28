# -*- coding: utf-8 -*-
"""
Генерация презентации «Решение демоэкзамена 09.02.07» (python-pptx).
Выход: docs/Презентация_решения.pptx
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

DOCS = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DOCS, "Презентация_решения.pptx")

ACCENT = RGBColor(0x25, 0x63, 0xEB)
DARK = RGBColor(0x1F, 0x29, 0x37)
GRAY = RGBColor(0x64, 0x74, 0x8B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG = RGBColor(0xF2, 0xF6, 0xF8)


def add_title_slide(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = ACCENT
    tb = s.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(9.5), Inches(2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = "Учёт заявок на ремонт бытовой техники"
    r.font.size = Pt(34); r.font.bold = True; r.font.color.rgb = WHITE
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run(); r2.text = "Решение демонстрационного экзамена 09.02.07 · Профильный уровень"
    r2.font.size = Pt(18); r2.font.color.rgb = WHITE


def add_slide(prs, title, bullets):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.background.fill; bg.solid(); bg.fore_color.rgb = BG
    tb = s.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(9.3), Inches(0.9))
    p = tb.text_frame.paragraphs[0]
    r = p.add_run(); r.text = title
    r.font.size = Pt(28); r.font.bold = True; r.font.color.rgb = ACCENT
    body = s.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(9.3), Inches(5.5))
    tf = body.text_frame; tf.word_wrap = True
    first = True
    for b in bullets:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(10)
        if isinstance(b, tuple):
            head, rest = b
            rh = p.add_run(); rh.text = head + " "; rh.font.bold = True
            rh.font.size = Pt(18); rh.font.color.rgb = DARK
            rr = p.add_run(); rr.text = rest
            rr.font.size = Pt(18); rr.font.color.rgb = GRAY
        else:
            rr = p.add_run(); rr.text = b
            rr.font.size = Pt(18); rr.font.color.rgb = DARK


def main():
    prs = Presentation()
    prs.slide_width = Inches(10.5)
    prs.slide_height = Inches(7.5)

    add_title_slide(prs)
    add_slide(prs, "Как выполняли работу", [
        ("Этап 1 — анализ ТЗ:", "спецификация модуля, входные/выходные данные, алгоритмы."),
        ("Этап 2 — проектирование БД:", "ER-диаграмма в 3НФ, MySQL, посев демо-данных, дамп."),
        ("Этап 3 — бекенд:", "FastAPI, эндпоинты REST, обработка ошибок на уровне API."),
        ("Этап 4 — фронтенд:", "HTML/CSS/JS, запросы к бекенду через Fetch."),
        ("Этап 5 — тестирование:", "Postman (коллекция), проверка статус-кодов 200–500."),
        ("Этап 6 — документация:", "docs для системного программиста, API-документация."),
    ])
    add_slide(prs, "Стек", [
        ("База данных:", "MySQL 8.4 + MySQL Workbench (дамп/импорт/экспорт)."),
        ("Бекенд:", "Python 3.12 + FastAPI + Uvicorn + PyMySQL."),
        ("Фронтенд:", "чистый HTML + CSS + JavaScript (Fetch API)."),
        ("Тестирование:", "Postman — коллекция запросов с автопроверками."),
        ("Диаграммы:", "Graphviz (ER), PDF через ReportLab."),
    ])
    add_slide(prs, "Трудности при разработке", [
        ("Кодировка UTF-8:", "при переносе SQL через PowerShell кириллица ломалась — решено "
         "применением скриптов через cmd с --default-character-set=utf8mb4."),
        ("Запуск MySQL:", "служба не стартовала из-за конфликта datadir — запуск с "
         "явными параметрами и --no-defaults."),
        ("Валидация дат и статусов:", "реализация проверок на уровне API (400) и БД (CHECK)."),
        ("Сквозная интеграция фронт-бек:", "отладка форматов ответа и CORS для локальной разработки."),
        ("Дубликаты и целостность:", "обработка 409 для UNIQUE-полей и ссылочных ограничений."),
    ])
    add_slide(prs, "Архитектурные решения", [
        ("Слоистость:", "БД (MySQL) → DAO (PyMySQL) → API (FastAPI) → UI (HTML/JS)."),
        ("3НФ и ссылочная целостность:", "внешние ключи, ON DELETE RESTRICT/CASCADE/SET NULL, CHECK+, UNIQUE."),
        ("REST-эндпоинты:", "существительные в URL, корректные коды 200/201/204/400/404/409/500."),
        ("Жизненный цикл заявки:", "строгие переходы статусов NEW→WORK→DONE, мягкая отмена CANCELLED."),
        ("Транзакции:", "авто-commit через PyMySQL, атомарность операций записи."),
        ("Роли и уровни доступа:", "таблица user + роль, связка master 1:1 с пользователем."),
    ])
    add_slide(prs, "Тестирование (Postman)", [
        "Коллекция postman/RepairTracker.postman_collection.json — 18 запросов.",
        "Покрытие: health, справочники, клиенты/техника, заявки (создание, детали, статусы, отмена).",
        "Проверка ошибок: 400 (недопустимый статус), 404 (нет заявки), 409 (дубликат логина).",
        "Автопроверки (pm.test) статусов и содержимого ответа.",
    ])
    add_slide(prs, "Функциональные фичи", [
        ("Учёт заявок:", "создание, детализация, поиск/фильтр по статусу и клиенту."),
        ("Жизненный цикл:", "Новая → В работе → Выполнена, мягкая отмена."),
        ("Справочники:", "клиенты, техника, типы, услуги, роли, статусы."),
        ("Отчёты:", "сводка (количество заявок, по статусам, среднее время ремонта)."),
        ("Пользователи:", "CRUD, роли, контроль удаления мастеров (409)."),
    ])

    prs.save(OUT)
    print("OK:", OUT)


if __name__ == "__main__":
    main()
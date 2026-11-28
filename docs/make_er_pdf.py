# -*- coding: utf-8 -*-
"""
Генерация PDF-документа «ER-диаграмма и описание БД» для модуля 2.
Выход: docs/ER_диаграмма.pdf
"""
import os
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE)
IMG = os.path.join(DOCS, "er_diagram.png")
OUT = os.path.join(DOCS, "ER_диаграмма.pdf")


def draw_title(c, w, h):
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(w / 2, h - 22 * mm, "ER-диаграмма — Учёт заявок на ремонт бытовой техники")
    c.setFont("Helvetica", 12)
    c.drawCentredString(w / 2, h - 30 * mm, "Модуль 2. Разработка, администрирование и защита баз данных")
    c.drawCentredString(w / 2, h - 36 * mm, "Специальность 09.02.07 — 3 нормальная форма, ссылочная целостность")


def main():
    w, h = landscape(A4)
    c = canvas.Canvas(OUT, pagesize=landscape(A4))
    draw_title(c, w, h)

    # Собственно диаграмма
    if os.path.exists(IMG):
        iw, ih = 850, 500
        avail_w = w - 20 * mm
        scale = avail_w / iw
        c.drawImage(IMG, (w - iw * scale) / 2, h - 40 * mm - ih * scale,
                    width=iw * scale, height=ih * scale)

    # Легенда
    y = 30 * mm
    c.setFont("Helvetica-Bold", 13)
    c.drawString(15 * mm, y, "Условные обозначения и связи")
    c.setFont("Helvetica", 11)
    legends = [
        "PK — первичный ключ;  FK — внешний ключ;  U — уникальное поле;  CHK — ограничение CHECK.",
        "role 1:N user 1:1 master 1:N request;  request_status 1:N request;  client 1:N appliance;",
        "appliance_type 1:N appliance;  appliance 1:N request;  client 1:N request;",
        "request N:M service (через связку request_service) с атрибутами quantity, unit_price.",
        "Ограничения: ON DELETE CASCADE / RESTRICT / SET NULL, положительные цена и количество.",
    ]
    for line in legends:
        c.drawString(15 * mm, y - 7 * mm, line)
        y -= 7 * mm

    c.showPage()
    c.save()
    print("OK:", OUT)


if __name__ == "__main__":
    main()
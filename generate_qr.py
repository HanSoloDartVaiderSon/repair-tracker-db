# -*- coding: utf-8 -*-
"""
Генерация QR-кода для оценки качества работы сервисного центра.
Модуль 3: при сканировании выводится ссылка на Google Form с опросом.
Запуск: python generate_qr.py  (из корня проекта)
Результат: static/feedback_qr.png
"""

from pathlib import Path

import qrcode

URL = ("https://docs.google.com/forms/d/e/"
       "1FAIpQLSdhZcExx6LSIXxk0ub55mSu-WIh23WYdGG9HY5EZhLDo7P8eA"
       "/viewform?usp=sf_link")

Path('static').mkdir(exist_ok=True)

tgt = Path('static') / 'feedback_qr.png'
qrcode.make(URL).save(tgt)
print(f'QR-код сохранён: {tgt}')
print(f'Ссылка на опрос: {URL}')
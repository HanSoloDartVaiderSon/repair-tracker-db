# -*- coding: utf-8 -*-
"""
Генерация диаграмм в формате .drawio (редактируемых в draw.io):
  * алгоритм_основной.drawio  — основной алгоритм по ГОСТ 19.701;
  * алгоритм_среднее.drawio   — детализация «Среднее время выполнения»;
  * ER_диаграмма.drawio       — ER-диаграмма БД в 3НФ.

Каждая диаграмма содержит фигуры (госты/боксы) и рёбра (связи).
Затем файлы экспортируются в PNG через draw.io desktop CLI.
"""

import os
import xml.sax.saxutils as su

HERE = os.path.dirname(os.path.abspath(__file__))


def esc(s):
    return su.escape(str(s), {'"': '&quot;'})


def cell_xml(cell_id, value, style, x, y, w, h, parent='1'):
    value_attr = f' value="{esc(value)}"' if value else ''
    return (f'<mxCell id="{cell_id}"{value_attr} style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')


def edge_xml(edge_id, source, target, label='', parent='1'):
    label_attr = f' value="{esc(label)}"' if label else ''
    return (f'<mxCell id="{edge_id}"{label_attr} style="edgeStyle=orthogonalEdgeStyle;'
            f'rounded=0;orthogonalLoop=1;jettySize=auto;fontStyle=1;endArrow=block;'
            f'strokeWidth=2;" edge="1" parent="{parent}" source="{source}" target="{target}">'
            f'<mxGeometry relative="1" as="geometry"/></mxCell>')


# --- Блочная раскладка: узел = (тип, x, y, w, h) ---------------
# типы: start(терминатор), io(параллелограмм), proc(прямоугольник),
#       dec(ромб), db(прямоугольник с базой), out(вывод)

def lines(diagram):
    defs = {
        'start': 'rounded=1;whiteSpace=wrap;html=0;fontStyle=1;fillColor=#d5e8d4;strokeColor=#82b366;',
        'io': 'shape=parallelogram;perimeter=parallelogramPerimeter;whiteSpace=wrap;html=0;fillColor=#dae8fc;strokeColor=#6c8ebf;',
        'proc': 'whiteSpace=wrap;html=0;fillColor=#d5e8d4;strokeColor=#82b366;',
        'dec': 'rhombus;whiteSpace=wrap;html=0;fillColor=#ffe6cc;strokeColor=#d79b00;',
        'db': 'shape=cylinder3;whiteSpace=wrap;html=0;fillColor=#e1d5e7;strokeColor=#9673a6;',
        'out': 'shape=parallelogram;perimeter=parallelogramPerimeter;whiteSpace=wrap;html=0;fillColor=#d5e8d4;strokeColor=#82b366;fontStyle=1;',
    }
    for node in diagram['nodes']:
        nid, typ, val, x, y, w, h = node
        yield cell_xml(nid, val, defs[typ], x, y, w, h)
    for edge in diagram['edges']:
        eid, src, tgt = edge[0], edge[1], edge[2]
        lbl = edge[3] if len(edge) > 3 else ''
        yield edge_xml(eid, src, tgt, lbl)


def write_diagram(name, title, diagram, width=900, height=900):
    cells = '\n'.join(lines(diagram))
    xml = f'''<mxfile host="app.diagrams.net" modified="2026-12-01T10:00:00.000Z" agent="MultiTool" version="24.0.0">
  <diagram id="{name}" name="{title}">
    <mxGraphModel dx="1200" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{width}" pageHeight="{height}" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{cells}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''
    path = os.path.join(HERE, name + '.drawio')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(xml)
    print('Создан:', path)


# ==================================================================
# 1. Основной алгоритм (ГОСТ 19.701)
# ==================================================================
X, Y = 300, 40
W, H = 260, 60
DW, DH = 190, 90  # ромб

main_nodes = [
    ('n0', 'start', 'Начало', X, Y, W, H),
    ('n1', 'io', 'Ввод логина и пароля', X, Y + 90, W, H),
    ('n2', 'dec', 'Данные верны?', X + 25, Y + 190, DW, DH),
    ('n3', 'io', 'Сообщение об ошибке', X + 300, Y + 195, W, H),
    ('n4', 'proc', 'Определить роль пользователя', X, Y + 320, W, H),
    ('n5', 'proc', 'Показать меню и доступный список заявок', X, Y + 410, W, H),
    ('n6', 'dec', 'Операция выбрана?', X + 25, Y + 500, DW, DH),
    ('n7', 'dec', 'Добавление/изменение?', X + 25, Y + 620, DW, DH),
    ('n8', 'proc', 'Поиск: ввод параметров, запрос к БД', X - 320, Y + 620, W, H),
    ('n9', 'db', 'База данных', X - 320, Y + 720, W, H),
    ('n10', 'out', 'Результаты или «Ничего не найдено»', X - 320, Y + 760, W, H),
    ('n11', 'proc', 'Ввод данных + проверка прав', X, Y + 750, W, H),
    ('n12', 'dec', 'Права и данные корректны?', X + 25, Y + 840, DW, DH),
    ('n13', 'io', 'Сообщение об ошибке, возврат', X + 300, Y + 850, W, H),
    ('n14', 'proc', 'Сохранить в БД', X, Y + 980, W, H),
    ('n15', 'dec', 'Статус изменён?', X + 25, Y + 1070, DW, DH),
    ('n16', 'proc', 'Сформировать уведомление', X + 300, Y + 1075, W, H),
    ('n17', 'proc', 'Обновить список', X, Y + 1200, W, H),
    ('n18', 'dec', 'Завершить сессию?', X + 25, Y + 1290, DW, DH),
    ('n19', 'start', 'Конец', X, Y + 1420, W, H),
    ('n20', 'proc', 'Отчёт: запрос статистики', X - 320, Y + 500, W, H),
    ('n21', 'out', 'Вывести результат', X - 320, Y + 600, W, H),
]

main_edges = [
    ('e01', 'n0', 'n1', ''),
    ('e12', 'n1', 'n2', ''),
    ('e2yes', 'n2', 'n4', 'Да'),
    ('e2no', 'n2', 'n3', 'Нет'),
    ('e3back', 'n3', 'n1', ''),
    ('e45', 'n4', 'n5', ''),
    ('e56', 'n5', 'n6', ''),
    ('e6yes', 'n6', 'n7', 'Да'),
    ('e7yes', 'n7', 'n11', 'Да'),
    ('e7no', 'n7', 'n8', 'Нет'),
    ('e89', 'n8', 'n9', ''),
    ('e9_10', 'n9', 'n10', ''),
    ('e10back', 'n10', 'n6', ''),
    ('e11_12', 'n11', 'n12', ''),
    ('e12yes', 'n12', 'n14', 'Да'),
    ('e12no', 'n12', 'n13', 'Нет'),
    ('e13back', 'n13', 'n11', ''),
    ('e14_15', 'n14', 'n15', ''),
    ('e15yes', 'n15', 'n16', 'Да'),
    ('e15no', 'n15', 'n17', 'Нет'),
    ('e16_17', 'n16', 'n17', ''),
    ('e17_18', 'n17', 'n18', ''),
    ('e18no', 'n18', 'n6', 'Нет'),
    ('e18yes', 'n18', 'n19', 'Да'),
    ('e6report', 'n6', 'n20', ''),
    ('e20_21', 'n20', 'n21', ''),
    ('e21back', 'n21', 'n6', ''),
]

write_diagram('algorithm_main', 'Основной алгоритм',
              {'nodes': main_nodes, 'edges': main_edges},
              width=1000, height=1650)

# ==================================================================
# 2. Детализация: расчёт среднего времени выполнения (ГОСТ 19.701)
# ==================================================================
avg_nodes = [
    ('a0', 'start', 'Начало', X, Y, W, H),
    ('a1', 'proc', 'Получить завершённые заявки (completed_at не пуст)', X, Y + 90, W + 40, H),
    ('a2', 'proc', 'N = количество заявок', X, Y + 180, W, H),
    ('a3', 'dec', 'N = 0?', X + 25, Y + 270, DW, DH),
    ('a4', 'out', 'Вывести «Нет завершённых заявок»', X - 320, Y + 280, W, H),
    ('a5', 'proc', 'S = сумма длительностей (регистрация → готовность), минуты', X, Y + 400, W + 40, H),
    ('a6', 'proc', 'avg = (S / N) / 60', X, Y + 490, W, H),
    ('a7', 'proc', 'Округлить avg до 2 знаков', X, Y + 580, W, H),
    ('a8', 'out', 'Вывести среднее время в часах', X, Y + 670, W, H),
    ('a9', 'start', 'Конец', X, Y + 760, W, H),
]
avg_edges = [
    ('ae01', 'a0', 'a1', ''),
    ('ae12', 'a1', 'a2', ''),
    ('ae23', 'a2', 'a3', ''),
    ('ae3yes', 'a3', 'a4', 'Да'),
    ('ae4done', 'a4', 'a9', ''),
    ('ae3no', 'a3', 'a5', 'Нет'),
    ('ae56', 'a5', 'a6', ''),
    ('ae67', 'a6', 'a7', ''),
    ('ae78', 'a7', 'a8', ''),
    ('ae89', 'a8', 'a9', ''),
]
write_diagram('algorithm_avg', 'Среднее время выполнения заявки',
              {'nodes': avg_nodes, 'edges': avg_edges},
              width=1000, height=900)


# ==================================================================
# 3. ER-диаграмма (3НФ)
# ==================================================================
er_nodes = [
    ('roles', 'table', 'roles\nid PK\ncode\nname', 20, 20, 180, 90),
    ('users', 'table', 'users\nid PK\nrole_id FK\nfull_name\nphone\nlogin\npassword_hash', 240, 20, 200, 120),
    ('equipment_types', 'table', 'equipment_types\nid PK\nname', 20, 220, 180, 80),
    ('equipment_models', 'table', 'equipment_models\nid PK\ntype_id FK\nname', 240, 230, 200, 90),
    ('statuses', 'table', 'statuses\nid PK\ncode\nname', 20, 400, 180, 80),
    ('fault_types', 'table', 'fault_types\nid PK\nname', 240, 400, 180, 70),
    ('requests', 'table', 'requests\nid PK\nrequest_number\ncreated_at\nmodel_id FK\nclient_id FK\nmaster_id FK\nstatus_id FK\nfault_type_id FK\ndescription\npriority\ndue_at\nrepair_started_at\ncompleted_at\nwork_report', 470, 240, 230, 250),
    ('comments', 'table', 'comments\nid PK\nrequest_id FK\nauthor_id FK\nbody\ncreated_at', 760, 240, 180, 110),
    ('request_parts', 'table', 'request_parts\nid PK\nrequest_id FK\nname\nquantity\nordered_at', 760, 380, 190, 110),
    ('notifications', 'table', 'notifications\nid PK\nrequest_id FK\nrecipient_id FK\nmessage\ncreated_at\nis_read', 760, 520, 200, 120),
    ('request_assistants', 'table', 'request_assistants\nrequest_id PK/FK\nmaster_id PK/FK\nassigned_by FK', 470, 530, 230, 90),
    ('deadline_changes', 'table', 'deadline_changes\nid PK\nrequest_id FK\nmanager_id FK\nold_due_at\nnew_due_at\nagreement_note\nchanged_at', 760, 30, 220, 140),
]
er_edges = [
    ('er01', 'roles', 'users', '1 : N'),
    ('er02', 'equipment_types', 'equipment_models', '1 : N'),
    ('er03', 'equipment_models', 'requests', '1 : N'),
    ('er04', 'users', 'requests', '1 : N (client)'),
    ('er05', 'statuses', 'requests', '1 : N'),
    ('er06', 'fault_types', 'requests', '1 : N'),
    ('er07', 'requests', 'comments', '1 : N'),
    ('er08', 'requests', 'request_parts', '1 : N'),
    ('er09', 'requests', 'notifications', '1 : N'),
    ('er10', 'requests', 'request_assistants', 'N : M'),
    ('er11', 'users', 'request_assistants', '1 : N'),
    ('er12', 'requests', 'deadline_changes', '1 : N'),
    ('er13', 'users', 'notifications', '1 : N'),
]
# Роли и таблицы рисуем стилем «таблица»
table_style = 'whiteSpace=wrap;html=0;align=left;spacingLeft=8;fillColor=#dae8fc;strokeColor=#6c8ebf;rounded=1;'
er_nodes_fmt = [(nid, 'db', val, x, y, w, h) for (nid, _, val, x, y, w, h) in er_nodes]

# Переопределим стиль: используем обычные прямоугольники (проще читается)
write_diagram('ER_диаграмма', 'ER-диаграмма (3НФ)',
              {'nodes': er_nodes_fmt, 'edges': er_edges},
              width=1080, height=700)

print('Готово. Экспортируйте в PNG: draw.io -x -f png <файл>.drawio')
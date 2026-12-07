from __future__ import annotations

import json
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "reports/slides/VKR_Zhao23216.pdf"
PAGE_W, PAGE_H = 960, 540
NAVY = colors.HexColor("#18324B")
TEAL = colors.HexColor("#156B75")
TEXT = colors.HexColor("#263844")
MUTED = colors.HexColor("#667884")
RULE = colors.HexColor("#D8E2E6")
AMBER = colors.HexColor("#AC4D13")
SURFACE = colors.HexColor("#D3EDEA")
DOCUMENTS = {
    row["chunk_id"]: row["locator"]
    for row in map(json.loads, (ROOT / "data/processed/chunks.jsonl").read_text(encoding="utf-8").splitlines())
}
POLES = "occt_geom_bspline_surface_L0060_L0095"
FIT = "occt_points_to_bspline_surface_L0084_L0090"
CONTINUITY = "occt_geom_surface_L0194_L0205"
EDGE = "occt_breplib_L0253_L0256"

pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\arialbd.ttf"))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold")


def paragraph(canvas: Canvas, text: str, x: float, top: float, width: float,
              size: float = 20, leading: float | None = None,
              color=TEXT, bold: bool = False) -> float:
    style = ParagraphStyle(
        name="slide",
        fontName="Arial-Bold" if bold else "Arial",
        fontSize=size,
        leading=leading or size * 1.32,
        textColor=color,
        alignment=TA_LEFT,
        spaceAfter=0,
        allowWidows=0,
        allowOrphans=0,
    )
    p = Paragraph(escape(text), style)
    _, height = p.wrap(width, PAGE_H)
    p.drawOn(canvas, x, top - height)
    return top - height


def base(canvas: Canvas, number: int, title: str) -> float:
    canvas.setFillColor(colors.white)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canvas.setFillColor(TEAL)
    canvas.setFont("Arial-Bold", 10)
    canvas.drawString(72, 505, "ОБОСНОВАНИЕ ТЕМЫ ВКР · 09.03.01")
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(1)
    canvas.line(72, 493, 888, 493)
    top = paragraph(canvas, title, 72, 472, 816, 30, 37, NAVY, True) - 24
    canvas.setFont("Arial", 10)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(888, 28, f"{number} / 10")
    return top


def reference(canvas: Canvas, chunk: str, x: float, y: float, size: float = 12) -> None:
    url = DOCUMENTS[chunk]
    filename, lines = url.rsplit("/", 1)[1].split("#L")
    label = f"{filename}  ·  {lines.replace('-L', '–')}"
    width = pdfmetrics.stringWidth(label, "Arial", size)
    canvas.setFillColor(TEAL)
    canvas.setFont("Arial", size)
    canvas.drawString(x, y, label)
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(0.5)
    canvas.line(x, y - 3, x + width, y - 3)
    canvas.linkURL(url, (x, y - 5, x + width, y + size))


def label(canvas: Canvas, text: str, x: float, y: float, size: float = 17) -> None:
    canvas.setFont("Arial-Bold", size)
    canvas.setFillColor(TEAL)
    canvas.drawString(x, y, text)


def draw_title(canvas: Canvas) -> None:
    canvas.setFillColor(colors.white)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canvas.setFillColor(TEAL)
    canvas.setFont("Arial-Bold", 12)
    canvas.drawString(72, 480, "НОВОСИБИРСКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ")
    canvas.setFont("Arial", 13)
    canvas.setFillColor(MUTED)
    canvas.drawString(72, 452, "Факультет информационных технологий · кафедра систем информатики")
    paragraph(canvas, "Разработка средств поддержки онтологически обогащённого поиска знаний для моделирования и восстановления NURBS-поверхностей", 72, 384, 808, 33, 43, NAVY, True)
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(1.4)
    canvas.line(72, 195, 888, 195)
    canvas.setFont("Arial", 17)
    canvas.setFillColor(TEXT)
    canvas.drawString(72, 162, "Чжао Сунтао · группа 23216")
    canvas.drawString(72, 132, "Научный руководитель: Загорулько Юрий Алексеевич")
    canvas.setFillColor(MUTED)
    canvas.setFont("Arial", 12)
    canvas.drawString(72, 56, "Представление темы и плана выпускной квалификационной работы")
    canvas.drawRightString(888, 28, "1 / 10")
    canvas.showPage()


def polyline(canvas: Canvas, points, stroke, width: float, fill=None) -> None:
    points = list(points)
    path = canvas.beginPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    if fill:
        path.close()
        canvas.setFillColor(fill)
    canvas.setStrokeColor(stroke)
    canvas.setLineWidth(width)
    canvas.drawPath(path, stroke=1, fill=int(fill is not None))


def measurement(canvas: Canvas, x: float, y: float) -> None:
    canvas.setStrokeColor(colors.white)
    canvas.setFillColor(AMBER)
    canvas.setLineWidth(1.2)
    canvas.circle(x, y, 5, fill=1)


def pole(canvas: Canvas, x: float, y: float) -> None:
    canvas.setFillColor(colors.white)
    canvas.setStrokeColor(NAVY)
    canvas.setLineWidth(1.6)
    canvas.rect(x - 3.5, y - 3.5, 7, 7, fill=1)


def draw_surface(canvas: Canvas) -> None:
    base(canvas, 2, "Как описать форму изогнутой детали?")
    # Project a quadratic rational Bézier patch (one NURBS span).
    heights = ((0, 42, 7), (90, 152, 95), (12, 62, 20))
    net = [[(97 + 138*i + 45*j, 135 + 44*j + heights[i][j])
            for j in range(3)] for i in range(3)]

    def surface(u: float, v: float) -> tuple[float, float]:
        bu = ((1-u)**2, 2*u*(1-u), u*u)
        bv = ((1-v)**2, 2*v*(1-v), v*v)
        weights = [(bu[i]*bv[j]*(1.3 if (i, j) == (1, 1) else 1), net[i][j])
                   for i in range(3) for j in range(3)]
        total = sum(w for w, _ in weights)
        return tuple(sum(w*point[k] for w, point in weights)/total for k in (0, 1))

    steps = [i / 32 for i in range(33)]
    edge = ([surface(u, 0) for u in steps] + [surface(1, v) for v in steps]
            + [surface(u, 1) for u in reversed(steps)] + [surface(0, v) for v in reversed(steps)])
    polyline(canvas, edge, TEAL, 2, SURFACE)
    for iso in (0.2, 0.4, 0.6, 0.8):
        polyline(canvas, (surface(iso, v) for v in steps), colors.HexColor("#76ACA9"), 1)
        polyline(canvas, (surface(u, iso) for u in steps), colors.HexColor("#76ACA9"), 1)
    canvas.setDash(5, 3)
    for line in [*net, *zip(*net)]:
        polyline(canvas, line, NAVY, 1.1)
    canvas.setDash()
    for row in net:
        for point in row:
            pole(canvas, *point)
    for u, v, offset in ((.14,.15,2), (.22,.7,-2), (.39,.31,2), (.55,.76,3), (.70,.12,-2), (.83,.53,2)):
        x, y = surface(u, v)
        measurement(canvas, x, y + offset)

    paragraph(canvas, "NURBS-поверхность", 522, 393, 360, 24, 30, NAVY, True)
    paragraph(canvas, "Математическая модель, которая описывает плавную форму панели.", 522, 344, 356, 21)
    measurement(canvas, 531, 226)
    paragraph(canvas, "Точки измерений получают на реальной детали.", 554, 241, 331, 19)
    pole(canvas, 531, 145)
    paragraph(canvas, "Управляющие точки задают форму модели.", 554, 160, 331, 19)
    label(canvas, "Схема панели и управляющей сетки", 72, 78, 15)
    reference(canvas, POLES, 72, 28)
    canvas.showPage()


def draw_sections(canvas: Canvas) -> None:
    base(canvas, 3, "Почему восстановить поверхность трудно?")
    label(canvas, "Точность по измерениям", 72, 378, 21)
    label(canvas, "Гладкость стыка", 510, 378, 21)
    # The middle point is vertically above the horizontal tangent at the crest.
    def profile(x):
        return 266 - 0.0018 * (x - 253)**2

    polyline(canvas, ((x, profile(x)) for x in range(83, 429, 3)), TEAL, 4)
    canvas.setDash(3, 2)
    canvas.setStrokeColor(AMBER)
    canvas.line(253, 266, 253, 298)
    canvas.setDash()
    for x, delta in ((105, 7), (161, -6), (208, 5), (253, 32), (309, -6), (372, 6), (404, -6)):
        measurement(canvas, x, profile(x) + delta)
    paragraph(canvas, "отклонение", 266, 303, 144, 16, 19, AMBER)
    path = canvas.beginPath()
    path.moveTo(516, 207)
    path.curveTo(572, 247, 628, 265, 694, 275)
    path.curveTo(743, 233, 806, 222, 871, 218)
    canvas.setLineWidth(4)
    canvas.setStrokeColor(TEAL)
    canvas.drawPath(path)
    canvas.setFillColor(AMBER)
    canvas.circle(694, 275, 4, stroke=0, fill=1)
    paragraph(canvas, "излом", 671, 312, 100, 16, 19, AMBER)
    paragraph(canvas, "Насколько далеко точки измерений от построенной поверхности?", 72, 175, 375, 20)
    paragraph(canvas, "Края сошлись. Если нужен плавный переход, наклон по обе стороны стыка должен совпадать.", 510, 175, 375, 20)
    label(canvas, "Схематические поперечные сечения", 72, 68, 15)
    reference(canvas, FIT, 72, 28)
    reference(canvas, CONTINUITY, 510, 28)
    canvas.showPage()


def draw_relevance(canvas: Canvas) -> None:
    base(canvas, 4, "Актуальность решаемой задачи")
    paragraph(canvas, "«Поверхность близка к точкам измерений. Почему на стыке виден излом?»", 72, 404, 811, 29, 37, NAVY, True)
    for x, heading, explanation, chunk in (
        (72, "Расстояние до точек", "В описании построения поверхности параметр Tol3D ограничивает отклонение от точек.", FIT),
        (510, "Поведение на общей границе", "OCCT отдельно описывает гладкость по касательной (G1) и работу с общим ребром двух граней.", CONTINUITY),
    ):
        label(canvas, heading, x, 278, 19)
        paragraph(canvas, explanation, x, 250, 373, 19)
        reference(canvas, chunk, x, 149, 14)
    reference(canvas, EDGE, 510, 121, 14)
    paragraph(canvas, "Оба объяснения нужны разработчику. Ссылки ведут к документации Open CASCADE Technology (OCCT) версии 7.9.0.", 72, 89, 809, 18)
    canvas.showPage()


def draw_goal(canvas: Canvas) -> None:
    base(canvas, 5, "Цель работы")
    label(canvas, "Что разработать", 72, 382)
    paragraph(canvas, "Инструмент для поиска по документации OCCT. Каждый найденный фрагмент можно будет проверить по ссылке на исходные строки.", 72, 350, 795, 25, 32, NAVY)
    label(canvas, "Что исследовать", 72, 218)
    paragraph(canvas, "Для каких вопросов термины и связи между понятиями помогают поднять прямое объяснение выше в выдаче?", 72, 186, 791, 25, 33, NAVY)
    canvas.showPage()


def draw_task(canvas: Canvas) -> None:
    base(canvas, 6, "Формулировка решаемой задачи")
    label(canvas, "Вход", 72, 381)
    paragraph(canvas, "«Почему на стыке виден излом?»", 72, 353, 326, 22, 28, NAVY, True)
    paragraph(canvas, "Для поиска нужны документы одной версии и понятия со связями, подтверждёнными источниками.", 72, 268, 326, 19)
    label(canvas, "Ожидаемый вид выдачи", 465, 381)
    paragraph(canvas, "Список фрагментов по порядку релевантности. Пример выдержки из справки о гладкости", 465, 353, 420, 20)
    paragraph(canvas, "«G1: tangency continuity all along the surface»", 465, 242, 415, 19, 25, NAVY, True)
    reference(canvas, CONTINUITY, 465, 163, 15)
    paragraph(canvas, "При расширении система укажет добавленный термин или связь. Инженер проверит геометрию и выберет способ исправления.", 72, 111, 809, 19)
    canvas.showPage()


def draw_methods(canvas: Canvas) -> None:
    base(canvas, 7, "Как будет устроен поиск?")
    for x, heading, rows in (
        (72, "Поиск по тексту", [("K", "По словам вопроса и именам функций."), ("V", "По сходству смысла вопроса и текста."), ("H", "Объединить обе выдачи с учётом мест в списках.")]),
        (507, "Дополнения к общему поиску H", [("H+T", "Добавить подходящие термины."), ("H+R", "Найти фрагмент по подтверждённой связи понятий."), ("H+T+R", "Применить оба способа.")]),
    ):
        label(canvas, heading, x, 382, 19)
        for i, (code, desc) in enumerate(rows):
            top = 339 - 72*i
            paragraph(canvas, code, x, top, 75, 16, 22, TEAL, True)
            paragraph(canvas, desc, x + 77, top, 302, 18, 24)
    paragraph(canvas, "Излом наводит инженера на вопрос о гладкости стыка. Онтология хранит названия понятий и связи между ними с опорой на документацию.", 72, 116, 807, 19)
    canvas.showPage()


def draw_stages(canvas: Canvas) -> None:
    base(canvas, 8, "Этапы решения")
    stages = [
        ("Источники", "Отобрать материалы OCCT и сохранить адрес каждой выдержки."),
        ("Понятия и связи", "Собрать термины и подтвердить связи текстом документации."),
        ("Прототип", "Реализовать шесть вариантов поиска на общем корпусе."),
        ("Оценка", "Подготовить отдельные вопросы и оценить фрагменты, скрыв способ поиска."),
        ("Анализ", "Сравнить позиции ответов и разобрать причины их изменения."),
    ]
    for i, (heading, desc) in enumerate(stages, 1):
        top = 404 - (i - 1)*66
        label(canvas, str(i), 72, top - 21, 17)
        paragraph(canvas, heading, 108, top, 238, 20, 26, NAVY, True)
        paragraph(canvas, desc, 346, top, 536, 19, 24)
    canvas.showPage()


def draw_evaluation(canvas: Canvas) -> None:
    base(canvas, 9, "Как проверить качество поиска?")
    paragraph(canvas, "Как высоко окажется фрагмент, который прямо отвечает на вопрос?", 72, 406, 779, 27, 35, NAVY, True)
    label(canvas, "Общие условия", 72, 284, 19)
    paragraph(canvas, "30 английских вопросов к английским документам. У шести вариантов одинаковый корпус и одинаковая длина выдачи.", 72, 251, 366, 20)
    label(canvas, "Оценка фрагмента", 510, 284, 19)
    for i, desc in enumerate(("Не помогает ответить", "Даёт часть нужных сведений", "Прямо отвечает на вопрос")):
        y = 238 - i*39
        label(canvas, str(i), 510, y, 18)
        paragraph(canvas, desc, 547, y + 17, 337, 19)
    paragraph(canvas, "Отдельно сравним русский вопрос, его машинный перевод и английский вариант.", 72, 88, 809, 18)
    canvas.showPage()


def draw_outcome(canvas: Canvas) -> None:
    base(canvas, 10, "Описание ожидаемого результата")
    label(canvas, "Для инженера", 72, 379)
    paragraph(canvas, "По вопросу о стыке панели можно будет открыть нужные строки документации и увидеть, какие термины или связи привели к ним.", 72, 348, 795, 25, 33, NAVY)
    label(canvas, "Для исследования", 72, 213)
    paragraph(canvas, "Прототип, корпус с адресами источников и сравнение шести вариантов покажут, где расширение помогает, где мешает и где выдача остаётся прежней.", 72, 182, 795, 23, 31, NAVY)
    canvas.showPage()


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(OUTPUT), pagesize=(PAGE_W, PAGE_H), pageCompression=1)
    canvas.setTitle("Обоснование темы ВКР — Чжао Сунтао")
    canvas.setAuthor("Чжао Сунтао")
    for draw in (draw_title, draw_surface, draw_sections, draw_relevance, draw_goal,
                 draw_task, draw_methods, draw_stages, draw_evaluation, draw_outcome):
        draw(canvas)
    canvas.save()
    print(OUTPUT)


if __name__ == "__main__":
    main()

from __future__ import annotations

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
OUTPUT = ROOT / "reports/slides/VKR_committee_proposal_ru.pdf"
PAGE_W, PAGE_H = 960, 540
NAVY = colors.HexColor("#18324B")
TEAL = colors.HexColor("#156B75")
TEXT = colors.HexColor("#263844")
MUTED = colors.HexColor("#667884")
RULE = colors.HexColor("#D8E2E6")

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


def base(canvas: Canvas, number: int, title: str, source: str = "") -> float:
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
    if source:
        canvas.drawString(72, 28, source[:118])
    canvas.drawRightString(888, 28, f"{number} / 10")
    return top


def bullets(canvas: Canvas, items: list[str], top: float, *, size: float = 19,
            width: float = 780, gap: float = 18) -> None:
    for item in items:
        canvas.setFillColor(TEAL)
        canvas.setFont("Arial-Bold", size)
        canvas.drawString(76, top - size, "•")
        top = paragraph(canvas, item, 104, top, width, size, size * 1.36) - gap
    if top < 62:
        raise ValueError(f"Slide body overflow: {top}")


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
    canvas.drawString(72, 56, "Представление темы и плана выпускной квалификационной работы · ноябрь 2026")
    canvas.drawRightString(888, 28, "1 / 10")
    canvas.showPage()


def draw_methods(canvas: Canvas) -> None:
    top = base(canvas, 6, "Методы сравнения", "BM25: Robertson и Zaragoza, 2009; E5: Wang и др., 2024; RRF: Cormack и др., 2009.")
    paragraph(canvas, "Базовые системы", 72, top, 378, 18, 24, TEAL, True)
    paragraph(canvas, "Онтологическое обогащение", 500, top, 388, 18, 24, TEAL, True)
    left = [
        ("K", "Лексический поиск BM25 по словам и API-именам."),
        ("V", "Векторный поиск по смысловому сходству запроса и фрагмента."),
        ("H", "Гибрид K и V со слиянием рангов RRF."),
    ]
    right = [
        ("H+T", "Контролируемое добавление предметных терминов."),
        ("H+R", "Поиск по подтверждённым диагностическим отношениям."),
        ("H+T+R", "Совместное применение терминов и отношений."),
    ]
    for x, rows in ((72, left), (500, right)):
        y = top - 45
        for label, description in rows:
            y = paragraph(canvas, label, x, y, 370, 18, 24, NAVY, True) - 6
            y = paragraph(canvas, description, x, y, 365, 17, 23) - 22
        if y < 60:
            raise ValueError(f"Methods slide overflow {y}")
    canvas.showPage()


def draw_slide(canvas: Canvas, number: int, title: str, items: list[str],
               source: str = "", size: float = 19, gap: float = 18) -> None:
    top = base(canvas, number, title, source)
    bullets(canvas, items, top, size=size, gap=gap)
    canvas.showPage()


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(OUTPUT), pagesize=(PAGE_W, PAGE_H), pageCompression=1)
    canvas.setTitle("Обоснование темы ВКР — Чжао Сунтао")
    canvas.setAuthor("Чжао Сунтао")
    draw_title(canvas)
    draw_slide(canvas, 2, "Актуальность задачи", [
        "Для моделирования NURBS-поверхностей нужны сведения о геометрии, аппроксимации, границах и допусках.",
        "В документации OCCT эти сведения распределены между разными классами и пакетами.",
        "Разработчику нужен фрагмент первоисточника с точным расположением, чтобы проверить найденное объяснение.",
    ], "Источник предметных примеров: официальная документация OCCT 7.9.0.")
    draw_slide(canvas, 3, "Конкретная проблема поиска", [
        "Один и тот же запрос может описывать API, геометрический термин или наблюдаемый дефект.",
        "Связанный фрагмент документации может использовать другие слова или находиться в другом классе.",
        "Расширение запроса способно помочь найти свидетельство, но также может увести поиск в сторону.",
    ])
    draw_slide(canvas, 4, "Цель исследования", [
        "Разработать средство поиска фрагментов технической документации с проверяемой ссылкой на источник.",
        "Исследовать, когда предметные термины и типизированные отношения меняют качество поиска относительно общей гибридной системы.",
        "Отдельно изучить влияние русского языка запроса на поиск по англоязычной документации.",
    ])
    draw_slide(canvas, 5, "Формулировка решаемой задачи", [
        "Вход: вопрос разработчика, корпус документов фиксированной версии и модель понятий с подтверждёнными связями.",
        "Выход: ранжированный список исходных фрагментов, URL и строки документа; для расширения — применённые термины и путь связи.",
        "Условие сравнения: одинаковые корпус, число итоговых результатов и бюджет кандидатов для всех конфигураций.",
    ], size=18)
    draw_methods(canvas)
    draw_slide(canvas, 7, "Этапы решения", [
        "Отобрать разрешённые источники OCCT, сохранить версии, исходный текст и позиции фрагментов.",
        "Построить понятия, варианты терминов и типизированные отношения с доказательствами.",
        "Реализовать базовые и обогащённые способы поиска с едиными ограничениями.",
        "Подготовить независимые вопросы и слепую человеческую оценку релевантности.",
        "Сравнить системы, разобрать ошибки и оформить воспроизводимый результат.",
    ], size=17, gap=12)
    draw_slide(canvas, 8, "План проверки", [
        "Английские вопросы и англоязычные источники образуют основной сравнительный эксперимент.",
        "Шесть конфигураций оцениваются по одним вопросам; релевантность фрагментов определяет человек по шкале 0–2.",
        "Основной показатель — nDCG@10; дополнительно оцениваются MRR@10, Success@5 и полнота в размеченном пуле.",
        "Русские вопросы и их машинный перевод рассматриваются отдельно, без смешения с основным сравнением.",
    ], "Метрики ранжирования: Järvelin и Kekäläinen, 2002; протокол ВКР.", size=17, gap=12)
    draw_slide(canvas, 9, "Ожидаемый результат", [
        "Воспроизводимый прототип поиска с возвратом исходного фрагмента и его положения в документации.",
        "Проверяемый корпус и предметная модель, где каждое расширение связано с текстовым основанием.",
        "Сравнение шести систем и анализ случаев полезного, бесполезного и ошибочного расширения.",
        "Практические рекомендации по использованию терминов и отношений при поиске знаний для NURBS-задач.",
    ], size=18, gap=15)
    draw_slide(canvas, 10, "Применение и границы работы", [
        "Средство ориентировано на разработчиков геометрических приложений и учебный разбор документации OCCT.",
        "Работа исследует поиск технических свидетельств; она не разрабатывает новый алгоритм восстановления поверхности.",
        "Вывод о преимуществе обогащения будет сделан только после независимой разметки и сравнения результатов.",
    ], size=18)
    canvas.save()
    print(OUTPUT)


if __name__ == "__main__":
    main()

"""Reprint the November report from the archived source in the bilingual DOCX."""
from __future__ import annotations

import base64
import hashlib
import re
import xml.etree.ElementTree as ET
import zipfile
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[2]
DOSSIER = ROOT / "thesis/Stage1_RU_ZH.docx"
REPORT = ROOT / "reports/stages/stage_report_ru.pdf"
INK = colors.HexColor("#152843")
MUTED = colors.HexColor("#4A5B71")
TEAL = colors.HexColor("#075F62")
GRID = colors.HexColor("#CCD7E0")


def report_source() -> str:
    """Word may renumber custom XML parts on save. Locate the source by its path."""
    with zipfile.ZipFile(DOSSIER) as doc:
        for name in doc.namelist():
            if not re.fullmatch(r"customXml/item\d+\.xml", name):
                continue
            archive = ET.fromstring(doc.read(name))
            if archive.tag != "stage1":
                continue
            record = archive.find("source[@path='reports/stages/stage_report_ru.md']")
            if record is not None:
                raw = base64.b64decode(record.text or "", validate=True)
                if hashlib.sha256(raw).hexdigest() != record.get("sha256"):
                    raise ValueError("The archived stage report failed its SHA-256 check")
                return raw.decode("utf-8-sig")
    raise ValueError(f"Missing archived stage report in {DOSSIER}")


def markup(value: str) -> str:
    value = escape(value.replace("`", "").replace("–", "-").replace("—", "-"))
    value = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                   lambda match: (f'<link href="{match[2]}" color="#075F62">{match[1]}</link>'
                                  if match[2].startswith("https://") else match[1]), value)
    return re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", value)


def add_table(story: list, rows: list[list[str]], table_style: ParagraphStyle) -> None:
    cells = [[Paragraph(markup(cell), table_style) for cell in row] for row in rows]
    table = Table(cells, colWidths=[60, 75, 72, 76, 102, 93], repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9F3F4")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F6F8FA")]),
        ("LINEBELOW", (0, 0), (-1, 0), .75, GRID),
        ("LINEBELOW", (0, -1), (-1, -1), .75, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.extend([table, Spacer(1, 10)])


def footer(canvas, doc) -> None:
    canvas.setStrokeColor(GRID)
    canvas.line(58, 49, A4[0] - 58, 49)
    canvas.setFont("Body", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(58, 34, "НГУ | Чжао Сунтао | Этапный отчёт ВКР")
    canvas.drawRightString(A4[0] - 58, 34, str(doc.page))


def main() -> None:
    fonts = Path(r"C:\Windows\Fonts")
    pdfmetrics.registerFont(TTFont("Body", str(fonts / "arial.ttf")))
    pdfmetrics.registerFont(TTFont("Body-Bold", str(fonts / "arialbd.ttf")))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold")
    base = ParagraphStyle("Body", fontName="Body", fontSize=10.4, leading=15,
                          spaceAfter=8, textColor=INK, alignment=TA_LEFT)
    title = ParagraphStyle("Title", parent=base, fontName="Body-Bold", fontSize=22,
                           leading=28, spaceAfter=13, keepWithNext=True)
    heading = ParagraphStyle("Heading", parent=base, fontName="Body-Bold", fontSize=14,
                             leading=19, spaceBefore=10, spaceAfter=6, textColor=TEAL, keepWithNext=True)
    metadata = ParagraphStyle("Meta", parent=base, textColor=MUTED, spaceAfter=12)
    cell = ParagraphStyle("Cell", parent=base, fontSize=9, leading=12, spaceAfter=0)
    story, table_rows = [], []
    for block in report_source().splitlines():
        line = block.strip()
        if line.startswith("|"):
            fields = [value.strip() for value in line.strip("|").split("|")]
            if not all(re.fullmatch(r"[:\- ]+", field) for field in fields):
                table_rows.append(fields)
            continue
        if table_rows:
            add_table(story, table_rows, cell)
            table_rows.clear()
        if line.startswith("# "):
            story.append(Paragraph(markup(line[2:]), title))
        elif line.startswith("## "):
            story.append(Paragraph(markup(line[3:]), heading))
        elif line:
            story.append(Paragraph(markup(line), metadata if line.startswith("Этапный отчёт") else base))
    document = SimpleDocTemplate(str(REPORT), pagesize=A4,
                                 leftMargin=58, rightMargin=58, topMargin=53, bottomMargin=64,
                                 title="Онтологическое обогащение поиска по документации OCCT",
                                 author="Чжао Сунтао")
    document.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    main()

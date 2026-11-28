"""Render the editable Markdown VAPT contribution as a paginated PDF."""

from __future__ import annotations

import html
import re
import textwrap
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
SOURCE = HERE / "RELAZIONE_FINALE_FASI_3_4.md"
OUTPUT = HERE / "RELAZIONE_FINALE_FASI_3_4.pdf"

pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Consolas", r"C:\Windows\Fonts\consola.ttf"))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold")

NAVY = colors.HexColor("#183047")
TEAL = colors.HexColor("#0B6573")
SLATE = colors.HexColor("#536678")
LIGHT = colors.HexColor("#F2F7F8")
LINE = colors.HexColor("#D8E2E7")

STYLES = {
    "h1": ParagraphStyle(
        "h1", fontName="Arial-Bold", fontSize=23, leading=27,
        textColor=NAVY, spaceAfter=14, keepWithNext=1,
    ),
    "h2": ParagraphStyle(
        "h2", fontName="Arial-Bold", fontSize=15, leading=18,
        textColor=NAVY, spaceBefore=5, spaceAfter=8, keepWithNext=1,
    ),
    "h3": ParagraphStyle(
        "h3", fontName="Arial-Bold", fontSize=10.7, leading=14,
        textColor=TEAL, spaceBefore=8, spaceAfter=4, keepWithNext=1,
    ),
    "body": ParagraphStyle(
        "body", fontName="Arial", fontSize=8.9, leading=12.5,
        textColor=NAVY, spaceAfter=6, splitLongWords=1,
    ),
    "bullet": ParagraphStyle(
        "bullet", fontName="Arial", fontSize=8.7, leading=12,
        textColor=NAVY, leftIndent=16, firstLineIndent=0,
        bulletIndent=4, bulletFontName="Arial", bulletFontSize=9,
        spaceAfter=4, splitLongWords=1,
    ),
    "code": ParagraphStyle(
        "code", fontName="Consolas", fontSize=7.4, leading=10.5,
        textColor=NAVY,
    ),
    "caption": ParagraphStyle(
        "caption", fontName="Arial", fontSize=7.7, leading=10.5,
        textColor=SLATE, alignment=TA_CENTER, spaceBefore=5, spaceAfter=10,
    ),
    "quote": ParagraphStyle(
        "quote", fontName="Arial", fontSize=8.7, leading=12.4,
        textColor=TEAL, leftIndent=8, spaceAfter=0,
    ),
}


def markup(raw: str) -> str:
    text = html.escape(raw.strip())
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(
        r"`([^`]+)`",
        lambda m: '<font name="Consolas" color="#0B6573">' + m.group(1) + "</font>",
        text,
    )
    return text


def footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.65)
    canvas.line(48, height - 33, width - 48, height - 33)
    canvas.line(48, 36, width - 48, 36)
    canvas.setFont("Arial", 7.4)
    canvas.setFillColor(SLATE)
    canvas.drawString(49, height - 27, "PROGETTO DI RED TEAM - VAPT  |  FASI 3 E 4")
    canvas.drawString(49, 25, "OWASP Juice Shop 20.2.0  |  laboratorio locale  |  15-16.10.2026")
    canvas.drawRightString(width - 49, 25, f"Pagina {doc.page}")
    canvas.restoreState()


def code_block(lines: list[str], width: float):
    wrapped = []
    for line in lines:
        if line:
            wrapped.extend(textwrap.wrap(line, width=110, break_long_words=False,
                                          break_on_hyphens=False) or [""])
        else:
            wrapped.append("")
    text = "\n".join(wrapped)
    box = Table([[Preformatted(text, STYLES["code"])]], colWidths=[width])
    box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("LINEBEFORE", (0, 0), (0, -1), 2, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return box


def image_figure(relative: str, caption: str, width: float):
    path = (HERE / relative).resolve()
    if not path.is_file() or PROJECT not in path.parents:
        raise FileNotFoundError(path)
    with PILImage.open(path) as im:
        w, h = im.size
    max_w = width - 12
    max_h = 292 if h > w else 260
    scale = min(max_w / w, max_h / h)
    figure = Image(str(path), width=w * scale, height=h * scale)
    figure.hAlign = "CENTER"
    return KeepTogether([
        Spacer(1, 4), figure,
        Paragraph(markup(caption), STYLES["caption"]),
    ])


def parse(source: str, width: float):
    story = []
    lines = source.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line == "<!-- pagebreak -->":
            story.append(PageBreak())
            i += 1
            continue
        if line.startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            story.append(code_block(code_lines, width))
            story.append(Spacer(1, 9))
            i += 1
            continue
        match_image = re.match(r"!\[(.+?)\]\((.+?)\)", line)
        if match_image:
            story.append(image_figure(match_image.group(2), match_image.group(1), width))
            i += 1
            continue
        if line.startswith("### "):
            story.append(Paragraph(markup(line[4:]), STYLES["h3"]))
            i += 1
            continue
        if line.startswith("## "):
            story.append(Paragraph(markup(line[3:]), STYLES["h2"]))
            i += 1
            continue
        if line.startswith("# "):
            story.append(Spacer(1, 26))
            story.append(Paragraph(markup(line[2:]), STYLES["h1"]))
            i += 1
            continue
        if line.startswith("- "):
            story.append(KeepTogether([
                Paragraph(markup(line[2:]), STYLES["bullet"], bulletText="•")
            ]))
            i += 1
            continue
        if line.startswith("> "):
            quote = Paragraph(markup(line[2:]), STYLES["quote"])
            box = Table([[quote]], colWidths=[width])
            box.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                ("LINEBEFORE", (0, 0), (0, -1), 2, TEAL),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.extend([box, Spacer(1, 6)])
            i += 1
            continue
        paragraph_lines = []
        while i < len(lines):
            candidate = lines[i]
            if not candidate.strip() or candidate.strip() == "<!-- pagebreak -->":
                break
            if candidate.startswith(("# ", "## ", "### ", "- ", "> ", "```", "![")):
                break
            paragraph_lines.append(candidate)
            i += 1
        if paragraph_lines:
            content = "<br/>".join(markup(x) for x in paragraph_lines)
            story.append(Paragraph(content, STYLES["body"]))
        else:
            raise ValueError(f"Unparsed line {i + 1}: {lines[i]}")
    return story


def main():
    document = SimpleDocTemplate(
        str(OUTPUT), pagesize=A4,
        leftMargin=49, rightMargin=49,
        topMargin=48, bottomMargin=47,
        title="Progetto di Red Team - VAPT | Exploitation e Post-Exploitation",
        author="Leonardo - contributo fasi 3 e 4, con supporto Codex",
        subject="Relazione cronologica del laboratorio OWASP Juice Shop locale",
    )
    story = parse(SOURCE.read_text(encoding="utf-8"), document.width)
    document.build(story, onFirstPage=footer, onLaterPages=footer)
    print(OUTPUT)


if __name__ == "__main__":
    main()

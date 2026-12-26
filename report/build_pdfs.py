"""Build the CFO memo and analytical report PDFs from their Markdown sources."""
from pathlib import Path
import re
from markdown_it import MarkdownIt
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

ROOT = Path(__file__).resolve().parent
PAGE_W, PAGE_H = letter
INK = colors.HexColor("#14232b")
MUTED = colors.HexColor("#55656d")
RULE = colors.HexColor("#cbd4d8")
PALE = colors.HexColor("#edf2f4")

def clean(s: str) -> str:
    for a, b in (("–", "-"), ("—", "-"), ("−", "-"), ("‑", "-"), ("⁻", "-"), ("×", "x"), ("≥", ">="), ("≤", "<="), ("≈", "~"), ("χ²", "chi-square"), ("⁰", "0"), ("¹", "1"), ("²", "2"), ("³", "3"), ("⁴", "4"), ("⁵", "5"), ("⁶", "6"), ("⁷", "7"), ("⁸", "8"), ("⁹", "9")):
        s = s.replace(a, b)
    s = s.replace("<strong>", "<b>").replace("</strong>", "</b>")
    s = s.replace("<em>", "<i>").replace("</em>", "</i>")
    s = re.sub(r"<code>(.*?)</code>", r"<font name='ArialMono'>\1</font>", s)
    return s

def setup_styles(memo: bool):
    regular = "C:/Windows/Fonts/arial.ttf"
    bold = "C:/Windows/Fonts/arialbd.ttf"
    italic = "C:/Windows/Fonts/ariali.ttf"
    bolditalic = "C:/Windows/Fonts/arialbi.ttf"
    for name, path in (("Arial", regular), ("Arial-Bold", bold), ("Arial-Italic", italic), ("Arial-BoldItalic", bolditalic)):
        if Path(path).exists():
            pdfmetrics.registerFont(TTFont(name, path))
    pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-BoldItalic")
    mono = "C:/Windows/Fonts/consola.ttf"
    pdfmetrics.registerFont(TTFont("ArialMono", mono if Path(mono).exists() else regular))
    body = 8.55 if memo else 9.1
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("BodyZip", parent=styles["BodyText"], fontName="Arial", fontSize=body, leading=body*1.27, textColor=INK, spaceAfter=5 if memo else 6, alignment=TA_LEFT, allowWidows=0, allowOrphans=0))
    styles.add(ParagraphStyle("TitleZip", parent=styles["Title"], fontName="Arial-Bold", fontSize=17 if memo else 20, leading=1.12*(17 if memo else 20), textColor=INK, alignment=TA_LEFT, spaceAfter=6 if memo else 10, keepWithNext=True))
    styles.add(ParagraphStyle("H2Zip", parent=styles["Heading2"], fontName="Arial-Bold", fontSize=10.2 if memo else 12.2, leading=12.2 if memo else 14.5, textColor=INK, spaceBefore=8 if memo else 14, spaceAfter=3 if memo else 5, keepWithNext=True))
    styles.add(ParagraphStyle("H3Zip", parent=styles["Heading3"], fontName="Arial-Bold", fontSize=9.3, leading=11, textColor=INK, spaceBefore=8, spaceAfter=3, keepWithNext=True))
    styles.add(ParagraphStyle("SmallZip", parent=styles["BodyText"], fontName="Arial", fontSize=7.5, leading=9, textColor=MUTED, spaceAfter=3))
    styles.add(ParagraphStyle("CellZip", parent=styles["BodyText"], fontName="Arial", fontSize=7.15 if memo else 7.4, leading=8.5 if memo else 8.9, textColor=INK, spaceAfter=0, splitLongWords=1))
    styles.add(ParagraphStyle("HeadCellZip", parent=styles["CellZip"], fontName="Arial-Bold", textColor=INK))
    return styles

def inline(md, text):
    html = clean(md.renderInline(text))
    return html or " "

def parse_markdown(path: Path, styles, avail_width: float):
    md = MarkdownIt("commonmark", {"html": False, "linkify": False}).enable("table")
    tokens = md.parse(path.read_text(encoding="utf-8"))
    story = []
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t.type == "heading_open":
            nxt = tokens[i+1]
            level = int(t.tag[1:])
            style = styles["TitleZip"] if level == 1 else styles["H2Zip"] if level == 2 else styles["H3Zip"]
            story.append(Paragraph(inline(md, nxt.content), style))
            i += 3
            continue
        if t.type == "paragraph_open" and i + 1 < len(tokens) and tokens[i+1].type == "inline":
            story.append(Paragraph(inline(md, tokens[i+1].content), styles["BodyZip"]))
            i += 3
            continue
        if t.type == "bullet_list_open" or t.type == "ordered_list_open":
            ordered = t.type == "ordered_list_open"
            i += 1
            number = 1
            while i < len(tokens) and tokens[i].type != ("ordered_list_close" if ordered else "bullet_list_close"):
                if tokens[i].type == "list_item_open":
                    i += 1
                    pieces = []
                    while i < len(tokens) and tokens[i].type != "list_item_close":
                        if tokens[i].type == "inline":
                            pieces.append(inline(md, tokens[i].content))
                        i += 1
                    prefix = f"{number}. " if ordered else "- "
                    story.append(Paragraph(prefix + " ".join(pieces), styles["BodyZip"]))
                    number += 1
                i += 1
            i += 1
            continue
        if t.type == "table_open":
            rows, row, in_cell, header = [], [], False, True
            i += 1
            while i < len(tokens) and tokens[i].type != "table_close":
                typ = tokens[i].type
                if typ in ("thead_close", "tbody_open"):
                    header = False
                elif typ == "tr_open":
                    row = []
                elif typ in ("th_open", "td_open"):
                    in_cell = True
                elif typ == "inline" and in_cell:
                    row.append(Paragraph(inline(md, tokens[i].content), styles["HeadCellZip"] if header else styles["CellZip"]))
                elif typ in ("th_close", "td_close"):
                    in_cell = False
                elif typ == "tr_close":
                    rows.append(row)
                i += 1
            if rows:
                n = max(len(r) for r in rows)
                lengths = [max([len(re.sub("<.*?>", "", md.renderInline(tokens[j].content))) for j in range(len(tokens)) if tokens[j].type == "inline"][:1] or [8]) for _ in range(n)]
                # Allocate extra width to prose columns and keep identifier columns compact.
                col_text = [max((len(re.sub(r"<.*?>", "", c.getPlainText())) for r in rows for c in [r[k]] if k < len(r)), default=8) for k in range(n)]
                weights = [max(6, min(52, x)) for x in col_text]
                if n == 2:
                    weights = [1.0, 2.4]
                elif n >= 4 and col_text[0] <= 6:
                    weights[0] = 6
                total = sum(weights)
                widths = [avail_width * w / total for w in weights]
                tbl = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
                tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0,0), (-1,0), PALE), ("TEXTCOLOR", (0,0), (-1,0), INK),
                    ("GRID", (0,0), (-1,-1), .35, RULE), ("VALIGN", (0,0), (-1,-1), "TOP"),
                    ("LEFTPADDING", (0,0), (-1,-1), 4), ("RIGHTPADDING", (0,0), (-1,-1), 4),
                    ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 3),
                    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f7f9fa")]),
                ]))
                story.extend([tbl, Spacer(1, 5)])
            i += 1
            continue
        if t.type == "hr":
            story.append(Spacer(1, 5))
            i += 1
            continue
        i += 1
    return story

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(.5)
    canvas.line(doc.leftMargin, .38*inch, PAGE_W-doc.rightMargin, .38*inch)
    canvas.setFont("Arial", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(doc.leftMargin, .23*inch, "Zippto Midnight Ledger | Evidence cutoff 22 November 2026 IST")
    canvas.drawRightString(PAGE_W-doc.rightMargin, .23*inch, str(doc.page))
    canvas.restoreState()

def build(stem: str, memo: bool = False):
    src = ROOT / f"{stem}.md"
    out = ROOT / f"{stem}.pdf"
    styles = setup_styles(memo)
    margin = .47*inch if memo else .62*inch
    doc = SimpleDocTemplate(str(out), pagesize=letter, rightMargin=margin, leftMargin=margin, topMargin=.48*inch if memo else .55*inch, bottomMargin=.48*inch, title=src.stem.replace("_", " "), author="Zippto Midnight Ledger")
    story = parse_markdown(src, styles, PAGE_W-2*margin)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return out

if __name__ == "__main__":
    print(build("CFO_Memo", memo=True))
    print(build("Midnight_Ledger_Analytical_Report"))

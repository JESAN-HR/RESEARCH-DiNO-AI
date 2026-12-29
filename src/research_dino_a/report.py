"""Explicit, local PDF exports. No path or manuscript-derived metadata."""
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from . import NAME, VERSION
from .prose import HEADINGS
from .storage import local_path
from .model import SPEC
from .scoring import EXCLUDED, LEGEND

NAVY, TEAL, GRAY = "#142F49", "#00685F", "#436079"


def _fonts():
    import reportlab
    folder = Path(reportlab.__file__).parent / "fonts"
    if "Dino" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("Dino", str(folder / "Vera.ttf")))
        pdfmetrics.registerFont(TTFont("DinoBold", str(folder / "VeraBd.ttf")))


def _page(c, doc):
    c.saveState()
    c.setFillColor(colors.HexColor(TEAL))
    c.setFont("DinoBold", 11)
    c.drawString(46, 796, NAME)
    c.setFont("Dino", 9)
    c.drawRightString(549, 796, "ENGLISH    /    LOCAL REVIEW")
    c.setStrokeColor(colors.HexColor("#BCCED4"))
    for y in (781, 55):
        c.line(46, y, 549, y)
    c.setFillColor(colors.HexColor(GRAY))
    c.drawString(46, 35, "Experimental   /   Cannot establish authorship or misconduct")
    c.drawRightString(549, 35, f"Report page {doc.page}")
    c.restoreState()


def export(path, text, result, summary_only=False, *, include_excluded=False):
    if summary_only and include_excluded:
        raise ValueError("Summary-only reports cannot include excerpts.")
    if not result.summary["complete"]:
        raise ValueError("Incomplete scan.")
    path = local_path(path)
    if path.suffix.lower() != ".pdf":
        raise ValueError("PDF required.")
    _fonts()
    stream = BytesIO()
    doc = SimpleDocTemplate(stream, pagesize=A4, rightMargin=40, leftMargin=40,
                            topMargin=75, bottomMargin=70, title=NAME, author=NAME, creator=NAME)
    story = []

    def para(value, size=10, color=NAVY, bold=False, fill=None, keep=False):
        style = ParagraphStyle("local", fontName="DinoBold" if bold else "Dino",
                               fontSize=size, leading=size*1.5, textColor=colors.HexColor(color),
                               backColor=colors.HexColor(fill) if fill else None,
                               borderPadding=6 if fill else 0, spaceAfter=12, keepWithNext=keep)
        story.append(Paragraph(escape(value), style))

    s = result.summary
    para("Summary only" if summary_only else "Writing review", 23, bold=True)
    calibration = SPEC["calibration"] or "unavailable"
    para(f"App {VERSION}   /   {SPEC['name']}   /   CPU   /   Calibration {calibration}", 9, TEAL)
    para(f"{s['eligible']:,} analyzed words  /  {s['excluded']:,} excluded words", 13, bold=True)
    para(s["message"] + " " + result.warning, 11)
    para("AI editing and formal academic writing can affect results. A higher raw value means "
         "a stronger model response to the AI-generated class. It cannot measure the share of "
         "words written by AI. Both false alarms and missed detections are possible.", color=GRAY)
    para(LEGEND, 10, TEAL, bold=True)
    sections = defaultdict(lambda: [0, 0])
    titles = {}
    for item in result.findings:
        sections[item.section][item.status == EXCLUDED] += item.words
        if not summary_only and not item.manual_exclusion and item.reason in {"Heading", "References heading"}:
            title = text[item.start:item.end].strip().casefold().strip("# :.")
            if title in HEADINGS | {"references", "bibliography", "works cited"}:
                titles[item.section] = title.capitalize()
    rows = [["Source section", "Analyzed words", "Excluded words"]]
    for i, (section, (analyzed, excluded)) in enumerate(sorted(sections.items()), 1):
        rows.append([titles.get(section, f"Section {i}"), str(analyzed), str(excluded)])
    table = Table(rows, colWidths=[197, 153, 153], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), "Dino"), ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#EAF4F3"), colors.white]),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    story += [table, Spacer(1, 23)]
    if not summary_only and result.findings:
        para("Passage excerpts", 16, bold=True, keep=True)
        disclosure = "Includes excluded excerpts by request." if include_excluded else "Excluded excerpts withheld."
        para(f"{disclosure} Source locations refer to the preview. Up to 320 characters per excerpt. "
             "Unsupported characters appear as [U+code].", 9, GRAY, keep=True)
        supported = pdfmetrics.getFont("Dino").face.charWidths
        for idx, f in enumerate(result.findings, 1):
            score = f"Raw {f.raw:.6f}" if f.raw is not None else f.reason
            if f.manual_exclusion:
                score = "Manually unchecked" + (f" ({f.reason})" if f.reason != "User selection" else "")
            para(f"{idx}   /   Source {f.location}   /   {f.status}   /   {score}   /   {f.words} {'word' if f.words == 1 else 'words'}",
                 9, TEAL, True, keep=True)
            if f.context:
                para("Includes neighboring context from " + f.context_location + ".", 9, GRAY, keep=True)
            if f.status == EXCLUDED and not include_excluded:
                para("Excluded excerpt withheld.", 9, GRAY, fill="#EBF0F3")
                continue
            snippet = " ".join(text[f.start:f.start+min(320, f.end-f.start)].split())
            snippet = "".join(c if ord(c) in supported else f"[U+{ord(c):04X}]" for c in snippet)
            para(snippet + ("..." if f.end-f.start > 320 else ""), 10,
                 fill="#FFF2D8" if f.status != EXCLUDED else "#EBF0F3")
            story.append(Spacer(1, 7))
    doc.build(story, onFirstPage=_page, onLaterPages=_page)
    # Never overwrite a manuscript or existing export.
    with path.open("xb") as out:
        out.write(stream.getbuffer())

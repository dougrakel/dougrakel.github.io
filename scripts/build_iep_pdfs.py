"""Builds the Present Levels and Behavior Intervention Plan PDFs from the text files in scripts/iep/."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
FONT = "Carlito"
GRAY = RGBColor(0x59, 0x59, 0x59)
DOCS = [
    {
        "source": "scripts/iep/present-levels.txt",
        "output": "lessons/present-levels/files/Present Levels and Annual Goals - Sample Student.pdf",
        "title": "Present Levels and Annual Goals – Sample Student",
        "header": "Example Student – Present Levels and Annual Goals (Annual IEP 12/10/2026)",
    },
    {
        "source": "scripts/iep/behavior-plan.txt",
        "output": "lessons/behavior-plan/files/Behavior Intervention Plan - Sample Student.pdf",
        "title": "Behavior Intervention Plan – Sample Student",
        "header": "Example Student – Behavior Intervention Plan (12/10/2026)",
    },
]


def add_runs(par, text, size=11, italic=False, color=None):
    """Adds text to a paragraph, with **bold** parts in bold."""
    for i, part in enumerate(re.split(r"\*\*", text)):
        if not part:
            continue
        run = par.add_run(part)
        run.bold = i % 2 == 1
        run.italic = italic
        run.font.size = Pt(size)
        if color:
            run.font.color.rgb = color


def spacing(par, before=0, after=6, keep=False):
    fmt = par.paragraph_format
    fmt.space_before, fmt.space_after = Pt(before), Pt(after)
    fmt.keep_with_next = keep


def field(par, code):
    for kind in ("begin", None, "end"):
        run = par.add_run()
        run.font.size, run.font.color.rgb = Pt(9), GRAY
        if kind:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
        else:
            el = OxmlElement("w:instrText")
            el.text = code
        run._r.append(el)


def shade(cell, fill):
    el = OxmlElement("w:shd")
    el.set(qn("w:val"), "clear")
    el.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(el)


def style_heading(doc, name, size, underline=False):
    st = doc.styles[name]
    st.font.name, st.font.size, st.font.bold = FONT, Pt(size), True
    st.font.underline, st.font.italic = underline, False
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.rPr.rFonts.set(qn("w:asciiTheme"), "")
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        st.element.rPr.rFonts.attrib.pop(qn(attr), None)
    st.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)


def add_table(doc, rows):
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r, row in enumerate(rows):
        total = row[0].endswith("Total")
        for c, text in enumerate(row):
            cell = table.cell(r, c)
            par = cell.paragraphs[0]
            spacing(par, 3, 3, keep=r < len(rows) - 1)
            run = par.add_run(text)
            run.font.size = Pt(10)
            run.bold = r == 0 or total
            if r == 0:
                shade(cell, "DCE4F2")
            elif total:
                shade(cell, "F2F2F2")
    head = table.rows[0]._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    head.append(el)
    spacing(doc.add_paragraph(), 0, 2)


def build(spec):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    sec.left_margin = sec.right_margin = Inches(1)
    sec.top_margin, sec.bottom_margin = Inches(1), Inches(0.9)
    sec.header_distance, sec.footer_distance = Inches(0.45), Inches(0.45)
    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = FONT, Pt(11)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    style_heading(doc, "Title", 16)
    title_ppr = doc.styles["Title"].element.pPr
    for el in title_ppr.findall(qn("w:pBdr")):
        title_ppr.remove(el)
    header_ppr = doc.styles["Header"].element.pPr
    for el in header_ppr.findall(qn("w:tabs")):
        header_ppr.remove(el)
    style_heading(doc, "Heading 1", 14)
    style_heading(doc, "Heading 2", 11, underline=True)
    style_heading(doc, "Heading 3", 11)
    doc.core_properties.title = spec["title"]
    doc.core_properties.author = "Portfolio sample"
    doc.core_properties.language = "en-US"

    head = sec.header.paragraphs[0]
    head.paragraph_format.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT)
    add_runs(head, spec["header"] + "\tSample – Fictional Student", 9, color=GRAY)
    foot = sec.footer.paragraphs[0]
    foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_runs(foot, "Page ", 9, color=GRAY)
    field(foot, "PAGE")

    lines = (ROOT / spec["source"]).read_text(encoding="utf-8").splitlines()
    table = []
    for i, line in enumerate(lines):
        if line.startswith("| "):
            table.append([c.strip() for c in line[2:].split("|")])
            if i + 1 == len(lines) or not lines[i + 1].startswith("| "):
                add_table(doc, table)
                table = []
            continue
        number = re.match(r"(\d+)\. (.*)", line)
        if line.startswith("# "):
            par = doc.add_paragraph(line[2:], style="Title")
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            spacing(par, 0, 4)
        elif line.startswith("@c ") or line.startswith("@i "):
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            italic = line.startswith("@i ")
            add_runs(par, line[3:].replace(" • ", "  •  "), 10 if italic else 11, italic=italic)
            spacing(par, 4 if italic else 0, 8 if italic else 0)
        elif line.startswith("#### "):
            spacing(doc.add_paragraph(line[5:], style="Heading 3"), 6, 3, keep=True)
        elif line.startswith("### "):
            spacing(doc.add_paragraph(line[4:], style="Heading 2"), 8, 4, keep=True)
        elif line.startswith("## "):
            spacing(doc.add_paragraph(line[3:], style="Heading 1"), 14, 6, keep=True)
        elif line.startswith("- "):
            par = doc.add_paragraph(style="List Bullet")
            par.paragraph_format.left_indent = Inches(0.5)
            par.paragraph_format.first_line_indent = Inches(-0.25)
            add_runs(par, line[2:])
            spacing(par, 0, 4)
        elif number:
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Inches(0.5)
            par.paragraph_format.first_line_indent = Inches(-0.25)
            par.paragraph_format.tab_stops.add_tab_stop(Inches(0.5))
            add_runs(par, f"{number.group(1)}.\t{number.group(2)}")
            spacing(par, 0, 4)
        elif line.strip():
            par = doc.add_paragraph()
            add_runs(par, line)
            spacing(par, 0, 6, keep=i + 1 < len(lines) and lines[i + 1].startswith("| "))

    with tempfile.TemporaryDirectory() as tmp:
        docx = Path(tmp) / "document.docx"
        doc.save(docx)
        export = 'pdf:writer_pdf_Export:{"UseTaggedPDF":{"type":"boolean","value":"true"},"DisplayPDFDocumentTitle":{"type":"boolean","value":"true"}}'
        subprocess.run(
            ["soffice", "--headless", "--convert-to", export, "--outdir", tmp, str(docx)],
            check=True, capture_output=True,
        )
        (ROOT / spec["output"]).write_bytes((Path(tmp) / "document.pdf").read_bytes())
    print("Built", spec["output"])


if __name__ == "__main__":
    for spec in DOCS:
        if len(sys.argv) < 2 or sys.argv[1] in spec["source"]:
            build(spec)

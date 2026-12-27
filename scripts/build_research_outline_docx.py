"""Build the versioned research outline DOCX from its Markdown source."""

from __future__ import annotations

import argparse
import hashlib
import pathlib
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


def set_font(run, size: float | None = None, bold: bool | None = None) -> None:
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def configure_styles(document: Document) -> None:
    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    for name, size, before, after in [
        ("Heading 2", 14, 12, 6),
        ("Heading 3", 12, 6, 3),
    ]:
        style = document.styles[name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("第 ")
    set_font(run, 9)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    field_run = paragraph.add_run()
    field_run._r.append(begin)
    field_run._r.append(instruction)
    field_run._r.append(end)
    set_font(field_run, 9)
    tail = paragraph.add_run(" 页")
    set_font(tail, 9)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=pathlib.Path)
    parser.add_argument("output", type=pathlib.Path)
    args = parser.parse_args()
    source = args.source.resolve()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    lines = source.read_text(encoding="utf-8").splitlines()

    document = Document()
    section = document.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.3)
    section.right_margin = Cm(2.3)
    configure_styles(document)
    document.core_properties.title = next(
        line.removeprefix("# ").strip()
        for line in lines
        if line.startswith("# ")
    )
    document.core_properties.author = "Research working manuscript"
    document.core_properties.comments = (
        f"Generated from {source.name}; source SHA-256 "
        f"{hashlib.sha256(source.read_bytes()).hexdigest()}"
    )

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("# "):
            paragraph = document.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_after = Pt(12)
            set_font(paragraph.add_run(line[2:]), 18, True)
        elif line.startswith("## "):
            paragraph = document.add_paragraph(style="Heading 2")
            set_font(paragraph.add_run(line[3:]), 14, True)
        elif line.startswith("### "):
            paragraph = document.add_paragraph(style="Heading 3")
            set_font(paragraph.add_run(line[4:]), 12, True)
        elif re.match(r"^[-*] ", line):
            paragraph = document.add_paragraph(style="List Bullet")
            paragraph.paragraph_format.line_spacing = 1.5
            set_font(paragraph.add_run(line[2:]), 11)
        elif re.match(r"^\d+\. ", line):
            paragraph = document.add_paragraph(style="List Number")
            paragraph.paragraph_format.line_spacing = 1.5
            set_font(paragraph.add_run(re.sub(r"^\d+\. ", "", line)), 11)
        else:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.line_spacing = 1.5
            set_font(paragraph.add_run(line), 11)

    footer = section.footer.paragraphs[0]
    add_page_number(footer)
    zoom = document.settings.element.find(qn("w:zoom"))
    if zoom is not None:
        zoom.set(qn("w:percent"), "100")
    document.save(output)
    print(output)


if __name__ == "__main__":
    main()

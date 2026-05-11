from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from datetime import date


def write_docx(problems, output_path, count):
    doc = Document()

    # --- Page setup: A4 portrait, 10mm margins ---
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1)
    section.bottom_margin = Cm(1)
    section.left_margin = Cm(1)
    section.right_margin = Cm(1)

    # --- Title ---
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(12)
    run = title.add_run(f"第 {count} 次口算练习")
    run.font.size = Pt(22)
    run.font.name = "楷体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "楷体")

    # --- Build table ---
    rows = 20
    cols = 5
    table = doc.add_table(rows=rows, cols=cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    col_width = Cm(19) / cols  # 21 - 2 = 19cm usable, 5 cols

    # Remove default cell margins so 20 rows fit on one page
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else tbl.makeelement(qn("w:tblPr"), {})
    cell_mar = tblPr.makeelement(qn("w:tblCellMar"), {})
    for edge in ("top", "left", "bottom", "right"):
        m = cell_mar.makeelement(qn(f"w:{edge}"), {qn("w:w"): "0", qn("w:type"): "dxa"})
        cell_mar.append(m)
    tblPr.append(cell_mar)

    # A4 297mm - 10mm*2 margins = 277mm; title ~10mm; 267mm / 20 = 13.35mm
    # 1 cm = 567 twips; 1.335cm * 567 ≈ 720 twips (slightly conservative)
    row_twips = 720

    for i, row in enumerate(table.rows):
        tr = row._tr
        trPr = tr.get_or_add_trPr()
        trHeight = trPr.makeelement(qn("w:trHeight"), {qn("w:val"): str(row_twips), qn("w:hRule"): "exact"})
        trPr.append(trHeight)

        for j, cell in enumerate(row.cells):
            idx = i * cols + j
            text = ""
            if idx < len(problems):
                p = problems[idx]
                text = f"{p['a']} {p['op']} {p['b']} ="

            # Clear default paragraph
            cell.paragraphs[0].clear()

            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = Pt(14)

            # Vertical centering
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            vAlign = tcPr.makeelement(qn("w:vAlign"), {qn("w:val"): "center"})
            tcPr.append(vAlign)

            run = p.add_run(text)
            run.font.size = Pt(14)
            run.font.name = "宋体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

            # Set column width
            cell.width = col_width

    # --- Output filename: 口算练习_第n次_YYYY-MM-DD.docx ---
    today = date.today().strftime("%Y-%m-%d")
    filename = f"口算练习_第{count}次_{today}.docx"
    import os

    full_path = os.path.join(output_path, filename)
    doc.save(full_path)
    return full_path


def write_vertical_docx(problems, output_path, count):
    doc = Document()

    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1)
    section.bottom_margin = Cm(1)
    section.left_margin = Cm(1)
    section.right_margin = Cm(1)

    # --- Title ---
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(6)
    title.paragraph_format.space_before = Pt(0)
    run = title.add_run(f"第 {count} 次笔算练习")
    run.font.size = Pt(18)
    run.font.name = "楷体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "楷体")

    # --- Build table: 8 rows x 4 cols ---
    rows = 8
    cols = 4
    table = doc.add_table(rows=rows, cols=cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    col_width = Cm(19) / cols

    # Remove cell margins
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else tbl.makeelement(qn("w:tblPr"), {})
    cell_mar = tblPr.makeelement(qn("w:tblCellMar"), {})
    for edge in ("top", "left", "bottom", "right"):
        m = cell_mar.makeelement(qn(f"w:{edge}"), {qn("w:w"): "0", qn("w:type"): "dxa"})
        cell_mar.append(m)
    tblPr.append(cell_mar)

    # 18pt title ~1cm; 26.7cm / 8 rows = 3.34cm; use 1820 for generous safety margin
    row_twips = 1820

    for i, row in enumerate(table.rows):
        tr = row._tr
        trPr = tr.get_or_add_trPr()
        trHeight = trPr.makeelement(qn("w:trHeight"), {qn("w:val"): str(row_twips), qn("w:hRule"): "exact"})
        trPr.append(trHeight)

        for j, cell in enumerate(row.cells):
            idx = i * cols + j
            text = ""
            if idx < len(problems):
                p = problems[idx]
                text = f"{p['a']} {p['op']} {p['b']} ="

            cell.paragraphs[0].clear()
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = Pt(14)

            # Top alignment — leave blank space below for writing
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            vAlign = tcPr.makeelement(qn("w:vAlign"), {qn("w:val"): "top"})
            tcPr.append(vAlign)

            run = p.add_run(text)
            run.font.size = Pt(14)
            run.font.name = "宋体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

            cell.width = col_width

    # --- Output ---
    # Remove trailing empty paragraph that causes blank page 2
    body = doc.element.body
    last = body[-1]
    if last.tag == qn("w:p"):
        runs = last.findall(qn("w:r"))
        if len(runs) == 0:
            body.remove(last)

    today = date.today().strftime("%Y-%m-%d")
    filename = f"笔算练习_第{count}次_{today}.docx"
    import os

    full_path = os.path.join(output_path, filename)
    doc.save(full_path)
    return full_path

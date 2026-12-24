import io
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Mm, Pt


def _set_cell_borders(cell, **edges):
    """Set specific XML borders on a table cell. Each edge is (sz, color, val)."""
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = tc_pr.find(qn("w:tcBorders"))
    if tc_borders is None:
        tc_borders = OxmlElement("w:tcBorders")
        tc_pr.append(tc_borders)
    for edge, spec in edges.items():
        sz, color, val = spec
        el = tc_borders.find(qn(f"w:{edge}"))
        if el is None:
            el = OxmlElement(f"w:{edge}")
            tc_borders.append(el)
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)


def _set_table_borders(table, color="000000", sz=6):
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        "</w:tblBorders>"
    )
    tbl_pr.append(borders)


def _remove_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/>'
        '<w:bottom w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tbl_pr.append(borders)


def _set_cell_margins(cell, top=55, bottom=55, left=80, right=80):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def _set_run(p, text, size=10, bold=False, underline=False):
    run = p.add_run(str(text))
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.underline = underline
    return run


def _fill_kv_cell(cell, label, value):
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    _set_run(p, f"{label}:  ", size=10, bold=False)
    _set_run(p, value or " ", size=10, underline=False)
    _set_cell_margins(cell, top=35, bottom=35, left=40, right=80)
    _set_cell_borders(cell, bottom=(4, "444444", "dotted"))


def build_bill_docx(bill, bill_items, basic_details, bank_details) -> io.BytesIO:
    """Build a single-page A4 Word (.docx) copy of the official DAVV exam bill."""
    basic = basic_details or {}
    bank = bank_details or {}

    doc = Document()

    # Configure A4 page & tight balanced margins
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(12)
    section.bottom_margin = Mm(12)
    section.left_margin = Mm(13)
    section.right_margin = Mm(13)

    # Default Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)

    # Official Header
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(1)
    _set_run(p_title, "School of Data Science and Forecasting", size=14, bold=True)

    p_univ = doc.add_paragraph()
    p_univ.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_univ.paragraph_format.space_after = Pt(4)
    _set_run(p_univ, "Devi Ahilya Vishwavidyalaya, Indore", size=11.5)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(10)
    _set_run(
        p_sub,
        "Bill for setting question paper and examining of answer books etc.",
        size=11,
        underline=True,
    )

    # Basic Details (2-column borderless grid with dotted underlines)
    basic_tbl = doc.add_table(rows=3, cols=2)
    basic_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _remove_table_borders(basic_tbl)
    _fill_kv_cell(basic_tbl.cell(0, 0), "Name", basic.get("name") or "")
    _fill_kv_cell(basic_tbl.cell(0, 1), "Designation", basic.get("designation") or "")
    _fill_kv_cell(basic_tbl.cell(1, 0), "Mobile No.", basic.get("mobile_no") or "")
    _fill_kv_cell(basic_tbl.cell(1, 1), "Email ID", basic.get("email_id") or "")
    addr_cell = basic_tbl.cell(2, 0).merge(basic_tbl.cell(2, 1))
    _fill_kv_cell(addr_cell, "Address", basic.get("address") or "")

    # Bank Account Details
    p_bank = doc.add_paragraph()
    p_bank.paragraph_format.space_before = Pt(8)
    p_bank.paragraph_format.space_after = Pt(3)
    _set_run(p_bank, "Bank Account Details:", size=10, bold=True)

    bank_tbl = doc.add_table(rows=2, cols=2)
    bank_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _remove_table_borders(bank_tbl)
    _fill_kv_cell(bank_tbl.cell(0, 0), "Bank A/c. No.", bank.get("ac_no") or "")
    _fill_kv_cell(bank_tbl.cell(0, 1), "IFSC Code", bank.get("ifsc") or "")
    bn_cell = bank_tbl.cell(1, 0).merge(bank_tbl.cell(1, 1))
    _fill_kv_cell(bn_cell, "Bank Name", bank.get("bank_name") or "")

    # Spacer
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)

    # PAN & Academic Details Table (4 columns)
    info_tbl = doc.add_table(rows=3, cols=4)
    info_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(info_tbl)
    info_rows = [
        ("PAN", bank.get("pan") or "", "Month & Year", f"{bill.get('month') or ''} {bill.get('year') or ''}".strip()),
        ("PROGRAMME", bill.get("programme") or "", "BRANCH", bill.get("branch") or ""),
        ("SEMESTER", bill.get("sem") or "", "SUBJECT", bill.get("subject") or ""),
    ]
    col_widths_info = [Mm(28), Mm(64), Mm(28), Mm(64)]
    for r_idx, (k1, v1, k2, v2) in enumerate(info_rows):
        vals = (k1, v1, k2, v2)
        for c_idx, val in enumerate(vals):
            cell = info_tbl.cell(r_idx, c_idx)
            cell.width = col_widths_info[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _set_cell_margins(cell, top=55, bottom=55, left=80, right=80)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            _set_run(p, val, size=9.5, bold=(c_idx in (0, 2)))

    # Exam Title
    p_exam = doc.add_paragraph()
    p_exam.paragraph_format.space_before = Pt(8)
    p_exam.paragraph_format.space_after = Pt(4)
    _set_run(p_exam, "Name of the examination and Subject: ", size=10, bold=False)
    _set_run(p_exam, bill.get("exam_name") or "", size=10)

    # Grouped REMUNERATION Table (7 columns)
    rem_tbl = doc.add_table(rows=2, cols=7)
    rem_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(rem_tbl)
    rem_widths = [Mm(21), Mm(18), Mm(18), Mm(22), Mm(40), Mm(40), Mm(25)]

    # Merge header cells
    rem_tbl.cell(0, 0).merge(rem_tbl.cell(1, 0))
    rem_tbl.cell(0, 1).merge(rem_tbl.cell(1, 1))
    rem_tbl.cell(0, 2).merge(rem_tbl.cell(1, 2))
    rem_tbl.cell(0, 3).merge(rem_tbl.cell(1, 3))
    rem_tbl.cell(0, 4).merge(rem_tbl.cell(0, 5))
    rem_tbl.cell(0, 6).merge(rem_tbl.cell(1, 6))

    header_specs = [
        (0, 0, "Paper\nCode", WD_ALIGN_PARAGRAPH.CENTER, 9),
        (0, 1, "No. of\nCandidates", WD_ALIGN_PARAGRAPH.CENTER, 9),
        (0, 2, "No. of\nAbsentees", WD_ALIGN_PARAGRAPH.CENTER, 9),
        (0, 3, "No. of\nanswer books\nactually\nexamined", WD_ALIGN_PARAGRAPH.CENTER, 9),
        (0, 4, "REMUNERATION", WD_ALIGN_PARAGRAPH.CENTER, 9.5),
        (0, 6, "Total\nAmount\n(Rs.)", WD_ALIGN_PARAGRAPH.CENTER, 9),
        (1, 4, "Setting the Question Paper\n• @ Rs.1200/- for PG\n• @ Rs.1000/- for UG", WD_ALIGN_PARAGRAPH.LEFT, 8.2),
        (1, 5, "Examining of Answer Books\n• @ Rs.20/- PG\n• @ Rs.15/- UG each sheet", WD_ALIGN_PARAGRAPH.LEFT, 8.2),
    ]
    for r_i, c_i, text, align, sz in header_specs:
        cell = rem_tbl.cell(r_i, c_i)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _set_cell_margins(cell, top=50, bottom=50, left=60, right=60)
        p = cell.paragraphs[0]
        p.alignment = align
        p.paragraph_format.space_after = Pt(0)
        _set_run(p, text, size=sz, bold=(r_i == 0 and c_i == 4))

    # Populate dynamic bill_details rows
    for item in bill_items:
        row_cells = rem_tbl.add_row().cells
        qp_rate = float(item.get("qp_rate") or 0)
        qp_amt = float(item.get("qp_amount") or 0)
        ev_rate = float(item.get("eval_rate") or 0)
        ev_amt = float(item.get("eval_amount") or 0)
        r_tot = float(item.get("row_total") or 0)
        values = [
            (str(item.get("paper_code") or ""), WD_ALIGN_PARAGRAPH.CENTER, False),
            (str(item.get("no_of_candidates") or 0), WD_ALIGN_PARAGRAPH.CENTER, False),
            (str(item.get("no_of_absentees") or 0), WD_ALIGN_PARAGRAPH.CENTER, False),
            (str(item.get("books_examined") or 0), WD_ALIGN_PARAGRAPH.CENTER, True),
            (f"{item.get('qp_sets') or 0} × ₹{qp_rate:.0f}\n= ₹{qp_amt:.2f}", WD_ALIGN_PARAGRAPH.CENTER, False),
            (f"{item.get('books_examined') or 0} × ₹{ev_rate:.0f}\n= ₹{ev_amt:.2f}", WD_ALIGN_PARAGRAPH.CENTER, False),
            (f"₹{r_tot:.2f}", WD_ALIGN_PARAGRAPH.RIGHT, True),
        ]
        for c_i, (txt, align, is_bold) in enumerate(values):
            cell = row_cells[c_i]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _set_cell_margins(cell, top=65, bottom=65, left=55, right=55)
            p = cell.paragraphs[0]
            p.alignment = align
            p.paragraph_format.space_after = Pt(0)
            _set_run(p, txt, size=9, bold=is_bold)

    # Grand Total Row
    gt_cells = rem_tbl.add_row().cells
    label_cell = gt_cells[0].merge(gt_cells[5])
    _set_cell_margins(label_cell, top=55, bottom=55, left=80, right=80)
    p_gt_lbl = label_cell.paragraphs[0]
    p_gt_lbl.paragraph_format.space_after = Pt(0)
    _set_run(p_gt_lbl, "Grand Total (Rs.)", size=9.5, bold=True)

    val_cell = gt_cells[6]
    _set_cell_margins(val_cell, top=55, bottom=55, left=55, right=55)
    p_gt_val = val_cell.paragraphs[0]
    p_gt_val.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_gt_val.paragraph_format.space_after = Pt(0)
    _set_run(p_gt_val, f"₹{float(bill.get('grand_total') or 0):.2f}", size=9.5, bold=True)

    # Explicitly set w:tblGrid column widths so Word honors merged header widths
    tbl_grid = rem_tbl._tbl.find(qn("w:tblGrid"))
    if tbl_grid is not None:
        rem_tbl._tbl.remove(tbl_grid)
    new_grid = OxmlElement("w:tblGrid")
    for w in rem_widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(int(w.twips)))
        new_grid.append(col)
    rem_tbl._tbl.insert(1, new_grid)
    tbl_pr = rem_tbl._tbl.tblPr
    tbl_layout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    tbl_pr.append(tbl_layout)

    # Amount in words
    p_words = doc.add_paragraph()
    p_words.paragraph_format.space_before = Pt(8)
    p_words.paragraph_format.space_after = Pt(28)
    _set_run(p_words, "Amount in words: ", size=10, bold=False)
    _set_run(p_words, bill.get("amount_in_words") or "", size=10)

    # Signatures
    p_sig1 = doc.add_paragraph()
    p_sig1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sig1.paragraph_format.space_after = Pt(30)
    _set_run(p_sig1, "Signature of the Examiner", size=10)

    p_sig2 = doc.add_paragraph()
    p_sig2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_sig2.paragraph_format.space_after = Pt(0)
    _set_run(p_sig2, "Signature of the Head (with seal)", size=10)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf

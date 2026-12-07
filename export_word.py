"""Xuất báo cáo đồ án Markdown sang tệp Word (.docx) chuẩn định dạng Trường Đại học Vinh."""

from __future__ import annotations

from pathlib import Path
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent
MD_PATH = BASE_DIR / "Bao_Cao_Do_An_Thi_Giac_May_Tinh.md"
DOCX_PATH = BASE_DIR / "Bao_Cao_Do_An_Thi_Giac_May_Tinh.docx"

PAGE_BREAK_HEADINGS = {
    "MỞ ĐẦU",
    "LỜI CẢM ƠN",
    "DANH MỤC CÁC HÌNH",
    "DANH MỤC CÁC BẢNG",
    "MỤC LỤC",
    "TÀI LIỆU THAM KHẢO",
}


def set_cell_shading(cell, hex_color: str) -> None:
    """Tô màu nền cho ô bảng Word."""
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top: int = 80, bottom: int = 80, left: int = 120, right: int = 120) -> None:
    """Thiết lập khoảng đệm trong ô bảng (đơn vị dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def remove_table_borders(table) -> None:
    """Ẩn toàn bộ viền bảng (dùng cho bảng thông tin trang bìa)."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def add_cover_page_border(section) -> None:
    """Thêm khung viền đôi chuẩn đồ án quanh trang bìa."""
    sectPr = section._sectPr
    pgBorders = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
        '<w:top w:val="double" w:sz="12" w:space="24" w:color="1F3864"/>'
        '<w:left w:val="double" w:sz="12" w:space="24" w:color="1F3864"/>'
        '<w:bottom w:val="double" w:sz="12" w:space="24" w:color="1F3864"/>'
        '<w:right w:val="double" w:sz="12" w:space="24" w:color="1F3864"/>'
        "</w:pgBorders>"
    )
    sectPr.append(pgBorders)


def remove_page_borders(section) -> None:
    """Xóa khung viền trang cho các section nội dung sau trang bìa."""
    sectPr = section._sectPr
    for existing in sectPr.findall(qn("w:pgBorders")):
        sectPr.remove(existing)
    no_borders = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
        '<w:top w:val="none"/>'
        '<w:left w:val="none"/>'
        '<w:bottom w:val="none"/>'
        '<w:right w:val="none"/>'
        "</w:pgBorders>"
    )
    sectPr.append(no_borders)


def add_page_number_footer(section) -> None:
    """Thêm số trang căn giữa ở Footer (bắt đầu từ trang 1 của phần nội dung)."""
    section.different_first_page_header_footer = False
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run_fld_begin = p.add_run()
    run_fld_begin.font.name = "Times New Roman"
    run_fld_begin.font.size = Pt(11)
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    run_fld_begin._r.append(fldChar1)

    run_instr = p.add_run()
    run_instr.font.name = "Times New Roman"
    run_instr.font.size = Pt(11)
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = " PAGE "
    run_instr._r.append(instrText)

    run_fld_sep = p.add_run()
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    run_fld_sep._r.append(fldChar2)

    run_num = p.add_run("1")
    run_num.font.name = "Times New Roman"
    run_num.font.size = Pt(11)

    run_fld_end = p.add_run()
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    run_fld_end._r.append(fldChar3)

    # Đặt lại số trang bắt đầu từ 1 cho section nội dung
    sectPr = section._sectPr
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:start"), "1")
    sectPr.append(pgNumType)


def configure_section_a4(section, left_cm: float = 3.0, right_cm: float = 2.0,
                         top_cm: float = 2.5, bottom_cm: float = 2.5) -> None:
    """Thiết lập khổ giấy A4 và lề chuẩn đồ án (trên 2,5 – dưới 2,5 – trái 3,0 – phải 2,0 cm)."""
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(left_cm)
    section.right_margin = Cm(right_cm)
    section.top_margin = Cm(top_cm)
    section.bottom_margin = Cm(bottom_cm)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)


def add_short_rule(doc: Document, width_cm: float, text_width_cm: float, space_after: int = 0) -> None:
    """Đường gạch ngang ngắn căn giữa (viền dưới của đoạn rỗng thu hẹp bằng thụt lề hai bên)."""
    p = doc.add_paragraph()
    side = max(0.0, (text_width_cm - width_cm) / 2)
    p.paragraph_format.left_indent = Cm(side)
    p.paragraph_format.right_indent = Cm(side)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = Pt(2)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="1" w:color="000000"/></w:pBdr>'
    ))


def latex_to_unicode(expr: str) -> str:
    """Chuyển biểu thức LaTeX sang ký tự Unicode học thuật sạch sẽ."""
    s = expr.strip()
    replacements = [
        (r"\text{IoU}", "IoU"),
        (r"\text{Dice}", "Dice"),
        (r"\text{out}", "out"),
        (r"\text{gốc}", "gốc"),
        (r"\text{alpha\_u8}", "alpha_u8"),
        (r"\mathbf{z}", "z"),
        (r"\mathbf{k}", "k"),
        (r"\mathbf{B}", "B"),
        (r"\boldsymbol{\alpha}", "α"),
        (r"\boldsymbol{\theta}", "θ"),
        (r"\mathbb{R}^3", "ℝ³"),
        (r"\alpha", "α"),
        (r"\theta", "θ"),
        (r"\gamma", "γ"),
        (r"\beta", "β"),
        (r"\sigma", "σ"),
        (r"\times", "×"),
        (r"\cdot", "·"),
        (r"\in", "∈"),
        (r"\notin", "∉"),
        (r"\neq", "≠"),
        (r"\ge", "≥"),
        (r"\le", "≤"),
        (r"\dots", "…"),
        (r"\sum", "∑"),
        (r"\cap", "∩"),
        (r"\cup", "∪"),
        (r"\exp", "exp"),
        (r"\|", "‖"),
        (r"\{", "{"),
        (r"\}", "}"),
        (r"\_", "_"),
    ]
    for old, new in replacements:
        s = s.replace(old, new)

    # Chuyển \frac{a}{b} -> (a) / (b) hoặc a / b gọn gàng
    s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"\1 / \2", s)

    # Chuyển chỉ số trên/dưới đơn giản sang Unicode
    s = s.replace("^2", "²").replace("^3", "³")
    s = s.replace("_n", "ₙ").replace("_p", "ₚ").replace("_m", "ₘ")
    s = s.replace("_1", "₁").replace("_N", "ₙ").replace("_U", "_U")
    s = re.sub(r"_\{([^{}]+)\}", r"_\1", s)
    return s


def add_formatted_runs(p, text: str, font_size: int = 13, base_italic: bool = False, base_bold: bool = False) -> None:
    """Phân tích định dạng inline (**đậm**, *nghiêng*, `code`, $toán$) và thêm vào đoạn."""
    # Chuẩn hóa biểu thức toán $...$ trước khi tách định dạng markdown
    def _replace_math(match: re.Match[str]) -> str:
        return latex_to_unicode(match.group(1))

    clean_text = re.sub(r"\$([^$]+)\$", _replace_math, text)
    pattern = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")
    pos = 0
    for m in pattern.finditer(clean_text):
        if m.start() > pos:
            r = p.add_run(clean_text[pos : m.start()])
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.italic = base_italic
            r.bold = base_bold
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.bold = True
            r.italic = base_italic
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.italic = True
            r.bold = base_bold
        else:  # `code`
            r = p.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(max(10, font_size - 2))
            r.bold = base_bold
            r.italic = base_italic
        pos = m.end()

    if pos < len(clean_text):
        r = p.add_run(clean_text[pos:])
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.italic = base_italic
        r.bold = base_bold


def build_cover_page(doc: Document) -> None:
    """Tạo trang bìa theo đúng mẫu Trường Đại học Vinh – Khoa CNTT."""
    sec0 = doc.sections[0]
    # Trang bìa dùng lề đối xứng để khối chữ nằm chính giữa khung viền
    configure_section_a4(sec0, left_cm=2.5, right_cm=2.5, top_cm=2.5, bottom_cm=2.0)
    add_cover_page_border(sec0)
    cover_text_width = 21.0 - 2.5 - 2.5

    def center_line(text: str, size: int, bold: bool = True, italic: bool = False,
                    space_before: int = 0, space_after: int = 4, color: RGBColor | None = None) -> None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.2
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        if color is not None:
            r.font.color.rgb = color

    center_line("TRƯỜNG ĐẠI HỌC VINH", 14, bold=True, space_before=6, space_after=2)
    center_line("TRƯỜNG KỸ THUẬT VÀ CÔNG NGHỆ", 14, bold=True, space_after=2)
    center_line("KHOA CÔNG NGHỆ THÔNG TIN", 14, bold=True, space_after=2, color=RGBColor(0x1F, 0x38, 0x64))
    add_short_rule(doc, width_cm=4.2, text_width_cm=cover_text_width, space_after=18)

    # Logo Khoa CNTT (FIT)
    logo_path = BASE_DIR / "report_images" / "logo_fit.png"
    if logo_path.is_file():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(0)
        p_logo.paragraph_format.space_after = Pt(12)
        p_logo.add_run().add_picture(str(logo_path), width=Cm(6.5))

    center_line("ĐỒ ÁN HỌC PHẦN", 20, bold=True, space_before=6, space_after=4, color=RGBColor(0x1F, 0x38, 0x64))
    center_line("THỊ GIÁC MÁY TÍNH", 18, bold=True, space_after=24, color=RGBColor(0x1F, 0x38, 0x64))

    center_line("ĐỀ TÀI:", 14, bold=True, space_before=6, space_after=6)
    center_line(
        "TÁCH VẬT THỂ KHỎI NỀN\nBẰNG THUẬT TOÁN GRABCUT\nSỬ DỤNG THƯ VIỆN OPENCV",
        18,
        bold=True,
        space_after=22,
        color=RGBColor(0x8B, 0x1E, 0x1E),
    )

    center_line("LỚP: LT_03  -  NHÓM: 21", 14, bold=True, space_before=6, space_after=18)

    tbl = doc.add_table(rows=3, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(tbl)
    rows_data = [
        ("GVHD:", "TS. Nguyễn Thị Minh Tâm"),
        ("SVTH:", "Lê Xuân Anh, 235746020110233 (NT)"),
        ("", "Nguyễn Quý Hùng, 235748020110305"),
    ]
    widths = [Cm(2.2), Cm(9.3)]
    for row_idx, (left_txt, right_txt) in enumerate(rows_data):
        row = tbl.rows[row_idx]
        for col_idx, txt in enumerate((left_txt, right_txt)):
            cell = row.cells[col_idx]
            cell.width = widths[col_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.25
            r = p.add_run(txt)
            r.font.name = "Times New Roman"
            r.font.size = Pt(13)
            r.bold = col_idx == 0

    center_line("Nghệ An, 12/2026", 13, bold=True, italic=False, space_before=130, space_after=0)


def add_styled_paragraph(doc: Document, text: str, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                         space_before: int = 0, space_after: int = 6,
                         line_spacing: float = 1.3, italic: bool = False,
                         bold: bool = False, font_size: int = 13,
                         left_indent_cm: float = 0.0) -> None:
    """Thêm đoạn văn bản thường với định dạng học thuật."""
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if left_indent_cm > 0:
        p.paragraph_format.left_indent = Cm(left_indent_cm)
    add_formatted_runs(p, text, font_size=font_size, base_italic=italic, base_bold=bold)


def add_heading(doc: Document, level: int, text: str, page_break: bool = False) -> None:
    """Thêm tiêu đề chương/mục theo chuẩn đồ án."""
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.line_spacing = 1.25

    if level == 2:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if text in PAGE_BREAK_HEADINGS or text.startswith("CHƯƠNG ") else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(10)
        size = 15 if text.startswith("CHƯƠNG ") or text in PAGE_BREAK_HEADINGS else 14
        color = RGBColor(0x1F, 0x38, 0x64)
    elif level == 3:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        size = 13.5
        color = RGBColor(0x1F, 0x38, 0x64)
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        size = 13
        color = RGBColor(0x2B, 0x4C, 0x7E)

    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.bold = True
    r.font.color.rgb = color


def add_markdown_table(doc: Document, table_lines: list[str]) -> None:
    """Chuyển bảng Markdown thành bảng Word có viền và hàng tiêu đề tô nền."""
    parsed_rows: list[list[str]] = []
    for idx, raw in enumerate(table_lines):
        cells = [c.strip() for c in raw.strip().strip("|").split("|")]
        if idx == 1 and all(set(c.replace(":", "").replace("-", "")) == set() for c in cells):
            continue
        parsed_rows.append(cells)

    if not parsed_rows:
        return

    num_cols = max(len(r) for r in parsed_rows)
    tbl = doc.add_table(rows=len(parsed_rows), cols=num_cols)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    for r_idx, row_vals in enumerate(parsed_rows):
        row = tbl.rows[r_idx]
        for c_idx in range(num_cols):
            val = row_vals[c_idx] if c_idx < len(row_vals) else ""
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
            if r_idx == 0:
                set_cell_shading(cell, "D9E2F3")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if r_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.15
            add_formatted_runs(p, val, font_size=11.5, base_bold=(r_idx == 0))


def add_code_block(doc: Document, code_lines: list[str]) -> None:
    """Đặt đoạn mã nguồn vào bảng 1 ô có nền xám nhạt và font Consolas."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(15.5)
    set_cell_shading(cell, "F5F7FA")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run("\n".join(code_lines))
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def add_image_block(doc: Document, rel_path: str) -> None:
    """Chèn hình minh họa căn giữa theo kích thước vừa khổ trang."""
    img_path = BASE_DIR / rel_path
    if not img_path.is_file():
        add_styled_paragraph(doc, f"[Thiếu hình ảnh: {rel_path}]", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(img_path), width=Cm(15.2))


def export_markdown_to_docx() -> None:
    """Đọc tệp Markdown báo cáo và sinh tệp Word hoàn chỉnh."""
    md_text = MD_PATH.read_text(encoding="utf-8")
    lines = md_text.splitlines()

    doc = Document()
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(13)

    # 1. Trang bìa (Section 0)
    build_cover_page(doc)

    # 2. Phần nội dung chính (Section 1 - không viền trang, có đánh số trang)
    sec1 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section_a4(sec1, left_cm=3.0, right_cm=2.0)
    remove_page_borders(sec1)
    add_page_number_footer(sec1)

    # Bỏ qua phần trang bìa trong Markdown (từ đầu đến sau dòng '---' thứ 2)
    start_idx = 0
    hr_count = 0
    for idx, line in enumerate(lines):
        if line.strip() == "---":
            hr_count += 1
            if hr_count == 2:
                start_idx = idx + 1
                break

    first_heading_rendered = False
    i = start_idx
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Khối mã nguồn ```...```
        if stripped.startswith("```"):
            code_buf: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_buf.append(lines[i])
                i += 1
            add_code_block(doc, code_buf)
            i += 1
            continue

        # Khối công thức toán $$...$$
        if stripped.startswith("$$") and stripped.endswith("$$"):
            expr = stripped[2:-2].strip()
            add_styled_paragraph(
                doc,
                latex_to_unicode(expr),
                align=WD_ALIGN_PARAGRAPH.CENTER,
                space_before=4,
                space_after=6,
                italic=True,
            )
            i += 1
            continue

        # Hình ảnh ![alt](path)
        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_match:
            add_image_block(doc, img_match.group(2))
            i += 1
            continue

        # Bảng Markdown | ... |
        if stripped.startswith("|") and stripped.endswith("|"):
            tbl_buf: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                tbl_buf.append(lines[i])
                i += 1
            add_markdown_table(doc, tbl_buf)
            continue

        # Tiêu đề ##, ###, ####
        if stripped.startswith("## "):
            heading_txt = stripped[3:].strip()
            need_break = first_heading_rendered and (
                heading_txt in PAGE_BREAK_HEADINGS or heading_txt.startswith("CHƯƠNG ")
            )
            add_heading(doc, 2, heading_txt, page_break=need_break)
            first_heading_rendered = True
            i += 1
            continue
        if stripped.startswith("### "):
            add_heading(doc, 3, stripped[4:].strip())
            i += 1
            continue
        if stripped.startswith("#### "):
            add_heading(doc, 4, stripped[5:].strip())
            i += 1
            continue

        # Chú thích bảng/hình in nghiêng căn giữa (*Bảng ...* hoặc *Hình ...*)
        if re.match(r"^\*(Bảng|Hình)\s+\d+\.\d+\..*\*$", stripped):
            add_styled_paragraph(
                doc,
                stripped[1:-1],
                align=WD_ALIGN_PARAGRAPH.CENTER,
                space_before=3,
                space_after=8,
                italic=True,
                font_size=12,
            )
            i += 1
            continue

        # Danh sách gạch đầu dòng - ...
        if line.startswith("- ") or line.startswith("  - "):
            indent = 1.0 if line.startswith("  - ") else 0.5
            bullet_txt = "•  " + stripped[2:].strip()
            add_styled_paragraph(
                doc,
                bullet_txt,
                align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                space_before=1,
                space_after=3,
                left_indent_cm=indent,
            )
            i += 1
            continue

        # Danh sách đánh số 1. ...
        if re.match(r"^\d+\.\s+", stripped):
            add_styled_paragraph(
                doc,
                stripped,
                align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                space_before=1,
                space_after=4,
                left_indent_cm=0.5,
            )
            i += 1
            continue

        # Đoạn văn bản thường
        add_styled_paragraph(doc, stripped, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        i += 1

    doc.save(str(DOCX_PATH))
    print(f"Đã xuất thành công tệp Word: {DOCX_PATH}")
    verify_docx(DOCX_PATH)


def verify_docx(path: Path) -> None:
    """Kiểm chứng cấu trúc và nội dung tệp Word sau khi xuất."""
    doc = Document(str(path))
    all_text = "\n".join(p.text for p in doc.paragraphs)
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                all_text += "\n" + cell.text

    print(
        f"Kiểm chứng DOCX -> Đoạn văn: {len(doc.paragraphs)} | "
        f"Bảng: {len(doc.tables)} | Hình ảnh: {len(doc.inline_shapes)} | "
        f"Sections: {len(doc.sections)}"
    )
    assert len(doc.paragraphs) > 80, "Số đoạn văn quá ít"
    assert len(doc.tables) >= 11, "Thiếu bảng biểu"
    assert len(doc.inline_shapes) == 4, "Số hình ảnh nhúng không đủ 4 (logo + 3 hình)"

    required = [
        "LT_03",
        "21",
        "Nguyễn Thị Minh Tâm",
        "Lê Xuân Anh",
        "235746020110233",
        "Nguyễn Quý Hùng",
        "235748020110305",
        "CHƯƠNG 1",
        "CHƯƠNG 2",
        "CHƯƠNG 3",
        "TÀI LIỆU THAM KHẢO",
    ]
    for req in required:
        assert req in all_text, f"Thiếu nội dung bắt buộc: {req}"

    for forbidden in ["[Điền", "$$", r"\boldsymbol", r"\frac", r"\alpha", "$"]:
        assert forbidden not in all_text, f"Còn ký hiệu thô chưa chuyển đổi: {forbidden}"

    print("[PASS] Kiểm chứng tệp Word hoàn tất!")


if __name__ == "__main__":
    export_markdown_to_docx()

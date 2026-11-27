import sys
import docx
from docx.shared import Pt, Inches, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
import re
from copy import deepcopy

# =====================================================================
# RTL PROTOCOL CORE FUNCTIONS
# =====================================================================
def set_rtl_paragraph(paragraph):
    pPr = paragraph._element.get_or_add_pPr()
    bidi = parse_xml(r'<w:bidi w:val="1" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    pPr.insert(0, bidi)

def set_rtl_run(run, font_size=14, font_name='Simplified Arabic'):
    rPr = run._element.get_or_add_rPr()
    rtl = parse_xml(r'<w:rtl w:val="1" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    lang = parse_xml(r'<w:lang w:val="ar-SA" w:bidi="ar-SA" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    cs_font = parse_xml(f'<w:rFonts w:cs="{font_name}" w:ascii="{font_name}" w:hAnsi="{font_name}" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    cs_sz = parse_xml(f'<w:szCs w:val="{int(font_size * 2)}" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    rPr.insert(0, rtl)
    rPr.append(lang)
    rPr.append(cs_font)
    rPr.append(cs_sz)
    
    if run.bold:
        b = parse_xml(r'<w:b w:val="1" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
        bcs = parse_xml(r'<w:bCs w:val="1" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
        rPr.append(b)
        rPr.append(bcs)

    run.font.name = font_name
    run.font.size = Pt(font_size)

def add_arabic_paragraph(doc, text, bold=False, font_size=14, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6):
    p = doc.add_paragraph()
    if alignment is not None:
        p.alignment = alignment
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.left_indent = Pt(0)
    p.paragraph_format.right_indent = Pt(0)
    set_rtl_paragraph(p)
    run = p.add_run(text)
    run.bold = bold
    set_rtl_run(run, font_size)
    return p

def add_heading_arabic(doc, text, level=1):
    size = {1: 18, 2: 16, 3: 14}.get(level, 16)
    align = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.JUSTIFY
    p = add_arabic_paragraph(doc, text, bold=True, font_size=size, alignment=align, space_after=12)
    return p

# =====================================================================
# COVER PAGE
# =====================================================================
def add_thesis_cover(doc):
    for _ in range(2): doc.add_paragraph()
    add_arabic_paragraph(doc, 'الجامعة الإسلامية – غزة', bold=True, font_size=20, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'عمادة البحث العلمي والدراسات العليا', font_size=16, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'كلية الاقتصاد والعلوم الإدارية', font_size=16, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'ماجستير إدارة الأعمال', font_size=16, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    
    for _ in range(3): doc.add_paragraph()
    add_arabic_paragraph(doc, 'أثر استخدام خدمات تطبيق الموبايل البنكي في تعزيز رضا عملاء بنك فلسطين في ظل الحرب على قطاع غزة (2023-2025)', bold=True, font_size=22, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, '(دراسة ميدانية)', font_size=16, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    
    for _ in range(1): doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('"The Effect of Use of the Banking Mobile Application Services in Strengthening the Satisfaction of Bank of Palestine During the War on the Gaza Strip (2023-2025)"')
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    p.add_run('\n')
    run = p.add_run('(A Field Study)')
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    
    for _ in range(3): doc.add_paragraph()
    add_arabic_paragraph(doc, 'إعداد الباحثة:', bold=True, font_size=16, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'مي إياد غزة', bold=True, font_size=18, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    
    for _ in range(2): doc.add_paragraph()
    add_arabic_paragraph(doc, 'إشراف الدكتور:', bold=True, font_size=16, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'ميسرة نايف الأسطل', bold=True, font_size=18, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    
    for _ in range(3): doc.add_paragraph()
    add_arabic_paragraph(doc, 'قدمت هذه الرسالة استكمالاً لمتطلبات الحصول على درجة الماجستير في إدارة الأعمال', font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

# =====================================================================
# XML ELEMENT ITERATION LOGIC MAPPED FROM TEX BUILDER
# =====================================================================
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P

def docx_iter(element):
    for child in element.iterchildren():
        if isinstance(child, (CT_P, CT_Tbl)):
            yield child

def classify_heading(text):
    t = text.strip()
    if t.startswith("الفصل") and len(t) < 80: return 'chapter'
    if t.startswith("المبحث") and len(t) < 80: return 'section'
    if t.startswith("المطلب") and len(t) < 80: return 'subsection'
    if t.startswith("الفرع") and len(t) < 80: return 'subsubsection'
    if any(t.startswith(prefix) for prefix in ["أولاً", "ثانياً", "ثالثاً", "رابعاً", "خامساً", "سادساً", "سابعاً", "ثامناً", "تاسعاً", "عاشراً"]) and len(t) < 80:
        return 'section'
    # Match numeric subheadings like 2.3.5.5 or 1.
    if re.match(r'^([\d\.]+)\s+.*', t) and len(t) < 150:
        return 'subsubsection'
    return 'body'

def extract_text_and_cleanup(p):
    text = p.text.strip()
    # Basic text cleanup
    text = re.sub(r'\s+', ' ', text)
    # Remove junk bullet symbols
    text = re.sub(r'^[\-\*•·]\s+', '', text)
    # Convert manually typed bracket lists inside arabic
    text = re.sub(r'^\)\s*([a-zA-Z\d]+)\s*\(', r'(\1) ', text)
    # Fix arabic paren typos
    text = re.sub(r'[()]\s*(?=[أ-ي])([^()]+?،\s*\d{4}[a-zA-Zأ-ي\s]*?)\s*[()]', lambda m: f"({m.group(1).strip()})", text)
    return text

def is_references(text):
    t = text.strip()
    return any(w in t for w in ["المراجع", "قائمة المراجع", "المراجع العربية", "ثانيا: المراجع"]) and len(t) < 50

def split_bold_heading(p):
    heading_text = ""
    body_text = ""
    for run in p.runs:
        if run.bold: heading_text += run.text
        else: body_text += run.text
    if len(heading_text) > 0 and len(body_text) > 5 and len(heading_text) < 100:
        heading_text = heading_text.strip()
        body_text = body_text.strip()
        if heading_text.endswith(':'): heading_text = heading_text[:-1]
        if body_text.startswith(':'): body_text = body_text[1:].strip()
        return heading_text, body_text
    return None, p.text.strip()


def insert_before_sectpr(clean_doc, xml_element):
    """Insert an XML element before the sectPr (section properties) tag.
    This ensures tables and paragraphs are added in the correct document order
    instead of being thrown to the very end."""
    sect = clean_doc.element.body.sectPr
    if sect is not None:
        sect.addprevious(xml_element)
    else:
        clean_doc.element.body.append(xml_element)


def force_table_width(tbl_xml, page_width_emu):
    """Force the table width to fit within the page margins by setting
    tblW to 100% (pct type = 5000 fifths-of-a-percent)."""
    nsmap = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    # Find or create tblPr
    tblPr = tbl_xml.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = parse_xml('<w:tblPr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
        tbl_xml.insert(0, tblPr)
    
    # Remove existing tblW if any
    for old_w in tblPr.findall(qn('w:tblW')):
        tblPr.remove(old_w)
    
    # Set width to 100% of page (5000 = 100% in fifths-of-a-percent)
    tblW = parse_xml('<w:tblW w:w="5000" w:type="pct" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    tblPr.insert(0, tblW)
    
    # Also set layout to autofit
    for old_layout in tblPr.findall(qn('w:tblLayout')):
        tblPr.remove(old_layout)
    layout = parse_xml('<w:tblLayout w:type="autofit" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    tblPr.append(layout)


def process_table(clean_doc, el):
    """Deep-copy a table, insert it in the correct position, force its width,
    and format all cells with RTL and proper fonts."""
    new_tbl_xml = deepcopy(el)
    
    # Force table to fit page width
    force_table_width(new_tbl_xml, None)
    
    # Insert BEFORE sectPr so tables appear in correct document order
    insert_before_sectpr(clean_doc, new_tbl_xml)
    
    new_tbl = docx.table.Table(new_tbl_xml, clean_doc)
    new_tbl.autofit = True
    
    for row_idx, row in enumerate(new_tbl.rows):
        for cell in row.cells:
            cell.vertical_alignment = docx.enum.table.WD_ALIGN_VERTICAL.CENTER
            for cp in cell.paragraphs:
                cell_txt = cp.text.strip()
                cp.clear()
                set_rtl_paragraph(cp)
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                
                run = cp.add_run(cell_txt)
                font_size = 12 if row_idx == 0 else 11
                run.bold = (row_idx == 0)
                set_rtl_run(run, font_size=font_size)


def main():
    word_file_1 = "الرسالة شبه مغدل.docx"
    word_file_2 = "معدل الفصل الثالث_v6_نهائي.docx"
    
    print(f"Reading sources...")
    source_doc_1 = docx.Document(word_file_1)
    source_doc_2 = docx.Document(word_file_2)
    clean_doc = docx.Document()
    
    # Setup Margins
    for section in clean_doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    add_thesis_cover(clean_doc)
    
    title_page_markers = ["الإهداء", "شكر وتقدير", "إلى روح", "بدايةَ", "Abstract", "مستخلص"]
    past_title_page = False
    past_toc = False
    
    collected_references = []
    
    # =================================================================
    # PHASE 1: PROCESS DOCUMENT 1 (Chapters 1 & 2 only)
    # =================================================================
    for el in docx_iter(source_doc_1.element.body):
        
        if isinstance(el, CT_P):
            p = Paragraph(el, source_doc_1)
            p_text = extract_text_and_cleanup(p)
            
            # STOP when we reach Chapter 3 - we'll get it from Document 2
            if "الفصل الثالث" in p_text and len(p_text) < 50:
                print("==> Splice point: Chapter 3 detected, switching to Document 2")
                break
            
            if not p_text.strip():
                continue
                
            # Filter out introductory pages cleanly
            if any(m in p_text for m in title_page_markers) and len(p_text) < 50:
                past_title_page = True
                past_toc = False
                add_heading_arabic(clean_doc, p_text.strip(), level=1)
                continue
                
            if not past_title_page:
                continue

            # Inject Chapter 1 
            if "مقدمة الدراسة" in p_text and "1 .1" in p_text:
                clean_doc.add_page_break()
                add_heading_arabic(clean_doc, "الإطار العام للدراسة", level=1)
                p_text = p_text.replace("1 .1", "").strip()
                past_toc = True
            
            # Check for inline bold headings
            heading_text, body_text = split_bold_heading(p)
            
            if heading_text and past_toc:
                h_type = classify_heading(heading_text)
                if h_type != 'body':
                    lvl = {'chapter':1, 'section':2, 'subsection':3, 'subsubsection':3}.get(h_type, 2)
                    clean_h = re.sub(r'^الفصل [^:]+:\s*', '', heading_text)
                    add_heading_arabic(clean_doc, clean_h, level=lvl)
                    if body_text:
                        add_arabic_paragraph(clean_doc, body_text)
                    continue

            # Full line heading analysis
            h_type = classify_heading(p_text) if past_toc else 'body'
            
            # Check if original paragraph was heavily bolded
            b_len = sum(len(r.text) for r in p.runs if r.bold)
            is_bold_para = b_len > len(p.text.strip()) * 0.7
            
            if h_type == 'chapter' and past_toc:
                clean_doc.add_page_break()
                clean_h = re.sub(r'^الفصل [^:]+:\s*', '', p_text)
                add_heading_arabic(clean_doc, clean_h, level=1)
            elif h_type == 'section' and past_toc:
                add_heading_arabic(clean_doc, p_text, level=2)
            elif h_type in ('subsection', 'subsubsection') and past_toc:
                add_heading_arabic(clean_doc, p_text, level=3)
            else:
                add_arabic_paragraph(clean_doc, p_text, bold=is_bold_para)

        elif isinstance(el, CT_Tbl):
            if not past_title_page:
                continue
            # Tables from Document 1 (Chapters 1 & 2) - insert properly
            process_table(clean_doc, el)

    # =================================================================
    # PHASE 2: PROCESS DOCUMENT 2 (Chapter 3 with its 9 tables + refs)
    # =================================================================
    in_references = False
    
    for el in docx_iter(source_doc_2.element.body):
        if isinstance(el, CT_P):
            p = Paragraph(el, source_doc_2)
            p_text = extract_text_and_cleanup(p)
            
            if not p_text.strip(): continue
            
            # Detect references section - buffer everything after it
            if is_references(p_text):
                in_references = True
                continue
            if in_references:
                collected_references.append(p_text)
                continue
                
            h_type = classify_heading(p_text)
            
            # Check bold
            b_len = sum(len(r.text) for r in p.runs if r.bold)
            is_bold_para = b_len > len(p.text.strip()) * 0.7
            
            if h_type == 'chapter':
                clean_doc.add_page_break()
                clean_h = re.sub(r'^الفصل [^:]+:\s*', '', p_text)
                add_heading_arabic(clean_doc, clean_h, level=1)
            elif h_type == 'section':
                add_heading_arabic(clean_doc, p_text, level=2)
            elif h_type in ('subsection', 'subsubsection'):
                add_heading_arabic(clean_doc, p_text, level=3)
            else:
                add_arabic_paragraph(clean_doc, p_text, bold=is_bold_para)

        elif isinstance(el, CT_Tbl):
            if in_references:
                # Table found AFTER references - DON'T add it after refs!
                # Instead, stop collecting references and add the table
                # back into the body (before references in final output)
                in_references = False
            process_table(clean_doc, el)

    # =================================================================
    # PHASE 3: Append references as the ABSOLUTE LAST section
    # =================================================================
    if collected_references:
        clean_doc.add_page_break()
        add_heading_arabic(clean_doc, "قائمة المراجع", level=1)
        for ref_text in collected_references:
            if is_references(ref_text) and len(ref_text) < 50:
                continue  # Skip duplicate header lines
            p = add_arabic_paragraph(clean_doc, ref_text, font_size=14, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)
            p.paragraph_format.first_line_indent = Inches(-0.5)
            p.paragraph_format.left_indent = Inches(0.5)

    save_path = "thesis_model_final_v8.docx"
    clean_doc.save(save_path)
    print(f"Done! -> {save_path}")

if __name__ == "__main__":
    main()

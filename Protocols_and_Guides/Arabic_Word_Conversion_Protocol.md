# بروتوكول تحويل الأبحاث والخطط العربية إلى Word
**الإصدار:** 2.0 (مُحدث بالحل الجذري لمشاكل علامات الترقيم والمحاذاة RTL)

## ❌ المشكلة في الطرق التقليدية
عند استخدام أدوات مثل `pdf2docx` أو حتى مكتبة `python-docx` بخصائصها الافتراضية لتحويل النصوص العربية اللاتكس إلى وورد، تظهر ثلاث مشاكل قتلة:
1. **انعكاس علامات الترقيم:** تظهر النقطة في الطرف الخاطئ أو تنعكس الأقواس في حال وجود مرجع إنجليزي وسط الجملة العربية (مثل: `(Digital Leadership) (Elkirmis, 2025).`).
2. **عكس المحاذاة (Alignment Bug):** فرض المحاذاة اليمنى (`RIGHT`) قد يتسبب في ظهور النص لليسار بسبب تضارب الـ XML.
3. **تدمير المراجع والهوامش:** تفشل الخوارزميات في استخراج الهوامش والحفاظ على التنسيق الرسمي.

## ✅ الحل المعتمد: القالب البرمجي (Hardcoded DOCX Generator)
يُمنع منعاً باتاً استخدام برامج التحويل العشوائية. الطريقة الوحيدة المعتمدة هي بناء **سكريبت بايثون مخصص** يكتب محتوى الخطة مباشرةً بخصائص XML التي تُحوّل الفقرة والنص إلى مستوى `ar-SA` (لغة وثنائية اتجاه وخصائص خط مضبوطة بالمليمتر). 

يجب استخدام المحاذاة المشدودة `JUSTIFY` بدلاً من `RIGHT` لجميع العناوين والفقرات والمراجع العربية لضمان محاذاة أطراف الفقرات لليمين واليسار دون عيوب العكس (Alignment Bug). محاذاة `RIGHT` في بيئة `w:bidi` تعكس النص لليسار أحياناً في بعض إصدارات الوورد.

### 📚 بناء الفهرس (Table of Contents)
يُمنع استخدام الحقول الديناميكية (Dynamic Fields مثل `TOC \o "1-3"`) في الوثائق العربية المُولدة برمجياً لأنها تتطلب تحديثاً يدوياً من المستخدم (Right Click -> Update Field) وغالباً لا تظهر. 
**الحل المعتمد:** يتم بناء الفهرس برمجياً كـ **جدول ساكن من عمودين** (Static 2-Column Table):
- تفعيل خاصية الاتجاه من اليمين لليسار للجدول باستخدام: `tblPr.append(parse_xml(r'<w:bidiVisual .../>'))`
- تمديد عرض الجدول ليملأ الصفحة: `tblPr.append(parse_xml(r'<w:tblW w:w="5000" w:type="pct" .../>'))`
- العمود الأول (لليمين) مخصص للموضوع ويكون بعرض أكبر (مثلاً 5.5 إنش).
- العمود الثاني (لليسار) مخصص لرقم الصفحة ويكون بعرض أقل (مثلاً 1 إنش).
- يتم تصفير المسافات الإضافية `space_after=0` وضبط تباعد الأسطر `line_spacing=1.0` لكي لا يصبح الجدول ضخماً بشكل مبالغ فيه.

### 📜 القالب البرمجي المرجعي (يُنسخ ويُستخدم عند أي تحويل مستقبلي):
```python
import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml

# =====================================================================
# وظائف بناء الـ RTL المعتمدة (تمنع تشوه علامات الترقيم والمحاذاة)
# =====================================================================
def set_rtl_paragraph(paragraph):
    """ربط الفقرة بالاتجاه من اليمين لليسار في بنية الـ XML"""
    pPr = paragraph._element.get_or_add_pPr()
    bidi = parse_xml(r'<w:bidi w:val="1" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    pPr.insert(0, bidi)

def set_rtl_run(run, font_size=14):
    """إجبار الوورد على قراءة الكلمات ولغتها كعربي أصلي بصيغة ar-SA لحل أزمة الأقواس والانعكاس"""
    rPr = run._element.get_or_add_rPr()
    rtl = parse_xml(r'<w:rtl w:val="1" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    lang = parse_xml(r'<w:lang w:val="ar-SA" w:bidi="ar-SA" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    cs_font = parse_xml(r'<w:rFonts w:cs="Simplified Arabic" w:ascii="Simplified Arabic" w:hAnsi="Simplified Arabic" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    cs_sz = parse_xml(f'<w:szCs w:val="{font_size * 2}" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    
    rPr.insert(0, rtl)
    rPr.append(lang)
    rPr.append(cs_font)
    rPr.append(cs_sz)

def add_arabic_paragraph(doc, text, bold=False, font_size=14, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6):
    """
    إضافة فقرة عادية.
    ملاحظة هامة: المحاذاة الافتراضية يجب أن تكون JUSTIFY لحل مشكلة المحاذاة الخاطئة في حالة اختلاف نسخ الوورد.
    """
    p = doc.add_paragraph()
    if alignment is not None:
        p.alignment = alignment
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    set_rtl_paragraph(p)
    
    run = p.add_run(text)
    run.font.name = 'Simplified Arabic'
    run.font.size = Pt(font_size)
    run.bold = bold
    set_rtl_run(run, font_size)
    return p

def add_heading_arabic(doc, text, level=1):
    """إضافة العناوين الرئيسية والفرعية (يجب أن تكون JUSTIFY أيضاً لتجنب خطأ العكس)"""
    size = {1: 18, 2: 16, 3: 14}.get(level, 16)
    align = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.JUSTIFY
    return add_arabic_paragraph(doc, text, bold=True, font_size=size, alignment=align, space_after=12)

def add_static_toc_table(doc, toc_items):
    """بناء فهرس المحتويات كجدول ثابت ثنائي الأعمدة مع تعطيل المسافات الزائدة"""
    from docx.enum.table import WD_TABLE_ALIGNMENT
    add_arabic_paragraph(doc, 'فهرس المحتويات', bold=True, font_size=18, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    
    toc_table = doc.add_table(rows=1, cols=2)
    toc_table.style = 'Table Grid'
    toc_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    toc_table.autofit = False
    
    tblPr = toc_table._element.xpath('w:tblPr')
    if tblPr:
        bidiVisual = parse_xml(r'<w:bidiVisual xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
        tblW = parse_xml(r'<w:tblW w:w="5000" w:type="pct" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
        tblPr[0].append(bidiVisual)
        tblPr[0].append(tblW)

    h_cells = toc_table.rows[0].cells
    add_arabic_paragraph(h_cells[0], 'الموضوع', bold=True, font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
    add_arabic_paragraph(h_cells[1], 'الصفحة', bold=True, font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
    for cell in h_cells:
        if len(cell.paragraphs) > 1: cell._element.remove(cell.paragraphs[0]._element)
    
    for item in toc_items:
        row_cells = toc_table.add_row().cells
        add_arabic_paragraph(row_cells[0], item, font_size=12, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=0)
        add_arabic_paragraph(row_cells[1], '', alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
        for cell in row_cells:
            if len(cell.paragraphs) > 1: cell._element.remove(cell.paragraphs[0]._element)
            for p in cell.paragraphs: p.paragraph_format.line_spacing = 1.0

def set_margins(doc):
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

# =====================================================================
# هيكلة المستند الرئيسي وإضافة الخطة
# =====================================================================
def build_proposal():
    doc = Document()
    set_margins(doc)
    
    # --- صفحة الغلاف ---
    for _ in range(3): doc.add_paragraph()
    add_arabic_paragraph(doc, 'جامعة مسقط', bold=True, font_size=24, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    # --- المتن ---
    add_heading_arabic(doc, '1. المقدمة')
    add_arabic_paragraph(doc, 'النص العربي يوضع هنا... (مع ملاحظة أن المراجع مثل Elkirmis (2025) ستكون مضبوطة تماماً).')

    # --- المراجع ---
    doc.add_page_break()
    add_heading_arabic(doc, 'قائمة المراجع')
    add_arabic_paragraph(doc, 'اسم المرجع الإنجليزي يكتب هنا', alignment=WD_ALIGN_PARAGRAPH.LEFT)
    
    return doc

# =====================================================================
# التنفيذ
# =====================================================================
if __name__ == '__main__':
    doc = build_proposal()
    out_path = r'C:\Path\To\Your_Proposal_Final.docx'
    doc.save(out_path)
    print(f"تم حفظ الملف بنجاح في: {out_path}")
```

## التوجيهات الإلزامية في هذا القالب:
1. **لغة الفقرة (w:lang):** إرفاق المقياس `<w:lang w:val="ar-SA" w:bidi="ar-SA" />` هو الشرط الأساسي الذي يمنع انقلاب علامات الترقيم في فقرات الوورد.
2. **المحاذاة المزدوجة (Justify):** يتم ضبط الفقرات العادية والعناوين والمراجع العربية بمحاذاة `WD_ALIGN_PARAGRAPH.JUSTIFY` فقط؛ لأن الاعتماد على الـ Right قد يعكس التنسيق المليء بالنصوص الأجنبية لليسار في بيئة الـ bidi.
3. **الفهرس الثابت:** تجنب استخدام الحقول التلقائية `TOC` في المستندات المولدة بـ Python؛ استخدم الجداول بخصائص `bidiVisual` مع تنظيف الفقرات الافتراضية للوورد داخل الخلايا لمنع الجدول من التضخم.
4. **لغة الهوامش:** المراجع الأجنبية يجب وضعها `WD_ALIGN_PARAGRAPH.LEFT`، وكل المراجع يتم نسخها كفقرات نصية يدوية للحفاظ على التناسق الحرفي.

---

## ⚠️ قاعدة انعكاس المحاذاة في بيئة RTL (Bidi Alignment Inversion)
**تاريخ الاكتشاف:** 8 مايو 2026

عند تفعيل `w:bidi val="1"` على فقرة عربية في python-docx، يقوم Word بعكس معنى `LEFT` و `RIGHT`:

| ما تكتبه في الكود | ما يظهر فعلياً في Word (مع bidi=1) |
|---|---|
| `WD_ALIGN_PARAGRAPH.LEFT` | ← النص يظهر على **اليمين** ✅ (البداية في العربية) |
| `WD_ALIGN_PARAGRAPH.RIGHT` | ← النص يظهر على **اليسار** ❌ |
| `WD_ALIGN_PARAGRAPH.CENTER` | ← يبقى في **الوسط** (لا يتأثر) |
| `WD_ALIGN_PARAGRAPH.JUSTIFY` | ← يبقى **ممتداً** (لا يتأثر) ← **الخيار الأكثر أماناً** |

**القاعدة الذهبية:** إذا كان النص عربياً ويجب أن يبدأ من اليمين، استخدم `LEFT` أو `JUSTIFY` (الأكثر أماناً). لا تستخدم `RIGHT` أبداً في فقرات عربية مع bidi.

---

## ⚠️ قاعدة تنظيف أكواد LaTeX عند التحويل لـ Word (LaTeX-to-DOCX Cleanup)
**تاريخ الاكتشاف:** 8 مايو 2026

عند تحويل ملفات `.tex` إلى Word، يجب اتباع الترتيب التالي بصرامة:

### ❌ الترتيب الخاطئ (يُدمر النص):
```python
# هذا يحذف كل } أولاً فيتكسر الـ regex بالكامل!
title = line.replace(r'\section{', '').replace('}', '')
title = re.sub(r'\\mbox\{\\textenglish\{([^}]+)\}\}', r'\1', title)  # لن يطابق شيئاً!
```

### ✅ الترتيب الصحيح (Regex أولاً، ثم حذف الأقواس):
```python
def clean_latex(text):
    # 1. حذف الاستشهادات أولاً
    text = re.sub(r'\\mbox\{\\textenglish\{\\cite\{[^}]+\}\}\}', '', text)
    text = re.sub(r'\\cite\{[^}]+\}', '', text)
    # 2. استخراج محتوى الأوامر المتداخلة
    for _ in range(5):  # حد أقصى لمنع الحلقة اللانهائية
        new = re.sub(r'\\mbox\{\\textenglish\{([^}]*)\}\}', r'\1', text)
        if new == text: break
        text = new
    # 3. باقي الأوامر
    for _ in range(5):
        new = re.sub(r'\\LR\{([^}]*)\}', r'\1', text)
        if new == text: break
        text = new
    # 4. أخيراً: حذف الأقواس المتبقية
    text = text.replace('{', '').replace('}', '')
    return text.strip()
```

### قاعدة استخراج العناوين:
لا تستخدم `.replace('}', '')` لاستخراج عناوين `\chapter{...}`. بدلاً من ذلك، استخدم دالة عد الأقواس:
```python
def extract_title(line, cmd):
    idx = line.find('{', line.find(cmd))
    depth = 0
    for i in range(idx, len(line)):
        if line[i] == '{': depth += 1
        elif line[i] == '}':
            depth -= 1
            if depth == 0:
                return clean_latex(line[idx+1:i])
    return clean_latex(line[idx+1:])
```

---

## ✅ التحديث الشامل v3 — تنظيف LaTeX المتقدم (LaTeX-to-DOCX Cleanup v3)
**تاريخ الاكتشاف:** 10 مايو 2026

### المشاكل الجديدة المكتشفة وحلولها:

| المشكلة | السبب | الحل |
|---|---|---|
| `\hypertarget{key}{}` يظهر في النص | لم يكن في قائمة التنظيف | أضف regex لإزالته |
| `\textit{...}` يبقى داخل `\item` | `clean_latex()` لا تُطبَّق على أسطر `\item` بشكل كافٍ | أنشئ `clean_item_line()` منفصلة |
| `\begin{enumerate}` لا يُعالَج | لم يكن في كود معالجة البيئات | أضف معالجة كاملة مع عداد ترقيم |
| أسطر LaTeX-only تظهر كنص فارغ | لم تُصنَّف ضمن الأسطر المحذوفة | استخدم `skip_patterns` list |

---

### ✅ دالة `clean_latex()` الشاملة (v3):
```python
def clean_latex(text):
    """Clean LaTeX markup from text - run BEFORE stripping braces."""
    # 0. Remove \hypertarget{key}{} completely
    text = re.sub(r'\\hypertarget\{[^}]*\}\{[^}]*\}', '', text)
    # 1. Remove citations
    text = re.sub(r'\\mbox\{\\textenglish\{\\cite\{[^}]+\}\}\}', '', text)
    text = re.sub(r'\\cite\{[^}]+\}', '', text)
    # 2. Extract nested command content (bounded loop)
    for _ in range(5):
        new = re.sub(r'\\mbox\{\\textenglish\{([^}]*)\}\}', r'\1', text)
        if new == text: break
        text = new
    for _ in range(5):
        new = re.sub(r'\\textenglish\{([^}]*)\}', r'\1', text)
        if new == text: break
        text = new
    for _ in range(5):
        new = re.sub(r'\\LR\{([^}]*)\}', r'\1', text)
        if new == text: break
        text = new
    for _ in range(5):
        new = re.sub(r'\\textbf\{([^}]*)\}', r'\1', text)
        if new == text: break
        text = new
    for _ in range(5):
        new = re.sub(r'\\textit\{([^}]*)\}', r'\1', text)
        if new == text: break
        text = new
    for _ in range(5):
        new = re.sub(r'\\emph\{([^}]*)\}', r'\1', text)
        if new == text: break
        text = new
    # 3. Handle \url{...}
    text = re.sub(r'\\url\{([^}]+)\}', r'\1', text)
    # 4. Remove remaining LaTeX commands
    text = re.sub(r'\\[a-zA-Z]+\*?\{[^}]*\}', '', text)
    text = re.sub(r'\\[a-zA-Z]+\*?', '', text)
    # 5. Finally: strip remaining braces
    text = text.replace('{', '').replace('}', '')
    return text.strip()
```

---

### ✅ دالة `clean_item_line()` المنفصلة لأسطر `\item`:
```python
def clean_item_line(line):
    """Clean a single item line of all LaTeX markup."""
    # Remove \item prefix
    line = re.sub(r'^\\item\s*', '', line.strip())
    # Remove \hypertarget
    line = re.sub(r'\\hypertarget\{[^}]*\}\{[^}]*\}', '', line)
    # Extract text from \textit{}, \textbf{}, \emph{}
    for _ in range(5):
        new = re.sub(r'\\textit\{([^}]*)\}', r'\1', line)
        if new == line: break
        line = new
    for _ in range(5):
        new = re.sub(r'\\textbf\{([^}]*)\}', r'\1', line)
        if new == line: break
        line = new
    for _ in range(5):
        new = re.sub(r'\\emph\{([^}]*)\}', r'\1', line)
        if new == line: break
        line = new
    # Extract \url{...}
    line = re.sub(r'\\url\{([^}]+)\}', r'\1', line)
    # Remove citations
    line = re.sub(r'\\cite\{[^}]+\}', '', line)
    line = re.sub(r'\\mbox\{[^}]*\}', '', line)
    # Strip remaining LaTeX commands
    line = re.sub(r'\\[a-zA-Z]+\*?\{[^}]*\}', '', line)
    line = re.sub(r'\\[a-zA-Z]+\*?', '', line)
    line = line.replace('{', '').replace('}', '')
    return line.strip()
```

---

### ✅ قائمة `skip_patterns` — أسطر LaTeX-only يجب تجاهلها:
```python
skip_patterns = [
    r'^\s*\\begin\{',
    r'^\s*\\end\{',
    r'^\s*\\newpage',
    r'^\s*\\clearpage',
    r'^\s*\\pagebreak',
    r'^\s*\\vspace',
    r'^\s*\\hspace',
    r'^\s*\\noindent\s*$',
    r'^\s*\\label\{',
    r'^\s*\\index\{',
    r'^\s*\\bibliographystyle\{',
    r'^\s*\\bibliography\{',
    r'^\s*%',          # LaTeX comments
    r'^\s*\\\\$',      # lone double backslash
]

def should_skip(line):
    return any(re.match(p, line) for p in skip_patterns)
```

---

### ✅ معالجة بيئات `enumerate` و`itemize`:
```python
def process_latex_lines(lines):
    """Process LaTeX lines into (text, is_list_item, item_number) tuples."""
    result = []
    in_enumerate = False
    in_itemize = False
    item_counter = 0
    
    for line in lines:
        stripped = line.strip()
        
        if re.match(r'\\begin\{enumerate\}', stripped):
            in_enumerate = True
            item_counter = 0
            continue
        if re.match(r'\\end\{enumerate\}', stripped):
            in_enumerate = False
            continue
        if re.match(r'\\begin\{itemize\}', stripped):
            in_itemize = True
            continue
        if re.match(r'\\end\{itemize\}', stripped):
            in_itemize = False
            continue
        
        if stripped.startswith(r'\item'):
            clean = clean_item_line(stripped)
            if not clean:
                continue
            if in_enumerate:
                item_counter += 1
                result.append((f"{item_counter}. {clean}", True, item_counter))
            elif in_itemize:
                result.append((f"• {clean}", True, 0))
            else:
                result.append((clean, True, 0))
            continue
        
        if should_skip(stripped):
            continue
        
        clean = clean_latex(stripped)
        if clean:
            result.append((clean, False, 0))
    
    return result
```

---

### ⚠️ قواعد ذهبية لتنظيف LaTeX في DOCX:
1. **دائماً** شغّل regex قبل حذف الأقواس — لا تعكس الترتيب.
2. **أنشئ** `clean_item_line()` منفصلة عن `clean_latex()` لأسطر `\item`.
3. **استخدم** `skip_patterns` لتجاهل أسطر LaTeX البنيوية قبل إضافتها للـ DOCX.
4. **عالج** `\begin{enumerate}` بعداد ترقيم منفصل وليس كنص خام.
5. **استخدم** حلقات bounded (حد أقصى 5 تكرارات) في regex للأوامر المتداخلة.
6. **تحقق** من الناتج بـ regex للتأكد من نظافة الملف:
```python
latex_residue = [p.text for p in doc.paragraphs if re.search(r'\\[a-zA-Z]', p.text)]
if not latex_residue:
    print("ALL CLEAN ✅")
```

## ⚠️ تحديث مايو 2026: إصلاحات الأخطاء الحرجة في الاستشهادات والتحويل

تم رصد 3 مشاكل حرجة في مايو 2026 وتم حلها برمجياً لضمان سلامة التجميع والمراجع:

1. **التحويل للوورد (python-docx vs Pandoc):**
   * يُمنع منعاً باتاً استخدام Pandoc لتحويل أبحاث اللاتكس العربية إلى وورد، نظراً لأنه يعبث بالفهرس والعناوين الفرعية والمحاذاة ويعكس هوامش الصفحة ومراجع الحاشية.
   * **الحل:** استخدام سكريبت بايثون مخصص يمر على مستند اللاتكس سطراً سطراً ويبني ملف الوورد بخصائص الـ XML المعتمدة لضمان التنسيق السليم.

2. **خطأ العناوين المحذوفة أثناء التنظيف بالـ Regex:**
   * **المشكلة:** تطبيق Regex لتنظيف السطر بالكامل (مثل `re.sub(r'\\w+\*?\{.*?\}', '', text)`) قبل استخراج العناوين الفرعية (مثل `\\section{...}`) يؤدي إلى حذف العنوان بالكامل.
   * **الحل:** استخراج النص الموجود بين الأقواس المعقوفة أولاً باستخدام المجموعات في Regex (مثل `group(1)`)، ثم تنظيف النص المستخرج لاحقاً.

3. **حصر لغة المصطلحات الإنجليزية وعلامات الترقيم (Polyglossia & Bidi):**
   * **المشكلة:** استخدام الماكرو `\\LR{...}` للمصطلحات الإنجليزية أو الاستشهادات متعددة الكلمات يسبب انقلاب الأقواس وعكس الكلمات في محرك Polyglossia.
   * **الحل:** دائماً استخدم `\\textenglish{...}` لجميع المصطلحات والأقواس الإنجليزية داخل المستند (مثال: `\\textenglish{\\parencite{smith2025}}` أو `\\textenglish{(Tax Stabilization Clauses)}`).

## ⚠️ تحديث يونيو 2026: حلول المشاكل البرمجية المتقدمة للتحويل للوورد (تفادي عيوب الأقواس، المحاذاة، اختفاء الفقرات)

تم تحديث البروتوكول لتوثيق 6 مشاكل حرجة تم حلها في سكربتات التوليد لتفادي تكرار الأخطاء الفنية:

### 1. حل مشكلة انقلاب الأقواس الإنجليزية داخل الفقرات العربية (Parentheses Reversal)
* **المشكلة:** عند إدراج مصطلح إنجليزي أو اختصار بين أقواس مثل `(EEG)` أو `(Design Justice)` داخل فقرة عربية (RTL)، تظهر الأقواس مقلوبة أو معكوسة الاتجاه (مثل `)EEG(`) لأن محررات النصوص تعامل الأقواس كرموز اتجاهية وتفشل في معالجتها عند حدود اللغة.
* **الحل:** تقسيم النص في الفقرة برمجياً إلى أجزاء (Arabic & English Runs). أي جزء يحتوي على مصطلحات إنجليزية وأرقام، مع الأقواس المحيطة بها، يجب وضعه في Run مستقل تماماً، مع ضبط اتجاهه إلى LTR وتعيين خط `Times New Roman` ولغة `en-US` للـ Run.
* **مثال برمجي للتقسيم:**
```python
def split_english_arabic(text):
    # تطابق الكلمات اللاتينية مع الأقواس المحيطة بها
    pattern = r'([\s]*\(?[A-Za-z0-9_\-\s,\.:;@#%&\*]+[\)]?[\s]*)'
    parts = re.split(pattern, text)
    result = []
    for part in parts:
        if not part: continue
        is_english = bool(re.search(r'[A-Za-z0-9]', part))
        result.append((part, is_english))
    return result
```

### 2. معالجة اختفاء الفقرات وتلف المستند بسبب ترتيب عناصر الـ Run Properties (`rPr`)
* **المشكلة:** عند تعديل خصائص الـ Run (`rPr`) لإضافة الاتجاه من اليمين لليسار (`w:rtl`) ولغة الكتابة (`ar-SA`) عبر `python-docx` وحقن الـ XML، فإن مواصفات OpenXML تفرض ترتيباً صارماً (Strict Sequence Schema) لداخل عنصر `<w:rPr>`. إذا تم إلحاق `w:rtl` في نهاية العنصر، يرى Word المستند كملف تالف ويقوم بحذف الفقرة المصابة بالكامل بصمت.
* **الحل:** يجب حقن عنصر `w:rtl` كأول ابن لعنصر `rPr` باستخدام الدالة `.insert(0, ...)` لمنع التلف، ثم إلحاق عناصر الخط واللغة والوزن والمسافات بترتيب متسلسل صحيح.
* **مثال برمجي للحقن الآمن:**
```python
def set_rtl_run(run, font_size=14):
    rPr = run._element.get_or_add_rPr()
    # إدراج rtl أولاً كابن أول لضمان التوافق مع الـ Schema
    rtl = parse_xml(r'<w:rtl w:val="1" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    rPr.insert(0, rtl)
    
    # إلحاق الخصائص الأخرى بالتسلسل
    lang = parse_xml(r'<w:lang w:val="ar-SA" w:bidi="ar-SA" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    cs_font = parse_xml(r'<w:rFonts w:cs="Simplified Arabic" w:ascii="Simplified Arabic" w:hAnsi="Simplified Arabic" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    cs_sz = parse_xml(f'<w:szCs w:val="{font_size * 2}" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    rPr.append(lang)
    rPr.append(cs_font)
    rPr.append(cs_sz)
```

### 3. تجنب فخ محاذاة العناوين العربية المعكوسة (Bidi Alignment Inversion)
* **المشكلة:** عند تفعيل `w:bidi val="1"` على فقرة عربية، يعكس Microsoft Word تفسير المحاذاة لـ `LEFT` و `RIGHT`:
  - تحديد `WD_ALIGN_PARAGRAPH.RIGHT` في الكود يجعل العنوان يظهر في أقصى اليسار.
  - تحديد `WD_ALIGN_PARAGRAPH.LEFT` يجعله يظهر في أقصى اليمين (وهو الصحيح للعربية).
* **الحل:** ضبط محاذاة العناوين الفرعية والفقرات العربية التي تبدأ من اليمين إلى `LEFT` أو `JUSTIFY` (المحاذاة الموزعة وهي الأكثر أماناً). لا تستخدم `RIGHT` أبداً في فقرات عربية bidi.

### 4. إزالة أكواد الماكرو المتداخلة وبقايا اللاتكس (Recursive/Nested LaTeX parsing)
* **المشكلة:** استخدام تعابير Regex البسيطة (مثل `.*?`) لتنظيف الماكرو ينهار عند وجود ماكرو متداخلة مثل `\textenglish{\parencite{key}}` فيتوقف المطابق عند أول قوس إغلاق ويترك أكواد المراجع البرمجية ظاهرة في المتن النهائي للوورد.
* **الحل:** استخدام مفسر أحرف متسلسل (Character-by-character scanner parser) يتتبع عمق الأقواس المعقوفة ويستخرج المحتوى بشكل صحيح، مع ترجمة الاستشهادات إلى الصيغة النصية الأكاديمية (APA) المقابلة بالاعتماد على قاموس المراجع المستخلص من ملف الـ `.bib` أو `.bbl`.

### 5. فهرس المحتويات الساكن والمحاذاة المثالية (Static Table of Contents Table)
* **المشكلة:** الفهارس التلقائية تطلب تحديثاً يدوياً من المستخدم، والفهارس المعتمدة على نقاط القائد (Dot Leaders) تصبح معوجة ومحاذاتها مشوهة عند عرضها بخطوط متغيرة العرض.
* **الحل:** بناء الفهرس برمجياً كـ **جدول وورد ساكن من عمودين** (الموضوع والصفحة)، مع تفعيل خاصية الاتجاه من اليمين لليسار للجدول (`w:bidiVisual` و `w:tblW` بعرض 5000 للنسبة المئوية 100%) وتصفير المسافات الإضافية `space_after=0` وتعيين `line_spacing=1.0` داخل الفقرات لمنع تمدد الخلايا وضمان محاذاة الأرقام بشكل مثالي.

### 6. التعامل التلقائي مع قفل الملفات عند الحفظ (PermissionError)
* **المشكلة:** في بيئة التشغيل المحلية، عندما يقوم العميل أو الباحث بفتح المستند الناتج في برنامج Microsoft Word، يمنع نظام التشغيل Windows عملية الحفظ للسكريبت البرمجي ويرمي خطأ `PermissionError` مما يؤدي لأانهيار السكريبت بالكامل.
* **الحل:** صيد استثناء `PermissionError` عند استخدام دالة الحفظ `.save()`، وحفظ الملف تلقائياً كاسم بديل بإصدار متسلسل (مثال: إضافة `_v2.docx`) وتنبيه الباحث لمراجعة النسخة الجديدة، مما يضمن سير العمل دون توقف.
```python
try:
    doc.save(output_path)
except PermissionError:
    alt_path = output_path.replace(".docx", "_v2.docx")
    doc.save(alt_path)
    print(f"File locked by Word! Saved to alternative path: {alt_path}")
```

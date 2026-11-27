# بروتوكول بناء ملف الوورد الأكاديمي للرسائل العلمية (v8)
# Academic Thesis DOCX Builder Protocol

## المشكلة الجذرية
عند تحويل رسالة ماجستير من ملفات Word متعددة إلى ملف Word واحد منسق أكاديمياً 
(مطابق لنسخة LaTeX)، واجهنا 6 مشاكل حرجة تم حلها عبر 8 تكرارات.

---

## المشاكل والحلول (بالترتيب الزمني)

### 1. الحروف العربية تتشوه عند نسخ PDF → Word
**السبب:** خط `Simplified Arabic` في LaTeX ينتج glyphs بـ Unicode mapping خاطئ.
**الحل:** تغيير الخط في LaTeX إلى `Traditional Arabic` الذي يحافظ على ترميز Unicode سليم.

### 2. العناوين الفرعية الرقمية (مثل 2.3.5.5) لا تظهر بخط عريض
**السبب:** دالة `classify_heading()` كانت تعتمد فقط على بادئات نصية عربية (الفصل، المبحث، المطلب).
**الحل:** إضافة regex لصيد العناوين الرقمية:
```python
if re.match(r'^([\d\.]+)\s+.*', t) and len(t) < 150:
    return 'subsubsection'
```
**درع أمان إضافي:** فحص هل الفقرة كانت bold أصلاً في الملف المصدر:
```python
b_len = sum(len(r.text) for r in p.runs if r.bold)
is_bold_para = b_len > len(p.text.strip()) * 0.7
```

### 3. عناوين الفصول تذهب لليسار بدل التوسيط
**السبب:** كل العناوين كانت تستخدم `WD_ALIGN_PARAGRAPH.RIGHT`.
**الحل:** Level 1 (فصول) = `CENTER`، Level 2/3 (مباحث/مطالب) = `JUSTIFY`.
```python
align = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.JUSTIFY
```

### 4. ⚠️ الجداول تطير لآخر المستند (المشكلة الأخطر!)
**السبب:** `clean_doc.element.body.append(new_tbl_xml)` يضع العنصر **بعد** `<w:sectPr>` 
(مستشعر نهاية القسم)، ومكتبة python-docx تعرض كل شيء بعد sectPr في النهاية.
**الحل الذهبي:** إدراج الجدول **قبل** sectPr مباشرة:
```python
def insert_before_sectpr(clean_doc, xml_element):
    sect = clean_doc.element.body.sectPr
    if sect is not None:
        sect.addprevious(xml_element)
    else:
        clean_doc.element.body.append(xml_element)
```
> **ملاحظة حرجة:** هذا الحل يعمل أيضاً مع `doc.add_paragraph()` لأن python-docx 
> تستخدم body.append داخلياً، لكن الفقرات تحصل على ترتيب صحيح لأنها تُضاف تسلسلياً. 
> المشكلة تظهر فقط مع الجداول المنسوخة يدوياً عبر deepcopy.

### 5. الجداول تتجاوز عرض الصفحة
**السبب:** تطبيق `Table Grid` style يفرض أعمدة بعرض ثابت قد يتجاوز هوامش الصفحة.
**الحل:** حقن XML مباشرة في خصائص الجدول:
```python
def force_table_width(tbl_xml, page_width_emu):
    nsmap = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    tblPr = tbl_xml.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = parse_xml('<w:tblPr xmlns:w="..."/>')
        tbl_xml.insert(0, tblPr)
    
    # إزالة العرض القديم
    for old_w in tblPr.findall(qn('w:tblW')):
        tblPr.remove(old_w)
    
    # عرض 100% من الصفحة (5000 = 100% بوحدة أخماس النسبة المئوية)
    tblW = parse_xml('<w:tblW w:w="5000" w:type="pct" xmlns:w="..."/>')
    tblPr.insert(0, tblW)
    
    # تخطيط تلقائي
    layout = parse_xml('<w:tblLayout w:type="autofit" xmlns:w="..."/>')
    tblPr.append(layout)
```

### 6. جدول يظهر بعد المراجع
**السبب:** في ملف Word المصدر، الباحثة وضعت جدول ملحق بعد قائمة المراجع.
**الحل:** خوارزمية "التجميع المؤقت" (Buffering):
1. عند الوصول لعنوان "المراجع"، يتم تفعيل `in_references = True`
2. كل الفقرات اللاحقة تُجمع في `collected_references[]` بدون طباعتها
3. إذا ظهر جدول أثناء جمع المراجع، يُعاد `in_references = False` ويُدرج الجدول في مكانه الطبيعي
4. في النهاية المطلقة للمستند، تُطبع قائمة المراجع المجمعة

---

## هندسة دمج الملفات المتعددة (Splice Architecture)

عندما يكون فصل معين في ملف Word مستقل أحدث من النسخة الموجودة في ملف الرسالة الكامل:

```
Document 1 (الرسالة الكاملة) ──► قراءة الفصل 1 + 2
         │
         ▼ عند الوصول لـ "الفصل الثالث" → break
         
Document 2 (الفصل المحدث) ──► قراءة الفصل 3 + جداوله + مراجعه
         │
         ▼ في النهاية
         
Buffer ──► طباعة قائمة المراجع المجمعة
```

```python
# Phase 1: Read until splice point
for el in docx_iter(source_doc_1.element.body):
    if "الفصل الثالث" in p_text and len(p_text) < 50:
        break  # Stop! Switch to Document 2

# Phase 2: Read updated chapter
for el in docx_iter(source_doc_2.element.body):
    # Process normally...

# Phase 3: Flush buffered references
if collected_references:
    clean_doc.add_page_break()
    add_heading_arabic(clean_doc, "قائمة المراجع", level=1)
    for ref_text in collected_references:
        # ...
```

---

## دالة معالجة الجداول الموحدة

```python
def process_table(clean_doc, el):
    """Deep-copy, force width, insert correctly, format RTL."""
    new_tbl_xml = deepcopy(el)
    force_table_width(new_tbl_xml, None)
    insert_before_sectpr(clean_doc, new_tbl_xml)
    
    new_tbl = docx.table.Table(new_tbl_xml, clean_doc)
    new_tbl.autofit = True
    
    for row_idx, row in enumerate(new_tbl.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for cp in cell.paragraphs:
                cell_txt = cp.text.strip()
                cp.clear()
                set_rtl_paragraph(cp)
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = cp.add_run(cell_txt)
                run.bold = (row_idx == 0)
                set_rtl_run(run, font_size=12 if row_idx == 0 else 11)
```

---

## أخطاء بيئة Windows يجب تجنبها

### UnicodeEncodeError مع cp1256
رموز Unicode مثل ✅ (U+2705) لا تعمل مع `print()` على Windows cp1256.
**الحل:** استخدام نص ASCII فقط في رسائل الطباعة:
```python
# ❌ خطأ
print(f"✅ Clean DOCX generated -> {save_path}")

# ✔️ صحيح  
print(f"Done! -> {save_path}")
```

### PermissionError عند الحفظ
إذا كان ملف الوورد مفتوحاً في Microsoft Word:
**الحل:** استخدام أسماء متسلسلة (v1, v2, v3...) لتجنب الكتابة فوق ملف مفتوح.

---

## القواعد الذهبية (Checklist)

- [ ] **الجداول:** استخدم `insert_before_sectpr()` وليس `body.append()`
- [ ] **عرض الجداول:** استخدم `force_table_width()` بدل `Table Grid` style
- [ ] **المراجع:** اجمعها في buffer واطبعها في النهاية المطلقة
- [ ] **العناوين:** Level 1 = CENTER، البقية = JUSTIFY
- [ ] **العناوين الرقمية:** regex `r'^([\d\.]+)\s+.*'`
- [ ] **الخط العريض:** فحص bold ratio > 70% من طول الفقرة
- [ ] **دمج الملفات:** break عند splice point، لا تقرأ الأقدم
- [ ] **الطباعة:** لا Unicode decorations في print على Windows
- [ ] **اسم الملف:** تسلسلي أو إضافة سحبة (مثل _v2) لتفادي PermissionError عند قفل الملف
- [ ] **المحاذاة RTL:** العناوين الفرعية يجب محاذاتها لـ LEFT أو JUSTIFY وليس RIGHT لتجنب طيرانها لليسار (Alignment Inversion)
- [ ] **المفسر التكراري:** استخدام مفسر أحرف يعتمد على عمق الأقواس لتفكيك الماكرو المتداخلة مثل \textenglish{\parencite{...}}
- [ ] **فصل الـ Runs:** فصل الكلمات العربية والإنجليزية داخل الفقرة في Runs مستقلة لمنع انقلاب الأقواس الإنجليزية مثل (EEG)

---

## 8. المشاكل البرمجية المتقدمة عند التحويل للوورد (تحديث يونيو 2026)

وثقنا 6 مشاكل برمجية حرجة واجهتنا أثناء تحويل الملفات العربية المتقدمة من LaTeX إلى Word وكيفية التغلب عليها لمنع تكرارها:

### 8.1 انقلاب الأقواس الإنجليزية داخل النص العربي (Parentheses Reversal)
* **السبب:** عند كتابة مصطلح أو مرجع إنجليزي بين قوسين مثل `(EEG)` أو `(Design Justice)` داخل فقرة عربية (RTL)، يتعامل الوورد مع الأقواس كرموز اتجاهية. إذا كُتبت في نفس الـ Run مع الكلمات العربية، يقوم الوورد بقلب اتجاه الأقواس فتظهر كـ `)EEG(` أو `(EEG`.
* **الحل:** يجب تجزئة الفقرة إلى Runs منفصلة. أي جزء إنجليزي أو بين قوسين يُعزل في Run مستقل بنسق LTR:
  1. يُضبط خطه إلى خط إنجليزي مثل `Times New Roman`.
  2. يُعطل اتجاه الـ bidi للـ Run (`w:rtl val="0"`).
  3. تُحدد لغته كـ `en-US`.

### 8.2 اختفاء الفقرات بسبب ترتيب عناصر الـ Run Properties (`rPr`)
* **السبب:** حقن خصائص XML للـ Run (مثل `w:rtl` أو `w:lang`) في python-docx يخضع لمخطط صارم (Strict Sequence Schema) في مواصفات OpenXML. إلحاق العناصر بترتيب خاطئ (مثال: إلحاق `rtl` كآخر عنصر بدلاً من إدراجه في البداية) يجعل الوورد يعتبر الفقرة تالفة ويخفيها بالكامل بصمت.
* **الحل:** يجب إدراج عنصر `w:rtl` كأول ابن لعنصر `<w:rPr>` دائماً باستخدام `.insert(0, rtl)` ثم إلحاق بقية العناصر مثل الخط واللغة والوزن.

### 8.3 عكس محاذاة العناوين والفقرات (Bidi Alignment Inversion)
* **السبب:** في الفقرات ذات الاتجاه من اليمين لليسار (`w:bidi val="1"`)، يقوم Word بعكس دلالة الاتجاه:
  - `WD_ALIGN_PARAGRAPH.RIGHT` ← تحاذي النص إلى **اليسار** ❌.
  - `WD_ALIGN_PARAGRAPH.LEFT` ← تحاذي النص إلى **اليمين** (البداية العربية) ✅.
* **الحل:** ضبط الفقرات والعناوين العربية التي تبدأ من اليمين بـ `LEFT` أو `JUSTIFY` (المحاذاة الموزعة وهي الأكثر أماناً).

### 8.4 بقاء بقايا أكواد اللاتكس المتداخلة (Nested LaTeX Residues)
* **السبب:** تفشل تعابير Regex البسيطة مثل `\\textenglish\{(.*?)\}` في التعامل مع الأكواد المتداخلة مثل `\textenglish{\parencite{key}}` أو `\textenglish{\textbf{...}}` وتتوقف عند أول قوس غلق `}` تاركة بقية الكود ظاهراً.
* **الحل:** استخدام مفسر أحرف متسلسل (Character-by-character scanner parser) يتتبع عمق الأقواس المعقوفة `{}` ومطابقتها لاستخراج الأوامر الداخلية وترجمتها بالاعتماد على قاموس المراجع المستخلص من ملف الـ `.bib` أو `.bbl` إلى صيغة APA الأكاديمية المقابلة في الوورد.

### 8.5 فهرس المحتويات الساكن (Static TOC Table)
* **السبب:** الفهارس التلقائية لا تعمل عند التوليد البرمجي وتتطلب تحديثاً يدوياً من الباحث، والفهارس المبنية بالنقاط تفشل محاذاتها بسبب اختلاف عرض الحروف في الخطوط المتغيرة العرض.
* **الحل:** بناء الفهرس كجدول ساكن من عمودين وتفعيل خاصية الاتجاه من اليمين لليسار للجدول (`w:bidiVisual` و `w:tblW` للنسبة المئوية) مع تصفير المسافات الإضافية `space_after=0` وتعيين `line_spacing=1.0` لكي لا يتضخم الجدول.

### 8.6 تعطل الحفظ بسبب قفل الملفات (PermissionError)
* **السبب:** إذا كان ملف الوورد مفتوحاً لدى الباحث أثناء تشغيل السكريبت، يمنع نظام Windows التعديل البرمجي ويرمي خطأ `PermissionError`.
* **الحل:** صيد استثناء `PermissionError` وحفظ الملف تلقائياً كنسخة متسلسلة بديلة (مثال: إضافة `_v2.docx`) وتنبيه الباحث.

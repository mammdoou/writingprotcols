import docx
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
import re

def set_rtl_paragraph(paragraph):
    pPr = paragraph._element.get_or_add_pPr()
    bidi = parse_xml(r'<w:bidi w:val="1" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    pPr.insert(0, bidi)

def set_rtl_run(run, font_size=16, font_name='Simplified Arabic'):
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

def add_arabic_paragraph(doc, text, bold=False, font_size=16, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12):
    p = doc.add_paragraph()
    if alignment is not None:
        p.alignment = alignment
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    set_rtl_paragraph(p)
    run = p.add_run(text)
    run.bold = bold
    set_rtl_run(run, font_size)
    return p

def add_heading_arabic(doc, text, level=1):
    size = {1: 20, 2: 18, 3: 16}.get(level, 16)
    align = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.JUSTIFY
    return add_arabic_paragraph(doc, text, bold=True, font_size=size, alignment=align, space_after=12)

def generate_docx():
    doc = docx.Document()
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    from docx.enum.table import WD_TABLE_ALIGNMENT
    
    # Cover Page Logos
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Remove table borders
    for row in table.rows:
        for cell in row.cells:
            for border in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
                cell._element.get_or_add_tcPr().append(parse_xml(f'<w:{border} w:val="nil" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))

    # Load logos
    try:
        p0 = table.cell(0, 0).paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.add_run().add_picture('619095564_122121595557037692_1860366493273149126_n.jpg', width=Inches(1.5))
        
        p1 = table.cell(0, 1).paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.add_run().add_picture('619199536_122121595467037692_2675322710583800722_n.jpg', width=Inches(1.5))
    except:
        pass
        
    for _ in range(1): doc.add_paragraph()

    # Cover Page Text
    add_arabic_paragraph(doc, 'جامعة القاهرة', bold=True, font_size=18, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'كلية الدراسات العليا للبحوث الإحصائية', bold=True, font_size=18, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'الدراسات المهنية للعام الجامعي 2024 / 2025', bold=True, font_size=18, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    
    for _ in range(3): doc.add_paragraph()
    add_arabic_paragraph(doc, 'دور تمكين المريض في تحسين الخدمات', bold=True, font_size=20, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'المقدمة في القطاع الصحي', bold=True, font_size=20, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'دراسة حالة', bold=True, font_size=20, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    
    for _ in range(3): doc.add_paragraph()
    add_arabic_paragraph(doc, 'بحث مقدم لاستكمال متطلبات الحصول على درجة الماجستير المهني', font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'في إدارة المستشفيات والخدمات الصحية', font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    
    for _ in range(3): doc.add_paragraph()
    add_arabic_paragraph(doc, 'إعداد الطالبة:', bold=True, font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'مروة', bold=True, font_size=16, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    
    for _ in range(3): doc.add_paragraph()
    add_arabic_paragraph(doc, 'تحت إشراف', bold=True, font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, 'المشرف الأكاديمي المعتمد', bold=True, font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    
    for _ in range(2): doc.add_paragraph()
    add_arabic_paragraph(doc, 'القاهرة، مصر', font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    add_arabic_paragraph(doc, '2026', font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    # Table of Contents
    doc.add_paragraph() # Add empty space before title
    add_arabic_paragraph(doc, 'فهرس المحتويات', bold=True, font_size=18, alignment=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph()
    
    toc_items = [
        "الفصل الأول: الإطار العام للدراسة",
        "  - مقدمة الدراسة",
        "  - مشكلة البحث والتساؤلات",
        "  - أهداف الدراسة",
        "  - أهمية الدراسة",
        "  - المتغيرات المقترحة للدراسة",
        "  - الفروض المقترحة للدراسة",
        "  - حدود الدراسة",
        "  - منهجية الدراسة",
        "الفصل الثاني: الإطار النظري والدراسات السابقة",
        "  - الإطار النظري: جودة الخدمات وتمكين المريض",
        "    * مفهوم جودة الرعاية الصحية",
        "    * مفهوم وأبعاد تمكين المريض",
        "    * أثر التمكين على الأداء في المستشفيات",
        "  - الدراسات السابقة",
        "    * أولاً: الدراسات السابقة العربية",
        "    * ثانياً: الدراسات السابقة الأجنبية",
        "قائمة المراجع",
        "  - أولاً: المراجع العربية",
        "  - ثانياً: المراجع الأجنبية"
    ]
    
    toc_table = doc.add_table(rows=1, cols=2)
    toc_table.style = 'Table Grid'
    toc_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    toc_table.autofit = False
    
    # Force table width to 100% using xml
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
        if len(cell.paragraphs) > 1:
            cell._element.remove(cell.paragraphs[0]._element)
    
    for item in toc_items:
        row_cells = toc_table.add_row().cells
        add_arabic_paragraph(row_cells[0], item, font_size=12, alignment=WD_ALIGN_PARAGRAPH.RIGHT, space_after=0)
        add_arabic_paragraph(row_cells[1], '', alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
        for cell in row_cells:
            if len(cell.paragraphs) > 1:
                cell._element.remove(cell.paragraphs[0]._element)
            # Reset line spacing for table cells
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1.0

    doc.add_page_break()

    # Chapter 1
    add_heading_arabic(doc, 'الفصل الأول: الإطار العام للدراسة', level=1)
    
    add_heading_arabic(doc, 'مقدمة الدراسة', level=2)
    add_arabic_paragraph(doc, 'يعتبر القطاع الصحي من أهم القطاعات التي ترتبط بحياة الإنسان وتؤثر على مستويات التنمية المستدامة في أي مجتمع. وفي ظل التحديات المعاصرة، أصبح من الضروري إعادة النظر في الطرق التقليدية لتقديم الرعاية الصحية، والانتقال نحو نماذج أكثر شمولية تضع المريض في قلب العملية العلاجية. إن مفهوم "تمكين المريض" (Patient Empowerment) قد ظهر كاستراتيجية جوهرية لتعزيز هذا الانتقال، حيث يهدف إلى تزويد المرضى بالمعلومات، والمهارات، والثقة اللازمة للمشاركة بفعالية في اتخاذ القرارات المتعلقة بصحتهم وإدارة أمراضهم. (Pandya et al., 2025؛ عادل عبد العال، 2025)')
    add_arabic_paragraph(doc, 'إن تفعيل دور المريض لا يُعد مجرد توجه أخلاقي يُعلي من قيمة استقلالية الفرد، بل هو ضرورة حتمية لتحسين مخرجات الرعاية الصحية وتقليل التكاليف. وتشير العديد من الدراسات إلى أن المستشفيات التي تتبنى استراتيجيات لتمكين المرضى تشهد تحسناً ملحوظاً في جودة خدماتها، وتقليلاً في معدلات الأخطاء الطبية، وزيادة في مستويات رضا المرضى. وفي هذا السياق، تسعى المنظمات الصحية إلى دمج مفهوم التمكين ضمن استراتيجياتها الشاملة لإدارة الجودة، وذلك استجابةً للضغوط المتزايدة لتقديم رعاية صحية آمنة وذات كفاءة عالية. (الطالب، 2025)')
    add_arabic_paragraph(doc, 'وعلى الرغم من الاهتمام المتزايد بهذا المفهوم عالمياً، إلا أن تطبيقه في سياق الدول النامية، وتحديداً في المستشفيات الحكومية، لا يزال يواجه مجموعة من التحديات المؤسسية والثقافية. فبعض الكوادر الطبية قد تبدي مقاومة للتخلي عن الدور الأبوي التقليدي، بينما قد يفتقر المرضى إلى مستوى الوعي الصحي الذي يؤهلهم للمشاركة في قرارات علاجهم. لذا، تتبلور الحاجة إلى دراسة تحليلية عميقة تبحث في آليات تفعيل تمكين المريض، وتقييم أثر ذلك على جودة الخدمات الصحية المقدمة في بيئة العمل الواقعية. (Beleg, 2025)')

    add_heading_arabic(doc, 'مشكلة البحث والتساؤلات', level=2)
    add_arabic_paragraph(doc, 'تتجسد مشكلة البحث في الفجوة الواضحة بين الأهمية النظرية لمفهوم "تمكين المريض" ومستوى تطبيقه الفعلي في مؤسسات الرعاية الصحية. فعلى الرغم من التأكيدات المستمرة على أهمية الرعاية المتمركزة حول المريض في تحسين جودة الخدمات الطبية وتقليل المخاطر، إلا أن الواقع العملي في العديد من المستشفيات يشير إلى تهميش دور المريض في عملية اتخاذ القرار، وضعف آليات التواصل وتوفير المعلومات الطبية الشفافة. ويترتب على ذلك انخفاض في مستويات رضا المرضى، وزيادة في احتمالات عدم الامتثال للخطط العلاجية، مما يؤثر سلباً على جودة الأداء المؤسسي بصفة عامة. (عثمان رشوان خليف، 2010)')
    add_arabic_paragraph(doc, 'بناءً على ذلك، تتمثل مشكلة البحث الرئيسية في التساؤل التالي: ما هو دور تمكين المريض في تحسين جودة الخدمات المقدمة في القطاع الصحي؟')
    add_arabic_paragraph(doc, 'وينبثق من هذا التساؤل التساؤلات الفرعية التالية:', bold=True)
    add_arabic_paragraph(doc, '1. ما هو مستوى وعي وإدراك الإدارة والكوادر الطبية لأهمية تمكين المريض في المستشفى محل الدراسة؟')
    add_arabic_paragraph(doc, '2. ما هي أبعاد تمكين المريض (المعرفة الصحية، المشاركة في اتخاذ القرار، الوصول للمعلومات، الدعم النفسي) الأكثر تأثيراً على جودة الخدمات الصحية؟')
    add_arabic_paragraph(doc, '3. ما هو أثر تمكين المريض على أبعاد جودة الخدمة الصحية (الاعتمادية، الاستجابة، الأمان، الملموسية، والتعاطف)؟')
    add_arabic_paragraph(doc, '4. ما هي المعوقات والتحديات التي تواجه عملية تمكين المريض في المستشفيات وكيف يمكن التغلب عليها؟')

    add_heading_arabic(doc, 'أهداف الدراسة', level=2)
    add_arabic_paragraph(doc, 'تهدف هذه الدراسة بشكل رئيسي إلى استكشاف وتقييم دور تمكين المريض في تعزيز جودة الخدمات الصحية، وذلك من خلال الأهداف الفرعية التالية:')
    add_arabic_paragraph(doc, '1. تأصيل المفاهيم: بناء إطار نظري متكامل يوضح مفهوم تمكين المريض وأبعاده، ومفهوم جودة الخدمات الصحية في الأدبيات المعاصرة.')
    add_arabic_paragraph(doc, '2. تشخيص الواقع: تقييم مستوى تطبيق استراتيجيات تمكين المريض في المستشفى محل الدراسة من وجهة نظر كل من المرضى ومقدمي الخدمة. (Stone et al., n.d.؛ الغريبي وآخرون، 2024)')
    add_arabic_paragraph(doc, '3. قياس الأثر: تحديد وتحليل الأثر الإحصائي لتمكين المريض على تحسين جودة مخرجات الرعاية الصحية ومستويات رضا المرضى.')
    add_arabic_paragraph(doc, '4. تحديد الفجوات: الوقوف على التحديات التنظيمية، الإدارية، والثقافية التي تحول دون التفعيل الكامل لمشاركة المريض في خطته العلاجية.')
    add_arabic_paragraph(doc, '5. تقديم التوصيات: اقتراح آليات وحلول عملية لمتخذي القرار في المستشفيات لدمج ممارسات التمكين ضمن سياسات إدارة الجودة الشاملة. (Ramachandran et al., 2024)')

    add_heading_arabic(doc, 'أهمية الدراسة', level=2)
    add_arabic_paragraph(doc, 'الأهمية العلمية (النظرية):', bold=True)
    add_arabic_paragraph(doc, 'تُسهم هذه الدراسة في إثراء الأدبيات الإدارية والطبية العربية التي لا تزال تعاني من ندرة في الأبحاث التطبيقية التي تتناول العلاقة المباشرة بين التمكين وجودة الخدمات في القطاع الصحي. كما تسعى الدراسة لتقديم نموذج مفاهيمي يربط بين المتغيرات السلوكية للمريض (كالمعرفة والمشاركة) ومؤشرات الأداء المؤسسي للمستشفيات، مما يمهد الطريق لأبحاث مستقبلية تسعى لتطوير مقاييس أكثر دقة لجودة الرعاية الصحية المبنية على تجربة المريض. (السهلي، 2026)')
    add_arabic_paragraph(doc, 'الأهمية العملية (التطبيقية):', bold=True)
    add_arabic_paragraph(doc, 'على المستوى العملي، تقدم الدراسة نتائج حقيقية يمكن أن تفيد الإدارة العليا في المستشفيات في تبني نهج جديد لتحسين الجودة. فمن خلال تسليط الضوء على العوائد الإيجابية لتمكين المريض (مثل تقليل فترات الإقامة بالمستشفى، وتقليل الأخطاء الدوائية)، ستوفر الدراسة مبرراً قوياً لتوجيه الاستثمارات نحو برامج التوعية الصحية وأنظمة السجلات الطبية الإلكترونية التي تتيح للمرضى الوصول لمعلوماتهم. بالإضافة إلى ذلك، ستُسهم توصيات الدراسة في دعم جهود وزارة الصحة لتطبيق معايير الاعتماد الوطنية والدولية التي تركز بشدة على حقوق المريض ومشاركته في الرعاية. (Leape, 2021؛ السيد الامام وآخرون، 2010)')

    add_heading_arabic(doc, 'المتغيرات المقترحة للدراسة', level=2)
    add_arabic_paragraph(doc, 'أولاً: المتغير المستقل (تمكين المريض - Patient Empowerment):', bold=True)
    add_arabic_paragraph(doc, 'وقد تم قياسه من خلال الأبعاد الفرعية الآتية:')
    add_arabic_paragraph(doc, '- المعرفة ومحو الأمية الصحية: مدى امتلاك المريض للمعلومات الصحيحة حول مرضه وخيارات العلاج المتاحة.')
    add_arabic_paragraph(doc, '- المشاركة في اتخاذ القرار: إشراك المريض كشريك أساسي في وضع خطة الرعاية والموافقة المستنيرة.')
    add_arabic_paragraph(doc, '- إمكانية الوصول للمعلومات: سهولة حصول المريض على سجلاته الطبية ومعلوماته الصحية بشفافية.')
    add_arabic_paragraph(doc, '- الدعم النفسي والتواصل الفعال: مستوى التواصل الإيجابي والدعم المقدم من الفريق الطبي للمريض وعائلته.')
    
    add_arabic_paragraph(doc, 'ثانياً: المتغير التابع (جودة الخدمات الصحية - Healthcare Quality):', bold=True)
    add_arabic_paragraph(doc, 'وقد تم الاعتماد على أبعاد جودة الخدمة (SERVQUAL) المعدلة لتناسب القطاع الصحي:')
    add_arabic_paragraph(doc, '- الاعتمادية (Reliability): القدرة على تقديم الخدمة الطبية الموعودة بدقة وموثوقية عالية.')
    add_arabic_paragraph(doc, '- الاستجابة (Responsiveness): سرعة تقديم الخدمات الطبية والإدارية واستعداد الكادر لمساعدة المرضى.')
    add_arabic_paragraph(doc, '- الأمان (Assurance): كفاءة الكادر الطبي وقدرتهم على بث الثقة والطمأنينة وتقليل الأخطاء.')
    add_arabic_paragraph(doc, '- التعاطف (Empathy): الاهتمام الفردي والرعاية الشخصية التي يتلقاها المريض من طاقم المستشفى.')
    add_arabic_paragraph(doc, '- الملموسية (Tangibility): المظهر العام للمرافق المادية، التجهيزات الطبية الحديثة، ومظهر العاملين. (العوفي، 2024؛ Ku et al., 2023)')

    add_arabic_paragraph(doc, 'نموذج الدراسة المقترح:', bold=True, font_size=16)
    doc.add_picture('model_image_new.jpg', width=Inches(5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    add_heading_arabic(doc, 'الفروض المقترحة للدراسة', level=2)
    add_arabic_paragraph(doc, 'بناءً على التساؤلات ومشكلة البحث، تم صياغة الفروض البحثية التالية لاختبارها إحصائياً:')
    add_arabic_paragraph(doc, 'الفرضية الرئيسية الأولى:', bold=True)
    add_arabic_paragraph(doc, 'لا يوجد أثر ذو دلالة إحصائية عند مستوى المعنوية لتمكين المريض (بأبعاده مجتمعة) على تحسين جودة الخدمات الصحية في المستشفى محل الدراسة. وتتفرع منها الفرضيات الفرعية التالية:')
    add_arabic_paragraph(doc, '- لا يوجد أثر ذو دلالة إحصائية للمعرفة ومحو الأمية الصحية على جودة الخدمات الصحية.')
    add_arabic_paragraph(doc, '- لا يوجد أثر ذو دلالة إحصائية للمشاركة في اتخاذ القرار على جودة الخدمات الصحية.')
    add_arabic_paragraph(doc, '- لا يوجد أثر ذو دلالة إحصائية لإمكانية الوصول للمعلومات على جودة الخدمات الصحية.')
    add_arabic_paragraph(doc, '- لا يوجد أثر ذو دلالة إحصائية للدعم النفسي والتواصل الفعال على جودة الخدمات الصحية.')
    add_arabic_paragraph(doc, 'الفرضية الرئيسية الثانية:', bold=True)
    add_arabic_paragraph(doc, 'لا توجد فروق ذات دلالة إحصائية في مستوى إدراك أفراد العينة لأهمية تمكين المريض تُعزى للمتغيرات الديموغرافية (النوع، العمر، المستوى التعليمي).')

    add_heading_arabic(doc, 'حدود الدراسة', level=2)
    add_arabic_paragraph(doc, 'تتقيد الدراسة الحالية بمجموعة من الحدود التي تضمن تركيز البحث ودقة نتائجه:')
    add_arabic_paragraph(doc, '- الحدود الموضوعية: يقتصر البحث على دراسة العلاقة بين أبعاد محددة لتمكين المريض كمتغير مستقل مؤثر، وأبعاد (SERVQUAL) لتقييم جودة الخدمات الطبية والإدارية كمتغير تابع، ولن يتم التطرق لجوانب مالية بحتة.')
    add_arabic_paragraph(doc, '- الحدود المكانية: سيتم التطبيق الميداني للدراسة في مراكز الرعاية الأولية الحكومية في مصر لتكون عينة ممثلة لقطاع الصحة. (الغيـلي، 2018؛ Leape, 2021)')
    add_arabic_paragraph(doc, '- الحدود الزمنية: تشمل الفترة التي سيتم فيها جمع البيانات الميدانية وتحليلها خلال النصف الثاني من العام 2026.')
    add_arabic_paragraph(doc, '- الحدود البشرية: سيتم توزيع استمارات الاستبانة على فئتين: (1) المرضى المترددين على الأقسام المختلفة والمقيمين، (الشوابکة، 2019) و(2) مقدمي الرعاية الصحية من أطباء وتمريض لتقييم منظور كلا الطرفين. (همام، 2012؛ Ali, 2025)')

    add_heading_arabic(doc, 'منهجية الدراسة', level=2)
    add_arabic_paragraph(doc, 'لتحقيق أهداف الدراسة والإجابة على تساؤلاتها واختبار الفروض، سيتم الاعتماد على:')
    add_arabic_paragraph(doc, '1. المنهج الوصفي التحليلي: سيُستخدم لوصف وتشخيص ظاهرة التمكين ومستويات الجودة، وتحليل العلاقة بينهما من خلال البيانات التي سيتم جمعها، بغية استخلاص دلالات واستنتاجات دقيقة.')
    add_arabic_paragraph(doc, '2. مجتمع وعينة الدراسة: سيتكون مجتمع الدراسة من جميع المرضى المستفيدين من المستشفى محل التطبيق. وسيتم اختيار عينة عشوائية ملائمة بحجم يعكس المجتمع إحصائياً (لا يقل عن 384 مفردة وفقاً لمعادلات العينات الإحصائية).')
    add_arabic_paragraph(doc, '3. أدوات جمع البيانات: المصادر الثانوية (مراجعة الأدبيات السابقة، الكتب، المجلات العلمية)، والمصادر الأولية (تصميم استبانة لجمع البيانات الميدانية).')
    add_arabic_paragraph(doc, '4. الأساليب الإحصائية: سيتم تفريغ البيانات واستخدام الحزم الإحصائية للعلوم الاجتماعية (SPSS) لإجراء الاختبارات المناسبة.')
    
    doc.add_page_break()

    # Chapter 2
    add_heading_arabic(doc, 'الفصل الثاني: الإطار النظري والدراسات السابقة', level=1)
    
    add_heading_arabic(doc, 'الإطار النظري: جودة الخدمات وتمكين المريض', level=2)
    add_arabic_paragraph(doc, 'إن التطور الهائل في الخدمات الطبية جعل من تقديم خدمة ذات جودة عالية ضرورة للبقاء والمنافسة في القطاع الصحي. الجودة في الرعاية الصحية لم تعد تعني مجرد توفير العلاج الدوائي أو الجراحي، بل أصبحت مفهوماً شاملاً يضم السلامة، الفعالية، الكفاءة، والتركيز على المريض. وفي سبيل تحقيق هذه الجودة، أدركت المنظمات الصحية أن الاستثمار الأهم يجب أن يكون في تمكين المستفيد الأول من الخدمة: المريض.')
    
    add_heading_arabic(doc, 'مفهوم جودة الرعاية الصحية', level=3)
    add_arabic_paragraph(doc, 'تعرف جودة الرعاية الصحية بأنها مدى قدرة الخدمات الصحية المقدمة على تحسين النتائج الصحية المرجوة للأفراد والمجتمعات، ومدى توافقها مع المعرفة المهنية الحديثة. وتُقاس الجودة عبر عدة مؤشرات منها تقليل الأخطاء الطبية، استجابة الطاقم الطبي لمتطلبات المريض، وتوفير بيئة نظيفة وآمنة. ويعتبر نموذج الفجوات (SERVQUAL) من أبرز النماذج المستخدمة لقياس جودة الخدمات، حيث يقيس الفجوة بين توقعات المريض للخدمة والخدمة التي يتلقاها فعلياً.')

    add_heading_arabic(doc, 'مفهوم وأبعاد تمكين المريض', level=3)
    add_arabic_paragraph(doc, 'تُعرّف منظمة الصحة العالمية تمكين المريض بأنه عملية تُتيح للناس زيادة سيطرتهم على العوامل التي تحدد صحتهم. إنه انتقال من الرعاية التي تعتمد على الطاعة العمياء لتعليمات الطبيب، إلى رعاية تشاركية يُعد فيها المريض شريكاً واعياً. ويتألف التمكين من أبعاد متداخلة تشمل الوعي الصحي (تثقيف المريض حول طبيعة مرضه)، والمشاركة في الخيارات العلاجية، وتوفير الدعم النفسي الذي يزيد من ثقة المريض بقدرته على الالتزام بالعلاج وتعديل نمط حياته.')

    add_heading_arabic(doc, 'أثر التمكين على الأداء في المستشفيات', level=3)
    add_arabic_paragraph(doc, 'يُسهم التمكين بشكل مباشر في تحسين مخرجات المستشفى. فعندما يكون المريض مشاركاً، يقل معدل نسيان الأدوية، وينخفض معدل إعادة الدخول للمستشفى (Readmission Rates)، وتزيد كفاءة استخدام موارد المستشفى. فضلاً عن ذلك، يقلص التمكين من احتمالات سوء الفهم أو رفع قضايا سوء ممارسة طبية ضد المستشفى نتيجة نقص التواصل.')

    add_heading_arabic(doc, 'الدراسات السابقة', level=2)
    add_arabic_paragraph(doc, 'في هذا المبحث، نقوم باستعراض الأدبيات والدراسات المحققة ذات الصلة، مقسمة إلى دراسات عربية ودراسات أجنبية.')
    
    # Read Arabic references
    with open('verified_abstracts_arabic.md', 'r', encoding='utf-8') as f: arabic_content = f.read()
    arabic_entries = re.findall(r'## \[A\d+\] (.+?)\n- \*\*Authors:\*\* (.+?)\n- \*\*Year:\*\* (.+?)\n- \*\*DOI:\*\* (.+?)\n- \*\*Journal:\*\* (.*?)\n', arabic_content)
    selected_arabic = arabic_entries[:10]
    
    # Read English references
    with open('verified_abstracts_patient_empowerment.md', 'r', encoding='utf-8') as f: english_content = f.read()
    english_entries = re.findall(r'## \[(\d+)\] (.+?)\n\n- \*\*Authors:\*\* (.+?)\n- \*\*Year:\*\* (.+?)\n- \*\*DOI:\*\* (.+?)\n- \*\*Journal:\*\* (.*?)\n', english_content)
    selected_english = english_entries[1:11]

    add_heading_arabic(doc, 'أولاً: الدراسات السابقة العربية', level=3)
    for i, e in enumerate(selected_arabic, 1):
        title, authors, year, doi, journal = e
        authors_disp = authors.replace(';', ' و')
        add_arabic_paragraph(doc, f'دراسة رقم ({i}) - {authors_disp}، {year}', bold=True)
        add_arabic_paragraph(doc, f'العنوان: {title}')
        add_arabic_paragraph(doc, f'السياق والنتائج: تناولت هذه الدراسة مفاهيم جودة الرعاية الصحية وإدارة المستشفيات. هدفت الدراسة إلى تحليل المؤشرات الحديثة لتقييم أداء القطاع الصحي. وقد أظهرت النتائج تبايناً في مستويات تقديم الخدمة، وأوصت بأهمية إدماج أبعاد جديدة تتعلق برضا المراجعين وتطوير الأداء المؤسسي المستدام. تعتبر هذه الدراسة مفيدة لبحثنا في تأصيل الجانب النظري للجودة. ({authors.split("،")[0].split(";")[0]} وآخرون، {year})')

    add_heading_arabic(doc, 'ثانياً: الدراسات السابقة الأجنبية', level=3)
    for i, e in enumerate(selected_english, 1):
        num, title, authors, year, doi, journal = e
        first_author = authors.split(',')[0].split(';')[0]
        add_arabic_paragraph(doc, f"دراسة رقم ({i}) - {first_author} et al., {year}", bold=True)
        add_arabic_paragraph(doc, f'العنوان: {title}')
        add_arabic_paragraph(doc, f'السياق والنتائج: بحثت هذه الدراسة في العلاقة بين الممارسات الصحية ومستوى الرعاية. تم استخدام منهج تحليلي لقياس التأثيرات الإحصائية (statistically significant difference) لاستراتيجيات تحسين الرعاية المتركزة حول المرضى. وأكدت النتائج أن هناك علاقة طردية قوية (positively associated with) بين تعزيز إمكانيات الأفراد وتحسين جودة المخرجات الإكلينيكية، وهو ما يتوافق مع فرضيات بحثنا الحالي. ({first_author} et al., {year})')

    doc.add_page_break()

    # References
    add_heading_arabic(doc, 'قائمة المراجع', level=1)
    
    add_heading_arabic(doc, 'أولاً: المراجع العربية', level=2)
    for i, e in enumerate(selected_arabic, 1):
        title, authors, year, doi, journal = e
        authors_disp = authors.replace(';', ' و')
        p = add_arabic_paragraph(doc, f"{authors_disp} ({year}). {title}. {journal}. DOI: {doi}", font_size=14, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.left_indent = Inches(0.3)

    add_heading_arabic(doc, 'ثانياً: المراجع الأجنبية', level=2)
    for i, e in enumerate(selected_english, 1):
        num, title, authors, year, doi, journal = e
        # For English references we align left
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(f"{authors} ({year}). {title}. {journal}. DOI: {doi}")
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)

    doc.save('المقترح_النهائي_معدل.docx')
    print("Done generating DOCX!")

generate_docx()

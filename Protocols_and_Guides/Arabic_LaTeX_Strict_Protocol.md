# بروتوكول الصرامة للأبحاث العربية وLaTeX

# 🚨 البند رقم 0 (صفر) - التزام استراتيجي إلزامي 🚨
> [!CAUTION]
> **قاعدة البقاء أو الموت الأكاديمي:**
> 1. يُمنع منعاً باتاً تحت أي ظرف البدء في كتابة استشهادات أو دراسات سابقة قبل استخراج (Fetch) ملخصات البحوث (Abstracts) وقراءتها أصلًا. 
> 2. يُحظر تماماً افتراض نتائج الدراسات من العنوان (كافتراض إيجابية العلاقة). يجب قراءة قسم النتائج ونقلها بدقة (حتى لو كانت سلبية أو غير دالة). أي تأليف في النتائج هو خيانة للأمانة العلمية!
> 3. يجب قراءة البروتوكولات وتجنب تعارض الاستشهادات تماماً.
> 4. **التصرف عند غياب الملخص:** إذا لم يتوفر الملخص للورقة، يجب استخدام صياغة وصفية محايدة (Neutral Descriptive Phrasing) مثل "اختبرت الدراسة العلاقة بين..." ولا يُسمح بكتابة أي نتائج أو الخروج بمخرجات (تأثير موجب/دال) إطلاقاً.
> 5. **ملف الملخصات الموثقة (Verified Abstracts MD):** يجب إنشاء ملف `verified_abstracts_[اسم_المشروع].md` يحوي جميع الملخصات المسحوبة بتنسيق (عنوان، مؤلفون، سنة، DOI، ملخص). لا يُسمح بذكر نتائج أي دراسة غير مسجلة في هذا الملف.
> 6. **السحب الآلي عبر Crossref API:** لكل بحث جديد، نفذ سكريبت بايثون يسحب الملخصات مع فلتر `has-abstract:true`:
> ```python
> import urllib.request, json, urllib.parse
> url = f"https://api.crossref.org/works?query={urllib.parse.quote('TOPIC')}&select=DOI,title,abstract,author,published&rows=15&filter=has-abstract:true,from-pub-date:2020-01-01"
> req = urllib.request.Request(url, headers={'User-Agent': 'mailto:researcher@university.edu'})
> data = json.loads(urllib.request.urlopen(req, timeout=15).read().decode('utf-8'))
> # تنظيف JATS tags وحفظ في verified_abstracts_*.md
> ```
> **نفذ هذا المعيار قبل أي شيء.**

بناءً على التحديات والمشاكل التقنية التي ظهرت أثناء إعداد الأبحاث العربية (مثل الأبحاث النحوية والدينية اللي تعتمد على نصوص قرآنية ومراجع عربية حديثة تقنية)، تم وضع هذا البروتوكول الصارم لمنع تكرار أي أخطاء في تنسيق الاتجاهات (RTL/LTR) أو انهيار ذاكرة الترجمة التجميعية الخاصة ببيئة TeX. يجب الالتزام بهذا البروتوكول في أي بحث عربي مستقبلاً.

---

## 1. قواعد معالجة الآيات القرآنية والنصوص العربية القديمة (RTL Text Handling)
- **ممنوع منعاً باتاً** استخدام أمر `\LR{}` أو المحاذاة الإنجليزية لعزل الآيات القرآنية أو الأقواس العربية من نوع `﴿ ﴾`.
- **السبب:** استخدام `\LR{}` يعكس اتجاه النص ويفرضه من اليسار لليمين، مما يؤدي إلى تقطيع الحروف العربية وطباعتها مقلوبة في الـ PDF (مثلما حدث في آيات سورة يونس).
- **الإجراء الصحيح:** الآيات القرآنية والأقواس الخاصة بها تُترك في بيئتها العربية الافتراضية للـ Polyglossia بدون أي أوامر عزللاتينية.

## 2. قواعد تجميع المراجع النحويةالعربية (Arabic Bibliographies)
- **عدم حشر الهوامش التفاعلية الكثيفة (hyperfootnotes):** عند استخدام نظام `biblatex` مع `verbose-ibid` باللغة المزدوجة في حزمة `bidi`، فإن توليد روابط تشعبية لكل هامش يُدخل نظام `XeLaTeX` في حلقة لا نهائية (Infinite Loop) تؤدي إلى عطل معروف بـ `TeX capacity exceeded`.
- **الإجراء الصحيح:** يجب تعطيل الروابط الداخلية للهوامش باستخدام الأمر الآتي في الـ Preamble:
  ```latex
  \usepackage[hyperfootnotes=false]{hyperref}
  ```

## 3. تعريف خطوط الـ Polyglossia الصارمة (Monospace Fallback)
- **حظر انهيار الأكواد والمقاطع الإنجليزية في الروابط:** حين يقوم الـ Biber بإدراج ملفات المراجع الأكاديمية (التي تحتوي روابط حقيقية URLs أو معرّفات DOI)، سيحاول `polyglossia` استخدام خط Monospace عربي. إذا لم يكن معرفاً، ستفشل الترجمة وتتوقف.
- **الإجراء الصحيح:** يجب تعريف الخط الإلزامي في ديباجة الملف:
  ```latex
  \newfontfamily\arabicfonttt{Traditional Arabic} % أو أي خط عربي أساسي
  ```

## 4. إدراج الألوان والجداول (Tables & Colors)
- **حظر التصادم في الجداول:** إضافة تظليل ملون للجداول الممتدة باستخدام مقبس `\rowcolor` دون تعريف واضح لحزمة الجداول سيكسر بناء الجدول ويقطع التجميع عند السطر.
- **الإجراء الصحيح:** إذا لزم الأمر، يجب إدراج حزمة التلوين الجدولية كالتالي حصراً قبل تعريف الـ longtable:
  ```latex
  \usepackage[table]{xcolor}
  ```
  أو الاستغناء عن تلوين الصفوف والاعتماد على `\usepackage{booktabs}` للخطوط الفاصلة الاحترافية.

## 5. قواعد تنظيف الذاكرة الميتة (Zombie Cache Cleaning)
- في حال حدوث أي خطأ أدى لتوقف عملية الترجمة (Compile Error) في اللاتكس، فإن ملف الـ `.aux` يُصبح معطوباً، وإعادة المحاولة ستفشل دائماً بظهور خطأ `Undefined control sequence \abx@...`.
- **الإجراء الصحيح:** لا تقم بإعادة التجميع قبل الآتي:
  1. قتل كافة العمليات الوهمية الخلفية للمترجم: `taskkill /F /IM xelatex.exe /T`
  2. مسح ملفات الكاش يدوياً بالكامل: `*.aux, *.bbl, *.bcf, *.blg, *.out, *.toc` للتأكد من الترجمة النظيفة `Clean Compile`.

## 6. قاعدة جلب المراجع (Fetch Protocol)
- يُطبق مبدأ "عالمية البروتوكول". الأبحاث باللغة العربية يجب أن تُدعم بمراجع مُستخرجة عبر قواعد البيانات المعترف بها كـ Crossref، وذلك للحفاظ على موثوقية الأبحاث النحوية أو الشرعية في مجتمعات اللسانيات الحاسوبية. لا تستخدم أرقام وهمية أو مراجع من التخيل أبداً.

## 7. قاعدة حظر كتابة اسم المجلة كمؤلف (Author Field Integrity)
- **ممنوع منعاً باتاً** كتابة اسم المجلة أو الناشر أو الجامعة في حقل `author` بملف `.bib`. هذا الخطأ يتسبب في ظهور الاستشهاد داخل النص بصورة مشوهة مثل: `(والتعليم 2023)` أو `(Research and Protection 2014)` بدلاً من اسم الباحث الحقيقي.
- **السبب:** عند جلب المراجع من Crossref API أو Web Search، قد لا يتوفر اسم المؤلف مباشرة في نتائج البحث، فيقوم الوكيل بوضع اسم المجلة كبديل مؤقت — وهذا خطأ أكاديمي جسيم.
- **الإجراء الصحيح — خطوتان إلزاميتان:**
  1. **قبل إدخال أي مرجع في `.bib`:** يجب البحث عن اسم المؤلف الحقيقي عبر DOI أو عنوان الورقة على Google Scholar أو الموقع الرسمي للمجلة.
  2. **بعد إنشاء ملف `.bib` وقبل التجميع:** يجب مراجعة كل حقل `author` يدوياً والتأكد أنه يحتوي على اسم شخص حقيقي (مثل: `الحربي, غالية` أو `Lee, Seung Koo`) وليس اسم مجلة أو مؤسسة.
- **علامات التحذير التي تدل على وجود المشكلة:** إذا ظهر في حقل المؤلف أي من الآتي فهو خاطئ حتماً:
  - `{Journal of ...}`
  - `{مجلة ...}`
  - `{جامعة ...}`
  - `{{Asia-Pacific ...}}`
  - أي اسم يبدأ بـ "The" أو ينتهي بـ "Research" أو "Education"

## 8. بنك المعرفة المصري كمصدر أساسي للمراجع العربية (EKB — Egyptian Knowledge Bank)

### الاكتشاف
بنك المعرفة المصري هو أكبر مستودع رقمي للأبحاث العربية المحكمة، ويقوم بتسجيل DOI حقيقي لكل ورقة بحثية منشورة في المجلات العلمية المصرية والعربية. جميع هذه الـ DOIs تبدأ ببادئة **`10.21608`**.

### أهمية هذا المصدر
- يحل مشكلة تاريخية: المراجع العربية كانت بدون DOI → الآن أصبح لها DOI حقيقي قابل للتحقق.
- مفهرس بالكامل على **Crossref** → يمكن الاستعلام عنه مجاناً عبر الـ API.
- يغطي تخصصات: التربية، اللغة العربية، العلوم الشرعية، الطب، الهندسة، وغيرها.

### أمثلة على المجلات المفهرسة (DOI prefix: `10.21608`)
| المجلة | رمز المجلة في DOI |
|---|---|
| المجلة المصرية للتربية العلمية | `10.21608/MKTM` |
| مجلة جامعة الفيوم للعلوم التربوية | `10.21608/JFUST` |
| المجلة الدولية للتربية المقارنة والتعليم | `10.21608/IJCTE` |
| مجلة المعرفة التربوية | `10.21608/MKMGT` |
| مجلة كلية التربية بجامعة عين شمس | `10.21608/JFEAS` |

### طريقة الاستعلام عبر Crossref API (مجاني — بدون مفتاح)

**1. البحث بكلمات مفتاحية (عربية أو إنجليزية):**
```
GET https://api.crossref.org/works?query=NGSS+science+education+elementary&rows=10&sort=relevance&filter=from-pub-date:2018-01-01
```

**2. البحث ببادئة DOI المصرية تحديداً:**
```
GET https://api.crossref.org/works?query=معايير+العلوم+الجيل+القادم&filter=prefix:10.21608&rows=10
```

**3. التحقق من DOI محدد:**
```
GET https://api.crossref.org/works/10.21608/MKTM.2018.113744
```

**4. استخراج بيانات المؤلف والمجلة:**
```
GET https://api.crossref.org/works?query=...&select=DOI,title,author,published-print,container-title
```

### سكريبت Python جاهز للاستعلام
```python
import urllib.request, urllib.parse, json

def search_ekb(query, rows=10):
    """بحث في بنك المعرفة المصري عبر Crossref API"""
    url = (
        f"https://api.crossref.org/works?"
        f"query={urllib.parse.quote(query)}"
        f"&filter=prefix:10.21608"
        f"&rows={rows}&sort=relevance"
        f"&select=DOI,title,author,published-print,container-title"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "AcademicBot/1.0"})
    resp = urllib.request.urlopen(req, timeout=20)
    data = json.loads(resp.read().decode("utf-8"))
    
    for item in data["message"]["items"]:
        doi = item.get("DOI", "")
        title = item.get("title", [""])[0]
        authors = item.get("author", [])
        author_names = [f"{a.get('family','')} {a.get('given','')}" for a in authors]
        year_parts = item.get("published-print", {}).get("date-parts", [[None]])
        year = year_parts[0][0] if year_parts[0] else "N/A"
        journal = item.get("container-title", [""])[0]
        
        print(f"[{year}] {title}")
        print(f"  Authors: {', '.join(author_names)}")
        print(f"  Journal: {journal}")
        print(f"  DOI: https://doi.org/{doi}\n")

# مثال استخدام:
search_ekb("وحدة مقترحة تدريس العلوم المرحلة الابتدائية")
```

### القاعدة الذهبية
**لكل بحث عربي:** ابدأ بالاستعلام من بنك المعرفة المصري (`prefix:10.21608`) للحصول على مراجع عربية محققة بـ DOI، ثم أكمل بالمراجع الأجنبية من Crossref العام أو PubMed/ERIC حسب التخصص.

---
**تحديث:** تم دمج وتحديث هذا التوثيق ليكون مسار العمل القياسي لكافة المخرجات النصية المكتوبة بلغة اليمين-إلى-اليسار (RTL). آخر تحديث: أبريل 2026 — إضافة بند بنك المعرفة المصري وبند حظر اسم المجلة كمؤلف.


## Critical XeLaTeX Bidi & TikZ Layout Corruption Fix
**Problem:** When compiling Arabic RTL documents using polyglossia and idi, adding a 	ikzpicture often completely destroys the layout of all subsequent pages (slanted text, text pushed off margins, half-page empty).
**Root Causes & Solutions:**
1. **Package Loading Order (CRITICAL):** polyglossia (which loads idi) MUST be the absolute LAST package loaded in the preamble. If 	ikz, xcolor, graphicx, or loat are loaded after polyglossia, their internal macros overwrite idi's RTL-aware patches, causing total layout failure. **Rule:** ALWAYS load \usepackage{tikz}, graphicx, etc., BEFORE \usepackage{polyglossia}.
2. **TikZ RTL Leakage (The Mbox Trick):** Even with correct package ordering, PGF/TikZ uses internal LTR matrices that can leak into the outer vertical list and confuse the idi directionality state. **Rule:** ALWAYS wrap \begin{tikzpicture} ... \end{tikzpicture} inside an \mbox{} (e.g., \mbox{\begin{tikzpicture}...\end{tikzpicture}}). This creates an isolated box that prevents PGF's directionality state from corrupting the rest of the document's margins.
3. **English Macros with Arabic Text:** Never wrap Arabic text inside \LR{} (e.g. \LR{عادل عبد العال}). \LR{} forces Left-to-Right typesetting, which causes Arabic to render backwards, slanted, and pushed out of margins. Only use \LR{} for actual English/Latin text.




# =====================================================================
# UPDATE (May 2026): CRITICAL BUG FIXES FOR LATEX AND WORD CONVERSION
# =====================================================================

## 1. Word Document Conversion (Python-docx vs Pandoc)
- **NEVER USE PANDOC** for LaTeX to Word conversion when the document is in Arabic. It breaks TOC, headings, and RTL footnotes.
- **SOLUTION**: Always use the custom python-docx script. 
- **CRITICAL HEADING EXTRACTION BUG**: Do not regex-replace LaTeX tags like \section*{...} without extracting the inner text first!

## 2. Bibliography and Citation Syntax (Biber)
- **THE <empty citation> BUG**: If a citation is empty, check for commas in the author field in .bib (e.g., uthor = {A, B}). **BibTeX REQUIRES nd as the separator** (e.g. uthor = {A and B}). Commas cause Biber to skip the entry entirely!

## 3. English Phrases and Parentheses in Arabic LaTeX (Polyglossia)
- **THE REVERSED PARENTHESES BUG**: Using \LR{...} to wrap English text in an Arabic paragraph causes Polyglossia to flip the parentheses (e.g., )Smith, 2025().
- **SOLUTION**: **ALWAYS USE \textenglish{...}** instead of \LR{...} for all English citations, acronyms, and phrases.


## 9. حظر tcolorbox لتجنب انهيار الصفحة وتسريب الاتجاهات (RTL Leakage)
- **المشكلة (الكلام مترحل والصفحات فاضية):** استخدام حزمة 	colorbox في بيئة idi العربية (خصوصاً مع خيار reakable) يؤدي إلى تدمير الهوامش، دفع الجداول لأقصى اليسار، وترحيل القوائم النقطية (ظهور الترقيم معكوساً .1 واختفاء النص). السبب أن 	colorbox مبني على TikZ الذي يحسب الإحداثيات حصراً بنظام LTR، مما يسبب تعارضاً قاتلاً في روتين إخراج الصفحات (Output Routine) ويؤدي لخطأ \endL or \endR problem.
- **الإجراء الصحيح الجذري:** يُمنع استخدام 	colorbox للأبحاث العربية. البديل الآمن والمدعوم محلياً من idi هو استخدام حزمة **mdframed**:
  `latex
  \usepackage[framemethod=default]{mdframed}
  
  \mdfdefinestyle{researchstyle}{
    linecolor=primary, backgroundcolor=lightbg, linewidth=1pt,
    frametitlerule=true, frametitlebackgroundcolor=primary,
    frametitlefont=\bfseries\color{white}, roundcorner=3pt
  }
  
  \newenvironment{researchbox}[1][]
    {\begin{mdframed}[style=researchstyle, #1]}
    {\end{mdframed}}
  `
  يتم تمرير العناوين بخاصية rametitle وليس 	itle.

## 10. الجداول وانزياحها خارج الصفحة
- **المشكلة:** جداول 	abularx مع العرض \textwidth قد تنزاح بالكامل للهامش الأيسر خارج الصفحة في بيئات idi.
- **الإجراء الصحيح:** يتم التخلي عن 	abularx، واستخدام 	abular عادي بأعمدة ثابتة p{cm}، مع توسط الجدول بوضع \centering داخل بيئة 	able.

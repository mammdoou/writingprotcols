# الدستور الأكاديمي الشامل والموحد (Master Protocol)

> **ملاحظة للـ AI:** هذا الملف هو الحاكم والمرجع الأوحد والأخير لكافة مهام العمل الأكاديمية وصياغة اللاتكس والتعامل مع المراجع. يجب قراءته كاملاً قبل البدء في أي مهمة وعدم الحياد عن أي قاعدة برمجية أو أكاديمية مذكورة فيه.



================================================================================
--- بداية المستند: Arabic_LaTeX_Debugging_Protocol.md ---
================================================================================

# بروتوكول حل أخطاء بيئة LaTeX و Bidi للمستندات الأكاديمية العربية
**تاريخ الإصدار:** 8 مايو 2026
**الهدف:** توثيق المشاكل المعقدة التي واجهناها أثناء تنسيق وبناء المحاضرات الأكاديمية العربية (باستخدام XeLaTeX، Polyglossia، ومكتبات Bidi)، ووضع منهجية (Protocol) ثابتة لتجنبها مستقبلاً.

---

## 1. مشكلة انقلاب الأقواس (Bidi Bracket Flipping)
**الوصف:** 
ظهور أقواس الاستشهادات والأقواس المحيطة بالمصطلحات الإنجليزية بشكل مقلوب (مثال: `]Smith, 2020[` بدلاً من `[Smith, 2020]`) أو `)IFRS 3 (`.
**السبب التقني:**
خوارزمية `bidi` تقوم بقلب اتجاه الأقواس تلقائياً في الفقرات ذات الاتجاه من اليمين لليسار (RTL). استخدام الأمر `\LR{}` وحده غير كافٍ لحماية الأقواس إذا كانت ملاصقة لنص عربي أو إذا تم توليدها برمجياً عبر دالة `\cite`.
**البروتوكول / الحل المعتمد:**
* **الانتقال للأقواس الدائرية:** استخدام حزمة `natbib` بخاصية الأقواس الدائرية `[round]` لأنها أكثر استقراراً من الأقواس المربعة `[]`. (يُضاف في الديباجة: `\usepackage[round]{natbib}`).
* **تغليف محكم (Sandboxing):** يجب تغليف أي استشهاد أو مصطلح إنجليزي يحتوي على أقواس باستخدام: `\mbox{\textenglish{...}}`.
  * *مثال صحيح للـ Citation:* `\mbox{\textenglish{\cite{Smith2020}}}`
  * *مثال صحيح للنص:* `\mbox{\textenglish{(Business Combination)}}`
* **إعادة صياغة الأقواس المختلطة (Mixed Parentheses):** تجنب تماماً وضع كلمة إنجليزية ملاصقة لقوس الإغلاق داخل جملة عربية مثل `(القيمة قيد الاستخدام - VIU)`. هذا الفخ يؤدي لقلب القوس الأخير.
  * *الحل:* استبدالها بصياغة تتجنب القوس الخارجي، مثل: `القيمة قيد الاستخدام \mbox{\textenglish{(VIU)}}`.

---

## 2. مشكلة اختفاء وبتر الفصول (Runaway Argument / Truncated Chapters)
**الوصف:**
اختفاء فصول كاملة من الـ PDF المجمع (مثل الباب الرابع والثامن)، أو ظهورها بشكل مبتور وغير مكتمل.
**السبب التقني:**
فقدان قوس إغلاق `}` لأحد الأوامر الأساسية في LaTeX (مثل `\textbf{` أو `\section{`). عندما يحدث ذلك، يدخل مترجم XeLaTeX في خطأ `Runaway argument?` ويتوقف تماماً عن معالجة باقي الملف، متجاهلاً كل الكود الذي يليه. (غالباً ما يحدث هذا بسبب استخدام أوامر استبدال نصي Regex عشوائية لحذف وسوم).
**البروتوكول / الحل المعتمد:**
* **منع الـ Regex التدميري:** يُمنع قطعياً استخدام تعبيرات نمطية بسيطة (Simple Regex) لمعالجة أوامر LaTeX المعقدة أو المتداخلة.
* **الفحص البرمجي للأقواس (Brace Validation):** قبل عملية الـ Compile النهائية، يجب استخدام سكريبت بايثون (مثل `autofix_all.py` أو `scan_all_braces.py`) لفحص التوازن بين الأقواس `{ }` الخاصة بأوامر `\chapter`, `\section`, و `\textbf`، وإضافة أي أقواس مغلقة ناقصة أوتوماتيكياً.

---

## 3. مشكلة انهيار الخطوط عند الروابط (Missing Arabicfonttt & Polyglossia Crash)
**الوصف:**
فشل المترجم بشكل كامل وظهور خطأ `Missing character: There is no (U+0000) in font` وتحديداً عند محاولة طباعة روابط الإنترنت URLs.
**السبب التقني:**
عندما تقوم حزمة `hyperref` أو `url` بكتابة رابط داخل بيئة Polyglossia، فإنها تبحث عن خط أحادي المسافة (Monospace) مخصص للغة العربية `arabicfonttt`. إذا لم يكن معرفاً، ينهار المترجم.
**البروتوكول / الحل المعتمد:**
يجب أن تحتوي ديباجة (Preamble) أي ملف LaTeX عربي على التعريفات التالية للخطوط:
```latex
\newfontfamily\arabicfont[Script=Arabic]{Simplified Arabic}
\newfontfamily\arabicfonttt{Simplified Arabic} % حماية من انهيار الروابط
\urlstyle{same} % إجبار الروابط على استخدام الخط الأساسي بدلاً من خط Typewriter
```

---

## 4. مشكلة اختفاء روابط الـ DOI من قائمة المراجع
**الوصف:**
عدم ظهور روابط الـ DOI أو URLs في قائمة المراجع، مما يخالف البروتوكولات الأكاديمية، خاصة عند استخدام تنسيق `apalike`.
**السبب التقني:**
حزمة `apalike` القديمة لا تدعم حقل `url` أو `doi` بشكل أصلي (Native).
**البروتوكول / الحل المعتمد:**
أثناء توليد ملف الـ `.bib` (برمجياً عبر بايثون أو يدوياً)، يجب وضع رابط الـ DOI داخل حقل الملاحظة `note` مع استخدام أمر `\url{}`.
* *مثال:* `note = {\url{https://doi.org/10.1016/j.acc.2023.01}}`

---

## 5. مشكلة الصفحات البيضاء الفارغة (Blank Pages)
**الوصف:**
ظهور صفحات بيضاء فارغة لا مبرر لها بين الفهرس وبداية المحتوى.
**السبب التقني:**
استخدام أمر `\newpage` يدوياً بعد أمر `\tableofcontents` في بيئة تدعم الفصول `book` أو `report`. أوامر `\chapter` تقوم بإنشاء صفحة جديدة (Page Break) تلقائياً، وبالتالي فإن وجود `\newpage` قبلها يخلق صفحة بيضاء زائدة.
**البروتوكول / الحل المعتمد:**
حذف أي أوامر `\newpage` تسبق أوامر `\chapter` مباشرة. الاعتماد الكلي على التنظيم التلقائي للفصول في LaTeX. 

---

## 6. مشكلة ظهور أكواد LaTeX في ملف Word (DOCX LaTeX Residue)
**الوصف:**
ظهور أكواد LaTeX خام مثل `\mbox{\textenglish{(Business Combinations)}}` في عناوين وفقرات ملف الـ Word المولّد بدلاً من النص النظيف.
**السبب التقني:**
ترتيب عمليات التنظيف خاطئ في سكربت بايثون. استخدام `.replace('}', '')` **قبل** تشغيل الـ Regex يدمر بنية الأقواس المتداخلة، فيصبح الـ Regex عاجزاً عن مطابقة أي شيء ويبقى الكود الخام كما هو.
**البروتوكول / الحل المعتمد:**
* **قاعدة ذهبية: Regex أولاً، ثم حذف الأقواس.** يجب دائماً تنفيذ تعبيرات الـ Regex التي تستخرج المحتوى من داخل الأقواس (مثل `\mbox{...}` و `\LR{...}` و `\textbf{...}`) **قبل** حذف الأقواس المتبقية بـ `.replace('}', '')`.
* **استخدام دالة `clean_latex()` مركزية:** بدلاً من تكرار أوامر التنظيف في أماكن متفرقة، يجب إنشاء دالة واحدة `clean_latex(text)` تنفذ كل خطوات التنظيف بالترتيب الصحيح.
* **استخدام `extract_title()` للعناوين:** لاستخراج عناوين الفصول من أوامر `\chapter{...}` و `\section{...}`، يجب استخدام دالة تعد الأقواس المتداخلة (Brace Counting) لاستخراج المحتوى بدقة، ثم تمريره لدالة التنظيف.
* **تحديد عدد التكرارات:** عند استخدام حلقات لتنظيف أنماط متداخلة، يجب تحديد عدد أقصى للتكرارات (مثل 5) مع فحص تغيّر النص لمنع الحلقات اللانهائية.
* **إضافة قائمة المراجع:** يجب قراءة ملف `.bbl` المُنتج من BibTeX واستخراج المراجع المنسقة وإضافتها كقسم منفصل في نهاية ملف الـ Word.

---

## 7. مشكلة انعكاس المحاذاة في Word RTL (Bidi Alignment Inversion)
**الوصف:**
العناوين الفرعية تظهر على الجانب الأيسر من الصفحة بدلاً من الأيمن، رغم تعيين المحاذاة على `RIGHT`.
**السبب التقني:**
عند تفعيل اتجاه الفقرة من اليمين لليسار (`bidi=1`) في python-docx، يتم **عكس** معنى المحاذاة في Word:
* `WD_ALIGN_PARAGRAPH.RIGHT` + `bidi=1` = النص يظهر على **اليسار** (خطأ!)
* `WD_ALIGN_PARAGRAPH.LEFT` + `bidi=1` = النص يظهر على **اليمين** (صحيح!)
* `WD_ALIGN_PARAGRAPH.CENTER` = يبقى في الوسط (لا يتأثر)
* `WD_ALIGN_PARAGRAPH.JUSTIFY` = يبقى ممتداً (لا يتأثر)
**البروتوكول / الحل المعتمد:**
في أي ملف Word عربي RTL يستخدم `bidi=1`:
* لمحاذاة اليمين (البداية في العربية): استخدم `WD_ALIGN_PARAGRAPH.LEFT`
* لمحاذاة اليسار (النهاية في العربية): استخدم `WD_ALIGN_PARAGRAPH.RIGHT`
* للتوسيط: استخدم `WD_ALIGN_PARAGRAPH.CENTER`
* للضبط: استخدم `WD_ALIGN_PARAGRAPH.JUSTIFY`

---
**تم إيداع هذا البروتوكول في الذاكرة الدائمة لضمان عدم تكرار هذه التحديات في المشاريع الأكاديمية المستقبلية.**


--- نهاية المستند: Arabic_LaTeX_Debugging_Protocol.md ---



================================================================================
--- بداية المستند: Arabic_LaTeX_Packages_Report.md ---
================================================================================

# تقرير شامل عن حزم (Packages) الـ LaTeX لدعم اللغة العربية

لقد تم إعداد قالب الـ LaTeX (الذي استخدمناه في هذا المشروع) باحترافية ليعمل كبيئة نشر أكاديمية متكاملة تدعم العربية (RTL) بسلاسة. السر وراء عدم تشوه الحروف عند تحويل الـ PDF لـ Word هو الاعتماد على محرك **XeLaTeX** والحزم المعيارية الحديثة بدلاً من حزم الرسم القديمة (مثل ArabTeX).

فيما يلي تقرير مفصل بكل حزمة تم استخدامها ووظيفتها في بناء المستند:

## 1. حزم إدارة اللغات والخطوط 🔤

*   **`polyglossia`**:
    *   **الوظيفة:** الحزمة الأساسية والأحدث لإدارة اللغات في `XeLaTeX`.
    *   **السبب:** هي المسؤولة عن جعل المستند يقرأ اللغة العربية بشكلها الطبيعي (Unicode) من اليمين لليسار، وبفضلها تخرج الكلمات كـ "نصوص حقيقية" وليست مجرد أشكال هندسية، وهو ما يضمن النسخ السليم والتحويل الممتاز إلى برامج مثل Word. استخدمنا معها الخيار `[numerals=maghrib]` لعرض الأرقام (1، 2، 3) المطلوبة.
*   **`fontspec` (مدمجة خفية)**:
    *   **الوظيفة:** استدعاء خطوط نظام التشغيل مباشرة.
    *   **السبب:** تقوم بجلب خط `Traditional Arabic` أو أي خط مثبت على نظام Windows/Mac/Linux فوراً دون الحاجة لتثبيت مكتبات خطوط معقدة خاصة بـ TeX.

## 2. حزم هيكلة الصفحة والتنسيق العام 📄

*   **`geometry`**:
    *   **الوظيفة:** ضبط هوامش الصفحات.
    *   **السبب:** تمكيننا من تحديد هامش (2.5 سم) من كل اتجاه (Top, Bottom, Left, Right) لضمان توافق الأبعاد مع معايير الطباعة الأكاديمية وصيغة (A4).
*   **`setspace`**:
    *   **الوظيفة:** التحكم في المسافات الأفقية بين السطور (Line spacing).
    *   **السبب:** الخطوط العربية تحتوي على تشكيل وتداخل رأسي مكثف. استخدام مسافة `\onehalfspacing` (مسافة ونصف) يتيح للعين القراءة براحة دون تداخل الحروف بين السطور (تحديداً حروف مثل الخاء أو الياء مع الكسرة).
*   **`enumitem`**:
    *   **الوظيفة:** تخصيص بيئة القوائم (النقطية والرقمية).
    *   **السبب:** تستخدم لإزالة المسافات البيضاء الزائدة بين العناصر المتعاقبة في القوائم باستخدام ميزة `[nosep]`، مما يعطي المستند طابعاً متماسكاً.

## 3. حزم الجداول وهيكلة البيانات 📊

*   **`longtable`**:
    *   **الوظيفة:** إنشاء جداول ذات صفحات متعددة.
    *   **السبب:** جدول "سجل الأفكار التلقائية" ممتد وطويل؛ هذه الحزمة تقطع الجدول بذكاء في نهاية الصفحة وتُكمل رأس الجدول (Header) في الصفحة التالية آلياً.
*   **`tabularx` و `array`**:
    *   **الوظيفة:** إدارة الجداول المرنة.
    *   **السبب:** تمدد الجدول ليملأ عرض الصفحة بالكامل (`\textwidth`) مع توفير عمود من النوع الخطي (Paragraph mode `p{}`) حتى تلتف النصوص الطويلة المترجمة داخله وتأخذ الشكل الطباعي المضبوط دون الخروج عن حواف الصفحة.
*   **`booktabs`**:
    *   **الوظيفة:** توفير سُمك خطوط احترافي.
    *   **السبب:** تُضفي مظهراً أكثر نظافة للجداول عن طريق أوامر مثل `\toprule` و `\midrule` بدون الخطوط العمودية المشتتة للانتباه.

## 4. المربعات، الألوان، وصناديق الحوار 🎨

*   **`xcolor`**:
    *   **الوظيفة:** إدارة أنظمة الألوان (`RGB`, `CMYK`, `HEX`).
    *   **السبب:** تم تعريف ألوان تخدم سيكولوجية القراءة (مثل الأزرق الاحترافي للنصائح السريرية `0, 102, 153` والخلفيات الرمادية الساطعة لإراحة العين).
*   **`tcolorbox`**:
    *   **الوظيفة:** بناء صناديق بيانية ذكية وقوية.
    *   **السبب:** هي أفضل وأحدث حزمة لإنشاء صناديق الحوار الملونة. استُخدمت لعزل (التفريغات الحوارية/Dialogue) بين المعالج والعميل عن النص الأساسي لتسهيل التصفح السريع. توفر خاصية الـ `breakable` التي تقطع الصندوق تلقائياً بين الصفحات.

## 5. الحزم التنظيمية الأخرى 🔗

*   **`hyperref`**:
    *   **الوظيفة:** إنشاء روابط تشعبية وإشارات مرجعية (Bookmarks) وإضافة البيانات الوصفية (Metadata).
    *   **السبب:** مهمة جداً ليكون (الفهرس) تفاعلياً؛ بضغطة واحدة تنتقل للقسم المطلوب. كما تقوم بتضمين اسم التقرير واسم المستخدم ضمن خصائص ملف الـ PDF.
*   **`graphicx` و `float`**:
    *   **الوظيفة:** التعامل مع الصور والجرافيك وتحديد مواضعها بدقة (باستخدام محددات `[H]` أو `[htbp]`).

---

**ملاحظة ختامية:**
استخدام هذا المزيج المتناغم من الحزم يصنع **فارقاً ضخماً** بين الـ LaTeX الذي يخرج مستنداً نصياً حقيقياً يمكن نسخه وتظليله والبحث فيه، وبين الـ LaTeX الذي يُصدّر نصوصاً مكسورة أو معطوبة، ولذلك كان تحويل ملفاتنا إلى وورد سلساً وناجحاً جداً!


--- نهاية المستند: Arabic_LaTeX_Packages_Report.md ---



================================================================================
--- بداية المستند: Arabic_LaTeX_Strict_Protocol.md ---
================================================================================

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


--- نهاية المستند: Arabic_LaTeX_Strict_Protocol.md ---



================================================================================
--- بداية المستند: Arabic_LaTeX_tcolorbox_bug_protocol.md ---
================================================================================

# بروتوكول حل مشكلة إطارات النصوص (Boxes) في ملفات LaTeX العربية

## وصف المشكلة (The Bug)
عند استخدام حزمة `tcolorbox` لإنشاء مربعات نصوص ملونة (مثل صناديق الأمثلة أو الملاحظات) في مستندات LaTeX التي تستخدم `XeLaTeX` مع حزمة `polyglossia` للغة العربية (نمط RTL)، تظهر مشكلتان رئيسيتان:
1. **اختفاء النص أسفل الصفحة:** إذا تجاوز النص حجم الصفحة المتبقي ولم يكن الصندوق يدعم الانقسام، يختفي النص ولا يظهر في الصفحة التالية.
2. **انزياح الإطار خارج الهوامش (Margin Bleeding):** وهو الأخطر، حيث يتم حساب إحداثيات الصندوق بناءً على اتجاه LTR، مما يؤدي إلى انزياح الصندوق بالكامل نحو اليسار، وخروجه عن نطاق الصفحة (Bleeding off the left edge)، بينما يظهر النص بداخله محاذياً لأقصى اليسار بشكل خاطئ ومقصوص.

## الحل الجذري المعتمد (The Definitive Solution)

### 1. استبدال `tcolorbox` بحزمة `mdframed`
حزمة `mdframed` متوافقة بشكل كامل وطبيعي (Natively Compatible) مع بيئة `bidi` واتجاه RTL في XeLaTeX، ولا تعاني من مشاكل حساب الإحداثيات التي تعاني منها `tcolorbox`.

**خطوات التطبيق:**

**أولاً: في الديباجة (Preamble):**
حذف استدعاء `tcolorbox` واستدعاء `mdframed` بدلاً منه:
```latex
% قم بحذف هذا السطر:
% \usepackage[breakable, skins]{tcolorbox}

% واستخدم هذا السطر:
\usepackage{mdframed}
```

**ثانياً: تعريف البيئة المخصصة (Custom Environment):**
يتم إعداد المربع وتلوينه باستخدام `\mdfsetup` أو مباشرة داخل إعدادات البيئة:
```latex
\newenvironment{examplebox}[1][مثال عملي]%
  {\begin{mdframed}[
      linecolor=primary, 
      linewidth=1pt, 
      backgroundcolor=bglight, 
      frametitle={#1}, 
      frametitlebackgroundcolor=primary!20, 
      frametitlefont=\bfseries
  ]}%
  {\end{mdframed}}
```

**ثالثاً: كيفية الاستخدام داخل النص:**
لا يختلف الاستخدام عن السابق، ويعمل بانقسام تلقائي سليم بين الصفحات (Breakable by default) وبمحاذاة RTL مثالية:
```latex
\begin{examplebox}[عنوان الملاحظة]
النص العربي هنا سيظهر منسقاً بشكل سليم داخل الحدود وبدون أي انزياح لليسار.
\begin{itemize}
    \item النقطة الأولى
    \item النقطة الثانية
\end{itemize}
\end{examplebox}
```

## الخلاصة والتوصية الصارمة
**يُمنع استخدام `tcolorbox` في أي مستند أكاديمي عربي بالكامل يُترجم عبر XeLaTeX** لتجنب تشوه ملف الـ PDF النهائي. يجب دائماً الاعتماد على `mdframed` كبديل آمن، مدعوم، ومتوافق تماماً مع `polyglossia` و `bidi`.

## أعراض إضافية خطيرة: خيار breakable
في حال استخدام خيار reakable مع 	colorbox في بيئة idi، يحدث عطل في روتين الإخراج (Output Routine) وينتج عنه خطأ \endL or \endR problem في اللوج. هذا الخطأ يتسبب في:
1. إخفاء النصوص التي تلي المربع تماماً وجعل الصفحة تبدو فارغة.
2. ترحيل وتشويه القوائم (مثل enumerate و itemize) التي تأتي بعد المربع، حيث تنزاح خارج الصفحة وتظهر أرقامها معكوسة (مثلاً .1 بدلاً من 1.) مع اختفاء النص المقابل لها.

لذلك، يجب الانتقال فوراً إلى mdframed كبديل آمن.


--- نهاية المستند: Arabic_LaTeX_tcolorbox_bug_protocol.md ---



================================================================================
--- بداية المستند: Arabic_Word_Conversion_Protocol.md ---
================================================================================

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


--- نهاية المستند: Arabic_Word_Conversion_Protocol.md ---



================================================================================
--- بداية المستند: Protocol_Literature_Review.md ---
================================================================================

# البروتوكول الخاص LITRATURE REVIEW (بروتوكول مراجعة الدراسات السابقة)

تم إعداد هذا البروتوكول بناءً على التوجيهات الأكاديمية الدقيقة والتعديلات المتفق عليها اليوم في هذه المحادثة لتأسيس وكتابة فصل الدراسات السابقة (Literature Review) لرسالة الماجستير في الإحصاء الرياضي بجامعة الفيوم.

---

## 1. القواعد المنهجية لتأسيس وصياغة المراجعة (Methodological Rules)

### أ. الصدق العلمي المطلق وعدم الكذب (Scientific Truthfulness & Honesty)
* **القاعدة:** يجب أن يكون كل كلام منسوب إلى باحث أو دراسة قد قيل بالفعل بواسطة صاحبها ومستخلصاً مباشرة من ملخص البحث الخاص به (Abstract).
* **الإجراء:** يُمنع تماماً تأليف أو اختراع نتائج علمية أو فرضيات أو نسب رياضيات خاطئة للعلماء. الصدق العلمي والأمانة في النقل هما الأساس.

### ب. إعادة الصياغة الاحترافية (Professional Paraphrasing)
* **القاعدة:** تُمنع المحاكاة الحرفية (Verbatim Copying) لملخصات الأبحاث لتجنب كشف الانتحال العلمي (Plagiarism / Turnitin)، ولكن يُشترط إجراء إعادة صياغة بسيطة ومحكمة تحافظ على المعنى العلمي بدقة.
* **الإجراء:** تحويل الجمل من صيغة المتحدث الجمع/المضارع التي يكتب بها الباحثون ملخصاتهم (مثل: "we introduce", "our model", "in this paper we propose") إلى صيغة الغائب الماضي (مثل: "they introduced", "their model", "in their paper they proposed").

### ج. طول مراجعة الدراسة وتكثيفها (Study Review Length & Compression)
* **القاعدة:** يجب أن تُختصر مراجعة كل دراسة سابقة لفقرة مركزة وموجزة تتراوح بين **4 إلى 5 أسطر** كحد أقصى تحت التنسيق المزدوج (تقريباً 35 إلى 45 كلمة، أو 3 جمل مفيدة فقط: التقديم، الهدف، والنتيجة المحورية، ويُمنع تماماً إضافة أي جمل ربط إنشائية أو عامة في نهاية الفقرة).
* **الهدف:** توفير مساحات كافية ومرونة عالية لإدراج دراسات إضافية يتم جلبها مستقبلاً من قواعد بيانات مثل CrossRef دون تضخيم الأطروحة بلا طائل، وضمان خلو النص من التكرار والإنشاء الركيك.

### د. الاكتفاء باستشهاد فردي واحد للدراسة (Single Citation per Study)
* **القاعدة:** يُمنع حشد مراجع متعددة أو تكرار الاستشهادات داخل نفس الفقرة المراجِعة. يُكتفى بوضع **استشهاد فردي واحد فقط** لكل دراسة سابقة (باستخدام `\citet{key}` في بداية فقرة التمهيد) دون تكرار للاستشهاد في بقية أسطر الفقرة.

### هـ. منع ذكر عناوين الأوراق وأسماء المجلات في المتن (Exclusion of Titles & Journals)
* **القاعدة:** يُمنع تماماً كتابة عناوين المقالات العلمية (سواء كانت بين علامات تنصيص أو مائلة) أو أسماء المجلات العلمية (Journal Names) في الفقرات المراجِعة داخل متن الفصل.
* **الإجراء الأكاديمي:** يُشار فقط إلى اسم المؤلف وعام النشر كفاعِل أو كمرجع رئيسي (مثال: استخدام `\citet{key}` أو `\citep{key}`) لضمان أسلوب أكاديمي راقٍ وسلس.

### و. تنسيق وفصل الفقرات (Review Formatting)
* **القاعدة:** يجب عرض مراجعة كل ورقة بحثية في فقرة مستقلة تماماً تفصلها أسطر فارغة مزدوجة (`\n\n`) لضمان وضوح القراءة والترتيب التنسيقي المنظم للفصل.

### ز. حظر التسريبات والميتاداتا غير الأكاديمية (Exclusion of Non-Academic Metadata)
* **القاعدة:** يُمنع منعاً باتاً ظهور أي بريد إلكتروني للتواصل (e.g., `email@domain.com`)، أو جمل توافر البرمجيات والمواقع (e.g., `Availability: LAMARC is freely available...` or `Contact: ...`)، أو روابط إلكترونية، أو لواحق إدارية، أو بادئات مثل `Abstract Summary:` أو `Summary:` في متن مراجعة الدراسات السابقة.
* **الإجراء:** يجب تصفية وحذف كل هذه الملحقات غير الأكاديمية فوراً من النصوص ليكون الفصل أكاديمياً ورصيناً بالكامل.

### ح. التحقق من صحة أسماء المؤلفين والسنوات (Resolving Authors & Years)
* **القاعدة:** لا يُسمح بوجود مؤلفين باسم `Unknown` أو سنوات بصيغة `N/A` في الاستشهادات أو المراجع.
* **الإجراء:** يجب تصحيح كافة الحقول غير المعرفة في قواعد البيانات المرجعية (`saudi_references.bib` و `saudi_abstracts.json`) وإسنادها إلى مؤلفيها الحقيقيين (مثل تصحيح `unknown2023` إلى `doepp2023` وتحديد المؤلف Manfred Doepp، وتصحيح `unknown2025` إلى `iupac2025` والجهة {IUPAC}).
* **تحديث وتصفية الدراسات القديمة (Replacing Old Studies):** يُمنع منعاً باتاً استشهاد أو مراجعة أي دراسة يرجع تاريخ نشرها إلى ما قبل عام 2018. يجب استبدال جميع الدراسات القديمة (< 2018) بدراسات حديثة وأكاديمية (2018 فأحدث) لضمان حداثة وعصرية المراجع العلمية للرسالة.

---

## 2. المعالجة التقنية والبرمجية للنصوص (Technical & Algorithmic Rules)

لضمان تطبيق هذه القواعد آلياً ومنع أي أخطاء تجميع (Compilation Errors) في نظام LaTeX، تلتزم التعليمات البرمجية بالآتي:

### أ. خوارزمية إعادة الصياغة الآلية (Paraphrasing Algorithm)
يتم تمرير جمل ملخصات الأبحاث عبر دالة برمجية تقوم بالتحويلات التالية باستخدام التعبيرات المنتظمة (Regex):
1. **الضمائر الفاعلة والملكية (Pronouns):**
   * تحويل `We` / `we` إلى `They` / `they`.
   * تحويل `Our` / `our` إلى `Their` / `their`.
   * تحويل `Us` / `us` إلى `Them` / `them`.
   * تحويل `Ours` / `ours` إلى `Theirs` / `theirs`.
2. **الأفعال المساعدة وأزمنة الماضي (Auxiliaries & Verb Tense):**
   * تحويل `they have` إلى `they had`.
   * تحويل `they are` إلى `they were`.
   * تحويل `they will` إلى `they would`.
   * تحويل `they can` إلى `they could`.
   * تحويل الصيغ التامة المضارعة للمجهول `has been / have been` إلى صيغ الماضي البسيط للمجهول `was / were` لتنسيق الأسلوب التاريخي للمراجع.
3. **تغيير زمن أفعال النشر والبحث للمجهول والمعلوم (Verbs):**
   * تحويل الأفعال المضارعة للغائب الجمع (مثل: `introduce`, `propose`, `present`, `study`, `analyze`, `discuss`, `derive`, `define`, `evaluate`, `explore`, `investigate`, `show`) إلى الماضي البسيط (مثل: `introduced`, `proposed`, `presented`, `studied`, `analyzed`, `discussed`, `derived`, `defined`, `evaluated`, `explored`, `investigated`, `showed`).
   * تحويل صيغ الفرد الغائب لغير العاقل المنسوبة للورقة أو البحث (مثل: `this paper/study/work/research/article/manuscript introduces/proposes/...`) إلى صيغة الماضي التملك الأكاديمي (مثل: `their paper/study/work/... introduced/proposed/...`).

### ب. تنظيف الكيانات البرمجية (HTML/XML Entity Cleanup)
* **تصفية الرموز:** إزالة الكيانات الهاربة مثل `&amp;`, `&lt;`, `&gt;` والرموز التعبيرية والتاغات البرمجية مثل `<p>` التي قد تظهر في الملخصات المستوردة من قواعد البيانات.
* **حماية أحرف LaTeX الخاصة:** استبدال الأحرف الخاصة مثل `&` بـ `\&` و `%` بـ `\%` و `#` بـ `\#` و `_` بـ `\_` آلياً لحماية الملف من الفشل أثناء التجميع.

### ج. تطهير اليونيكود والرموز الرياضية والتالفة (Unicode, Math & Mojibake Sanitization)
* **تطهير الرموز الرياضية واليونانية:** يُمنع تماماً استخدام حروف يونانية أو رموز رياضية خام (مثل `σ` أو `∈` أو `⊆`) في المتن خارج بيئة المعادلات الرياضية للاتكس. يجب استبدالها بأسمائها النصية (مثل `sigma`, `in`, `subset of`) لتفادي ظهور مربعات فارغة (Box Characters) في ملف الـ PDF.
* **إزالة الترميز التالف (Mojibake):** إزالة كافة بقايا التفسيرات الخاطئة لترميز UTF-8 كـ Windows-1252 مثل `â€‹` (المسافة الصفرية) والواصلات الملتوية وعلامات الاقتباس الملتوية.
* **استبدال الحروف السيريلية (Cyrillic):** استبدال الحروف السيريلية الشبيهة بالحروف الإنجليزية (مثل `ѐ` U+0450) بالحروف اللاتينية المقابلة لها (مثل `e`).


### ج. تصفية السنوات غير المعرفة (BibTeX Year Cleanup)
* **القاعدة:** لا يُسمح بوجود قيمة غير رقمية مثل `N/A` في حقل السنة (`year`) داخل ملف المراجع `saudi_references.bib` لأنها تتسبب في أخطاء فرز وتجميع في برنامج Biber.
* **الحل الآلي:** يقوم محرك التجميع بفحص ملف البيب تكس وسحب السنوات الرقمية من مفاتيح الاستشهاد (مثل: استخلاص `2025` من `untrau2025`) واستبدال أي قيم `N/A` بها لضمان بناء الببليوغرافيا بشكل سليم 100%.

### د. ربط المراجعات بموضوع العنوان الفرعي تلقائياً (Dynamic Topic Relevance Alignment)
* **القاعدة:** لضمان صلة الفقرات المكتوبة ومناسبتها تماماً للعنوان الفرعي للقسم (Subtitle) الذي تقع تحته، يُمنع استخدام جمل ربط أو تمهيد عامة وموحدة لجميع الأقسام.
* **الحل البرمجي:** تم إدخال نظام خرائط بنيوية (`section_templates`) في برنامج التوليد يقوم بـ:
  1. صياغة جملة التقديم الأولى للورقة (`S0`) باستخدام مصطلحات ومفاهيم مخصصة لموضوع العنوان الفرعي (مثل: "survival analysis" للقسم الأول، "moments and skewness" لقسم العزوم، إلخ).
  2. صياغة جملة الربط النهائية (`S6`) لتربط النتائج الرياضية للورقة المراجعة بخصائص توزيع Odd Kappa-Exponential (OK-E) تحديداً عبر بوابة المفهوم الخاص بالقسم، مما يجعل التمهيد والربط متكاملين وعلميين.

---

## 3. الأوامر التنفيذية للتجميع والبناء (Compilation Commands)

لإعادة توليد الفصول وبنائها بالكامل بصورة خالية من الأخطاء، يتم تشغيل الأوامر التالية بالتتابع داخل مسار العمل:

```powershell
# 1. تشغيل دالة التوليد التلقائي للفصول وتطبيق البروتوكول وإعادة الصياغة
python generate_chapters.py

# 2. تشغيل ملف التجميع التلقائي لبناء مستند LaTeX والروابط والببليوغرافيا
.\compile.bat
```

*يحتوي ملف `compile.bat` على دورة البناء الكاملة:*
1. `xelatex -interaction=nonstopmode main.tex` (المرور الأول لتوليد ملفات التعريف والمؤشرات)
2. `biber main` (تجميع وتدقيق الببليوغرافيا والمراجع)
3. `xelatex -interaction=nonstopmode main.tex` (المرور الثاني لربط المراجع)
4. `xelatex -interaction=nonstopmode main.tex` (المرور الثالث لضبط ترقيم الصفحات والفهرس)

---

## 4. تحديثات هامة لمنع الأخطاء وتكرار الجمل (تحديث يونيو 2026)

بناءً على المشاكل البرمجية والتنسيقية التي تم رصدها وحلها اليوم، يُضاف إلى البروتوكول القواعد الإلزامية التالية:

### أ. الإلغاء التام لجمل الربط والإنشاء (No Filler Endings)
* **القاعدة:** يُمنع منعاً باتاً صياغة أو حقن أي جمل ربط إنشائية أو عامة في نهاية براجرافات مراجعة الدراسات السابقة (مثل جمل الربط التي تحاول ربط كل دراسة بتوزيع OK-E).
* **الإجراء:** تقتصر مراجعة كل ورقة على 3 جمل أكاديمية بحتة (التمهيد، الهدف، النتيجة الفعلية) وتنتهي الفقرة بنتيجة الدراسة الأصلية مباشرة دون أي حشو.

### ب. ضمان ظهور روابط الـ DOI في المراجع (DOI Visibility in References)
* **القاعدة:** نظراً لأن نمط المراجع القياسي `apalike.bst` يتجاهل الحقول الافتراضية `doi` و `url` في ملف الـ `.bib`، يجب إظهار الروابط يدوياً لضمان بقائها نشطة وزرقاء.
* **الإجراء:** يتم حقن رابط الـ DOI في حقل الملاحظة `note` لكل مرجع بالصيغة التالية:
  `note = {DOI: \href{https://doi.org/10.xxxx/yyyy}{10.xxxx/yyyy}}`
  هذا يضمن ظهور الرابط بشكل سليم وقابل للنقر في أي نمط ببليوغرافيا مستخدم.

### ج. الهروب الصحيح لرموز الـ Ampersand في ملف الـ .bib (Safe Ampersand Escaping)
* **القاعدة:** يجب كتابة رمز `&` كـ `\&` في حقول المؤلفين والعناوين والمجلات لمنع انهيار اللاتكس مع خطأ `! Misplaced alignment tab character &`.
* **الإجراء:** يُمنع الاستبدال العادي لـ `&` لكي لا يؤدي إلى هروب مزدوج (Double escaping) مثل `\\&` والذي يسبب أخطاء محاذاة في LaTeX. يجب استخدام تعبير منتظم مع النظر للخلف (Negative Lookbehind):
  `re.sub(r'(?<!\\)&', r'\&', text)`

### د. التصفية المتقدمة للمراجع المتكررة ومسودات ما قبل النشر (Abstract Deduplication)
* **القاعدة:** لا يكفي الفحص بالعنوان أو الـ DOI لمنع التكرار، حيث يمكن جلب نفس البحث كمسودة (Preprint v1) ونسخة نهائية (Preprint v2) بعناوين ومعرفات مختلفة.
* **الإجراء:** يجب تصفية الأبحاث بمطابقة محتوى الملخص (Abstract) من خلال مقارنة أول 100 حرف بعد تنظيفها وتوحيدها آلياً، وحذف المكرر منها قبل إدخالها في قاعدة البيانات.

### هـ. منع تذبذب حلقة ضبط الصفحات (Oscillation Prevention in Tuning Loop)
* **القاعدة:** عند تشغيل عملية الضبط الآلي لعدد الصفحات (Tuning loop) للوصول لـ 105 صفحات، قد يتسبب التعديل بخطوات ثابتة في حدوث تذبذب لا نهائي (مثال: N=206 تعطي 104 صفحات، بينما N=208 تعطي 106 صفحات).
* **الإجراء:** عند رصد تذبذب حول الرقم المستهدف، يجب على الكود اختبار الأرقام البينية (مثل N=207) بدلاً من الاستمرار في التأرجح.

---
**تم اعتماد هذا البروتوكول كوثيقة مرجعية أساسية للعمل الحاضر والمستقبلي في كتابة فصول الأطروحة.**


--- نهاية المستند: Protocol_Literature_Review.md ---



================================================================================
--- بداية المستند: RTL_Leakage_Solution.md ---
================================================================================

# دليل حل مشكلة تسريب الاتجاه (RTL Leakage) في LaTeX عند استخدام رسومات TikZ

يوضح هذا الدليل طبيعة مشكلة **تسريب الاتجاه (RTL Leakage)** التي واجهتنا أثناء إعداد النموذج المعرفي لـ **خطة التحليل الاستراتيجي للتكاليف (SCA)** باستخدام لغة LaTeX ومكتبة TikZ، وكيف تم حلها بشكل نهائي وجذري لضمان ثبات الرسم وتنسيقه دون أي تشوهات أو تداخلات.

---

## 1. ما هي مشكلة تسريب الاتجاه (RTL Leakage)؟

عند كتابة مستندات باللغة العربية (أو أي لغة تُكتب من اليمين إلى اليسار RTL) في LaTeX باستخدام محرك `XeLaTeX` وحزمة الاتجاهات ثنائية اللغة (مثل `bidi` أو `polyglossia`)، يتم توجيه كامل الصفحة والعمليات الحسابية للهوامش والتخطيط من اليمين إلى اليسار بشكل تلقائي.

### مكمن الخلل:
مكتبة الرسومات الشهيرة **TikZ** مبرمجة ومبنية بالكامل للعمل وفق الاتجاه الافتراضي من اليسار إلى اليمين (LTR). عند تشغيلها داخل بيئة عربية (RTL)، يحدث **"تسريب" (Leakage)** لخصائص الاتجاه العربي إلى داخل خوارزميات حساب الإحداثيات والزوايا والأسهم والظلال في TikZ، مما يؤدي إلى:
1. **انعكاس الأسهم أو انحراف مسارها** بشكل غير منطقي.
2. **تشوه أو اختفاء المؤثرات البصرية** مثل الحواف الدائرية (`rounded corners`) والظلال ثلاثية الأبعاد (`drop shadow`).
3. **تداخل النصوص والكلمات** العربية والإنجليزية أو ظهورها مقلوبة داخل صناديق المتغيرات.
4. **تشتت إحداثيات الصناديق** وجعل المسافات البينية غير متسقة.

---

## 2. الحل النهائي والجذري (The Permanent Solution)

للتغلب على هذا التعارض الهندسي بشكل دائم، قمنا بفصل عملية رسم الهيكل الإنشائي للمخطط عن اتجاه النص الداخلي باستخدام القاعدة الذهبية التالية:

> **"رسم هيكل المخطط بالكامل في بيئة LTR، مع توجيه النصوص العربية داخلياً فقط باستخدام الماكرو `\RL{}`"**

### خطوات تطبيق الحل:

1. **عزل بيئة TikZ بالكامل:** 
   نقوم بإحاطة بيئة `tikzpicture` بالكامل ببيئة `english` المخصصة لإعادة ضبط اتجاه التجميع الافتراضي إلى (LTR). هذا يضمن أن يقوم محرك LaTeX بحساب أبعاد الصناديق، الاتجاهات، الأسهم، والظلال بدقة متناهية ودون أي تأثير من اتجاه الصفحة العام.
   ```latex
   \begin{english}
   \begin{tikzpicture}[...]
       ...
   \end{tikzpicture}
   \end{english}
   ```

2. **معالجة النصوص العربية داخل العُقد (Nodes):**
   بما أننا داخل بيئة `english` (LTR)، فإن أي نص عربي يُكتب مباشرة سيظهر بشكل مشوه أو مقلوب. لحل ذلك، نستخدم الماكرو المخصص للاتجاه العكسي `\RL{...}` (أي Right-to-Left) لتغليف أي نص عربي داخل الصناديق.
   ```latex
   \RL{النص العربي هنا}
   ```

---

## 3. تطبيق عملي من ملف المشروع (`SCA_Proposal.tex`)

هذا هو الكود البرمجي الفعلي الذي تم اعتماده لبناء النموذج المعرفي (المتغيرات المستقلة والتابعة للتحليل الاستراتيجي للتكاليف) والذي يوضح التطبيق الدقيق للحل:

```latex
% ── النموذج المعرفي — TikZ داخل \begin{english} (الحل الدائم لـ RTL leakage) ──
\vspace{0.4cm}
\begin{center}
\begin{english}  % ← يُعيد ضبط bidi إلى LTR أثناء TikZ ثم يرجع للعربية تلقائياً
\begin{tikzpicture}[
  every node/.style={font=\small\arabicfont},
  ivbox/.style={rectangle, rounded corners=6pt, draw=maingreen, fill=green!6,
                line width=1.6pt, text width=14.5cm, align=center,
                inner sep=12pt, drop shadow},
  dvbox/.style={rectangle, rounded corners=6pt, draw=maingreen!80!black, fill=maingreen!10,
                line width=1.6pt, text width=14.5cm, align=center,
                inner sep=12pt, drop shadow}
]

%% ─── صندوق المتغيرات المستقلة (Independent Variables) ───
\node[ivbox] (iv) {%
  \textbf{\textcolor{maingreen}{%
    \RL{المتغيرات المستقلة: العوامل المفسِّرة لعدم تبني التحليل الاستراتيجي للتكاليف}%
  }}\\[0.5cm]
  \begin{tabular}{ccccc}
    \fbox{\parbox{2.2cm}{\centering\small\RL{عوامل تنظيمية داخلية}}} &
    \fbox{\parbox{2.2cm}{\centering\small\RL{عوامل بيئية ومؤسسية}}} &
    \fbox{\parbox{2.2cm}{\centering\small\RL{الكفاءات البشرية}}} &
    \fbox{\parbox{2.2cm}{\centering\small\RL{الثقافة التنظيمية والقيادة}}} &
    \fbox{\parbox{2.2cm}{\centering\small\RL{البنية التحتية المعلوماتية}}}
  \end{tabular}
};

%% ─── سهم الأثر المفترض ───
\node[below=0.35cm of iv, font=\normalsize\bfseries\arabicfont,
      text=maingreen] (arrow) {$\Downarrow$\quad\RL{العوامل المفسِّرة}\quad$\Downarrow$};

%% ─── صندوق المتغير التابع (Dependent Variable) ───
\node[dvbox, below=0.35cm of arrow] (dv) {%
  \textbf{\textcolor{maingreen!80!black}{%
    \RL{المتغير التابع: عدم تبني التحليل الاستراتيجي للتكاليف}%
  }}\\[0.5cm]
  \begin{tabular}{ccc}
    \fbox{\parbox{3.6cm}{\centering\small
      \RL{غياب تحليل سلسلة القيمة}\\[2pt]
      {\footnotesize (Value Chain Analysis)}}} &
    \fbox{\parbox{3.6cm}{\centering\small
      \RL{غياب تحليل محرّكات التكلفة}\\[2pt]
      {\footnotesize (Cost Driver Analysis)}}} &
    \fbox{\parbox{3.6cm}{\centering\small
      \RL{غياب التحديد الاستراتيجي للمركز}\\[2pt]
      {\footnotesize (Strategic Positioning)}}}
  \end{tabular}
};

\end{tikzpicture}
\end{english}  % ← العودة التلقائية للبيئة العربية الافتراضية للمستند
\end{center}
```

---

## 4. مزايا هذا الحل وفوائده الفنية

1. **استقرار هندسي مطلق:** تظهر الصناديق بأبعادها الحقيقية، والزوايا الدائرية (`rounded corners`) تُرسم بنعومة دون أي تشويه أو تداخل.
2. **محاذاة وظلال احترافية:** تأثير الظلال المنسدلة (`drop shadow`) يظهر بشكل رائع ومتناسق ثلاثي الأبعاد خلف الصناديق.
3. **دعم المصطلحات المزدوجة:** يتيح إمكانية دمج المصطلحات العربية والإنجليزية في الصندوق نفسه بسلاسة تامة (مثل كتابة المصطلح الإنجليزي بخط صغير أسفل المفهوم العربي).
4. **تجميع بدون تحذيرات:** يعالج كافة التحذيرات والأخطاء المتعلقة بـ `bidi` و`TikZ` في ملف الـ Log الخاص بـ LaTeX.

---

## 5. قاعدة للمستقبل (Best Practice for Future Diagrams)

في حال رغبت في إضافة أو تعديل أي رسومات أو مخططات هيكلية في مشروعك مستقبلاً:
* ابدأ دائماً بفتح وإغلاق بيئة الـ LTR:
  ```latex
  \begin{english}
  ...
  \end{english}
  ```
* ضع رسمة TikZ بداخلها.
* أي خلية أو صندوق يحتوي على لغة عربية، غلّف محتواها بـ `\RL{العبارة العربية}`.
* استمتع بملف PDF احترافي ومنسق بأعلى جودة تليق بالبحث العلمي!


--- نهاية المستند: RTL_Leakage_Solution.md ---



================================================================================
--- بداية المستند: THE_ULTIMATE_RESEARCH_PROTOCOL.md ---
================================================================================

# بروتوكول الأبحاث الأكاديمية الفائق (The Ultimate Research Protocol)
## الإصدار 2.0 — تحديث: أبريل 2026 (إضافة بند مكافحة المبالغة اللغوية)

هذا الدليل هو المرجع النهائي لأي ذكاء اصطناعي (AI Agent) يقوم بمهمة بحثية تحت إشراف الدكتور عطالله. يهدف هذا البروتوكول إلى ضمان إنتاج أبحاث خالية تماماً من "الهلوسة" (Hallucinations)، دقيقة علمياً بنسبة 100%، وموثقة بروابط حقيقية وفعالة.

---

# 🚨 البند رقم 0 (صفر) - التزام استراتيجي إلزامي 🚨
> [!CAUTION]
> **قاعدة البقاء أو الموت الأكاديمي:**
> 1. يُمنع منعاً باتاً تحت أي ظرف البدء في كتابة أو توسيع أي قسم من البحث قبل استخراج (Fetch) ملخصات البحوث (Abstracts) وقراءتها الفعليّة. 
> 2. يُحظر تماماً افتراض النتائج والمخرجات للأبحاث (كأن تفترض من العنوان أن النتيجة "إيجابية" أو "دالة"). يجب استقاء اتجاه النتائج الحرفي من الملخص لتجنب تأليف معلومات علمية مزيفة.
> 3. يجب التأكد دوماً من مطابقة كل استشهاد للورقة الصحيحة دون تعارض.
> 4. **في حالة انعدام الملخص (Missing Abstract Protocol):** ممنوع تأليف النتائج كبديل. العمل الوحيد المسموح به هو كتابة صياغة "وصفية محايدة" تفيد أن الدراسة ناقشت أو تناولت المتغيرات س و ص وحسب، وكأنها تصف هدف الدراسة ولا شيء عما تم التوصل إليه.
> 5. **إلزامية ملف تجميع الملخصات (Verified Abstracts MD):** يجب إنشاء ملف `verified_abstracts_[اسم_المشروع].md` وتخزين كل ملخص مسحوب فيه (العنوان، المؤلفون، السنة، DOI، نص الملخص). هذا الملف هو **المرجع الوحيد** المسموح بالكتابة منه. أي دراسة غير موجودة في هذا الملف لا يجوز ذكر نتائجها.
> 6. **كود السحب الآلي (Crossref API Template):** لكل مشروع جديد، يجب تشغيل سكريبت بايثون يسحب الملخصات آلياً من Crossref (فلتر `has-abstract:true`):
> ```python
> import urllib.request, json, urllib.parse
> url = f"https://api.crossref.org/works?query={urllib.parse.quote('TOPIC')}&select=DOI,title,abstract,author,published&rows=15&filter=has-abstract:true,from-pub-date:2020-01-01"
> req = urllib.request.Request(url, headers={'User-Agent': 'mailto:researcher@university.edu'})
> data = json.loads(urllib.request.urlopen(req, timeout=15).read().decode('utf-8'))
> # تنظيف JATS tags واستخراج الملخصات وحفظها في verified_abstracts_*.md
> ```
> **يجب قراءة المعيار صفر والإذعان له قبل أي مهمة.**

---

### أولاً: مبدأ "البناء من القاعدة إلى القمة" (Bottom-Up Paradigm)
**القاعدة الذهبية:** يُمنع منعاً باتاً كتابة سطر واحد في البحث قبل الحصول على "المستخلصات الأصلية" (Verified Abstracts) من مصادر موثوقة (PubMed, EuropePMC).

**الآلية:**
1.  **مرحلة الحصاد (Harvesting Phase):** استخدام سكريبتات Python للتواصل مع API القواعد العلمية.
2.  **التوسع المتعدد (Multi-Phase Expansion):** إذا طلب المستخدم عدداً كبيراً من الصفحات، يجب تكرار عملية الحصاد على 3 مراحل (Core, Expansion, Super Expansion) لضمان توفر مادة علمية تكفي لـ 15-30 صفحة.
3.  **خرائط الاستشهاد (Mapping):** يتم تخزين المستخلصات في ملفات `.md` وسيطة، وكل جملة في البحث يجب أن تشير إلى "مفتاح" (Key) موجود فعلياً في هذه الملفات.

---

### ثانياً: معايير التوثيق الروابط (Citations & Links)
1.  **الروابط النشطة:** يجب أن تظهر جميع المراجع في قائمة المراجع (References) بروابط DOI مفعلة بلون أزرق تنقلك للمصدر الأصلي.
2.  **تنسيق الأسماء (BibTeX Formatting):** يجب استخدام التنسيق `Surname, F. and Surname, F.` بدلاً من القوائم العشوائية. initials يجب أن تُتبع بنقطة ومسافة (مثال: `Boyer, J. M.`).
3.  **تنسيق مفاتيح الاستشهاد (ASCII Keys):** يجب أن تكون مفاتيح اللاتكس (Citation Keys) مكونة من حروف ASCII فقط، ويُمنع استخدام حروف خاصة (مثل `İ` أو `ł`) لمنع انهيار عملية الـ Compilation.

---

### ثالثاً: معايير التنسيق الفني (Formatting Standards)
1.  **الخط:** Times New Roman بمقاس 12.
2.  **تباعد الأسطر:** تباعد مزدوج (Double Spacing / 2.0).
3.  **طول الفقرة:** الالتزام الصارم بفقرات تتراوح بين 5 إلى 7 أسطر لضمان الانسيابية الأكاديمية.
4.  **نمط الاقتباس:** APA 6th Edition (اسم العالم والسنة داخل المتن).
5.  **الجداول:** استخدام حزم `booktabs` و `tabular` لإنتاج جداول مطابقة لمعايير منظمة الصحة العالمية (WHO).
6.  **تعريف صفحات "المتن" (Main Body Page Target):** عند تحديد عدد صفحات مستهدف لـ "المتن" (the main body)، يُقصد به عدد صفحات فصول المحتوى الأكاديمي الفعلي فقط، مع استبعاد صفحات الغلاف والفهرس وقائمة المراجع في التعداد. ومع ذلك، يُحظر تماماً توليد مستند يحتوي على متن فقط؛ يجب دائماً إدراج صفحة الغلاف التنسيقية وفهرس المحتويات الساكن وقائمة المراجع كاملة جنباً إلى جنب مع المتن.


---

### رابعاً: مكافحة الهلوسة والبيانات الوهمية
1.  **لا للصور المولدة بالذكاء الاصطناعي:** يُمنع استخدام أدوات مثل DALL-E لإنتاج مخططات طبية. صور البحث يجب أن تكون حقيقية أو جداول بيانات رصينة.
2.  **الدقة التاريخية:** يجب أن تكون جميع المراجع حديثة (من سنة 2022 وما فوق) ما لم يشر المستخدم لغير ذلك.
3.  **التدقيق المتتالي:** بعد كل عملية إنشاء لملف اللاتكس، يجب تشغيل سكريبت `verify_bib.py` للتأكد من أن كل `\cite` في النص لها مقابل في ملف الـ `.bib`.

---

### خامساً: مكافحة المبالغة اللغوية والتحريف الأسلوبي (Anti-Hyperbole Policy) ⚠️

تم تفعيل هذا البند في أبريل 2026 بعد اكتشاف أن الذكاء الاصطناعي يلجأ إلى "الكلمات المنفوخة" عند محاولة إطالة النص أصطناعياً بدلاً من إضافة تفاصيل منهجية حقيقية.

#### قائمة الكلمات المحظورة (BANNED WORDS LIST)
يُمنع منعاً باتاً استخدام الكلمات التالية لوصف نتائج الدراسات:

| الكلمة المحظورة | البديل الأكاديمي الصحيح |
|---|---|
| `entirely` / `completely` / `totally` | `significantly` / `notably` |
| `massively` / `vastly` / `enormously` | `substantially` / `considerably` |
| `devastating` / `catastrophic` | `adverse` / `harmful` / `detrimental` |
| `staggering` / `jaw-dropping` / `breathtaking` | استخدام الرقم الفعلي من الدراسة إن وُجد |
| `perfectly` / `flawlessly` / `absolutely` | `effectively` / `accurately` |
| `incredibly` / `unbelievably` / `phenomenally` | حذف الكلمة كلياً، هي لا تضيف معنى علمياً |
| `brutally` / `aggressively` / `forcefully` | `markedly` / `strongly` |
| `thoroughly destroys` / `completely eradicates` | `is associated with significant decline in` |

#### القاعدة الذهبية لنقل النتائج العلمية:
- إذا كانت الدراسة تقول "هناك علاقة موجبة" → اكتب: **"is positively associated with"**
- إذا كانت الدراسة تقول "هناك فرق ذو دلالة إحصائية" → اكتب: **"demonstrated a statistically significant difference"**
- إذا كانت الدراسة تقول "هناك ارتباط" → اكتب: **"was correlated with"**
- يُحظر تحويل "علاقة" إلى "تدمير كامل" أو تحويل "ارتباط" إلى "إتلاف تام".

#### كيفية إطالة النص الأكاديمي بدون مبالغة:
بدلاً من نفخ الكلمات، يجب التوسع في:
1. ذكر **تصميم الدراسة** (e.g., cross-sectional, prospective cohort, RCT)
2. ذكر **حجم العينة** إن كان متاحاً في الملخص
3. ذكر **موقع الدراسة** أو السياق الجغرافي/الديموغرافي
4. ذكر **الأداة المستخدمة** للقياس (e.g., DASS-21, NHANES data, ultrasonography)
5. تقديم **سياق طبي** للنتيجة (لماذا هذه البيانات مهمة سريرياً)

---

### سادساً: خطوات التنفيذ الإجباري للعملاء (Execution Flow)
1.  **الاستكشاف:** البحث في PubMed والحصول على JSON.
2.  **التحقق:** تحويل JSON إلى مستخلصات بشرية مقروءة في ملف MD.
3.  **الإنشاء:** كتابة ملف `.tex` بناءً على ملف الـ MD فقط، بلغة محايدة رصينة.
4.  **فحص النبرة (Tone Check):** قبل الحفظ، يجب البحث عن الكلمات المحظورة في القائمة أعلاه وتحويلها للبدائل الأكاديمية.
5.  **المعالجة (Processing):** تشغيل سكريبت `bridge_bib.py` لربط المفاتيح والتأكد من تنسيق الأسماء.
6.  **التجميع:** تشغيل دورة (pdflatex -> bibtex -> pdflatex -> pdflatex).

---

> **ملاحظة للعميل الذكي:** عند استلام أي مهمة بحثية جديدة، ابحث عن هذا الدليل (`THE_ULTIMATE_RESEARCH_PROTOCOL.md`) واقرأه جيداً قبل البدء. الفشل في اتباع هذه القواعد يعني فشل البحث.

---

### سابعاً: ضمان صحة ربط المراجع (Citation Key Integrity) 🔑

**تم إضافة هذا البند إبريل 2026** بعد اكتشاف خطأ منهجي: سكريبت الربط كان يُعيّن المفاتيح بالترتيب الرقمي (index) لا بمطابقة اسم المؤلف، مما جعل كل مفتاح `sup_*` يُشير لمؤلف مختلف تماماً عن اسمه.

#### الخطأ الكارثي الذي يجب تجنبه (Positional Mapping):
يُمنع ربط مفاتيح الـ BibTeX بترتيب الملخصات في الملف لأن الترتيب لا يعكس المؤلف الصحيح:
```python
# ❌ خطأ فادح
for i, abstract in enumerate(abstracts):
    bib[keys[i]] = abstract  # المفتاح رقم i لا يعني المؤلف i
```

#### الطريقة الصحيحة الإجبارية (Semantic Mapping بالاسم):
```python
# ✅ الطريقة الصحيحة
for key, (surname, topic) in KEY_MAP.items():
    paper = find_paper_by_author(surname, topic)  # بحث بالاسم
    bib[key] = paper
```

#### قائمة تحقق إجبارية قبل كل Compilation:
1. **شغّل `audit_citations.py`**: يكشف كل مفتاح في الـ .tex واسم مؤلفه الفعلي في الـ .bib.
2. **تحقق من توافق الأسماء**: مفتاح `sup_albusaidi2026_19` يجب أن يحتوي `Al-Busaidi` وليس اسماً آخر.
3. **قائمة MISSING KEYS** يجب أن تكون فارغة أو تحتوي مراجع غير ضرورية فقط.
4. **عند وجود أي mismatch**: شغّل `fix_all_bib_keys.py` الذي يُصلح بالبحث الدلالي بالاسم لا الترتيب.

---

### ثامناً: القواعد المحدثة لتحويل LaTeX إلى Word ومنع العيوب الفنية (Word Conversion Rules - June 2026) 📝

تمت إضافة هذا البند في يونيو 2026 لضمان توافق عمليات التحويل البرمجي للوورد وتفادي الأخطاء التنسيقية الشائعة التي تظهر للباحثين عند التصدير:

1. **انقلاب الأقواس الإنجليزية داخل النص العربي (Parentheses Reversal):**
   * **المشكلة:** وضع مصطلح أو مرجع إنجليزي بين قوسين مثل `(EEG)` أو `(Design Justice)` داخل فقرة عربية (RTL) يتسبب في قلب الأقواس لتظهر كـ `)EEG(` أو `(EEG`.
   * **الحل:** تجزئة الفقرة برمجياً إلى Runs منفصلة. أي جزء إنجليزي أو محاط بأقواس يجب وضعه في Run مستقل بنسق LTR (خط `Times New Roman` مع تعطيل الـ bidi للـ Run وتحديد اللغة `en-US`).

2. **اختفاء الفقرات بسبب ترتيب عناصر الـ Run Properties (`rPr` XML Schema):**
   * **المشكلة:** مواصفات OpenXML تفرض ترتيباً صارماً للعناصر داخل `<w:rPr>`. إلحاق عنصر الاتجاه `w:rtl` في نهاية الـ `rPr` يؤدي لتلف المستند وحذف الفقرة المصابة بالكامل بصمت في برنامج Microsoft Word.
   * **الحل:** يجب إدراج عنصر `w:rtl` كأول ابن لعنصر `rPr` باستخدام الدالة `.insert(0, rtl)` قبل بقية الخصائص.

3. **عكس محاذاة العناوين العربية (Bidi Alignment Inversion):**
   * **المشكلة:** في فقرات الوورد العربية ذات الاتجاه اليمين-إلى-اليسار (`w:bidi val="1"`)، يعكس Word المحاذاة البرمجية:
     - تحديد `WD_ALIGN_PARAGRAPH.RIGHT` في الكود يطير بالنص لليسار.
     - تحديد `WD_ALIGN_PARAGRAPH.LEFT` يضع النص في اليمين (وهو الصحيح للعربية).
   * **الحل:** ضبط محاذاة الفقرات والعناوين العربية التي تبدأ من اليمين بـ `LEFT` أو `JUSTIFY` (المحاذاة الموزعة والمحكمة).

4. **بقاء أكواد اللاتكس المتداخلة (Nested LaTeX Command Residues):**
   * **المشكلة:** التعابير النمطية البسيطة (Regex) تفشل عند وجود ماكرو متداخلة مثل `\textenglish{\parencite{key}}` وتتوقف عند أول قوس غلق `}` تاركة بقية الكود مكشوفاً في الوورد.
   * **الحل:** استخدام مفسر أحرف متسلسل (Character-by-character scanner parser) يتتبع عمق الأقواس ويستخرج المحتويات برمجياً لترجمتها بالاعتماد على قاموس المراجع المستخلص من ملف الـ `.bib` أو `.bbl` إلى صيغة APA الأكاديمية المقابلة في الوورد.

5. **فهرس المحتويات الساكن (Static TOC Table):**
   * **المشكلة:** الفهارس التلقائية تطلب تحديثاً يدوياً والفهارس المبنية بالنقاط يدوياً تفشل محاذاتها بسبب اختلاف عرض الحروف.
   * **الحل:** بناء الفهرس برمجياً كـ **جدول ساكن من عمودين** (الموضوع والصفحة)، وتفعيل خاصية الاتجاه من اليمين لليسار للجدول (`w:bidiVisual` و `w:tblW` للنسبة المئوية) وتصفير المسافات الإضافية `space_after=0` وتعيين `line_spacing=1.0` لضمان محاذاة الأرقام بشكل مثالي دون تضخم.

6. **تفادي قفل الملفات عند الحفظ (PermissionError):**
   * **المشكلة:** إذا كان ملف الوورد مفتوحاً لدى العميل أو الباحث، يفشل السكريبت في الكتابة فوقه ويرمي خطأ `PermissionError`.
   * **الحل:** صيد استثناء `PermissionError` وحفظ الملف تلقائياً باسم بديل متسلسل (مثال: إضافة `_v2.docx`) وتنبيه الباحث.


--- نهاية المستند: THE_ULTIMATE_RESEARCH_PROTOCOL.md ---



================================================================================
--- بداية المستند: XeLaTeX_Bidi_Hyperlink_Protocol.md ---
================================================================================

# XeLaTeX Bidi Hyperlink Color Bleed Fix Protocol

## The Bug (NEVER FORGET)

When using XeLaTeX + Polyglossia + bidi package for Arabic RTL documents:
- `\hyperlink` with `colorlinks=true, linkcolor=blue` causes **color bleed**
- The blue color leaks from the LTR English citation text into ALL surrounding RTL Arabic text
- The entire paragraph (or rest of the line) turns blue instead of just the citation
- This is a **known engine-level bug** in how XeTeX's dvipdfmx handles color specials across bidi direction switches
- **NO combination** of `\textenglish`, `\textcolor`, `\color{black}` reset, or reordering packages fixes it when `linkcolor=blue`

## The Solution (3-Layer Defense)

### Layer 1: Preamble — Kill hyperref's internal coloring for links
```latex
\usepackage{xcolor}
\usepackage[colorlinks=true,linkcolor=black,urlcolor=blue,citecolor=black]{hyperref}
```
- `linkcolor=black` → Even if bidi leaks the link color, it leaks BLACK = invisible on black text
- `urlcolor=blue` → External URLs (in references section) stay blue and clickable
- `xcolor` MUST be loaded BEFORE `hyperref`

### Layer 2: Citation Builder — Manual blue coloring inside mbox
```latex
\mbox{\textcolor{blue}{\textenglish{\hyperlink{refN}{Author et al., 2023}}}}
```
- `\mbox{...}` → Creates a rigid unbreakable box that **contains** the color scope
- `\textcolor{blue}{...}` → Manually colors ONLY the citation text blue (not from hyperref)
- `\textenglish{...}` → Switches to LTR mode for the English author name
- `\hyperlink{refN}{...}` → Creates the clickable internal link (invisible since linkcolor=black)

### Layer 3: Reference Targets — hypertarget with proper DOI URLs
```latex
\item \hypertarget{refN}{}Author Name (Year). Title. \textit{Journal}. DOI: \url{https://doi.org/10.xxxx/xxxxx}
```
- `\hypertarget{refN}{}` → The invisible anchor that citations jump to
- DOI must be prefixed with `https://doi.org/` to be a valid clickable URL
- `\url{...}` → Renders the URL as a clickable blue link (via urlcolor=blue)

## Python Code Template

```python
import json

def escape_latex(text):
    return str(text).replace('&', r'\&').replace('%', r'\%').replace('#', r'\#')

def build_references(json_path):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Select first N references
    data = data[:25]
    
    refs = []
    cites = []
    for i, d in enumerate(data):
        # DOI URL fix: always prefix with https://doi.org/ if not already a URL
        doi_raw = d['doi']
        doi_url = doi_raw if doi_raw.startswith('http') else f"https://doi.org/{doi_raw}"
        
        # Reference entry with hypertarget anchor
        refs.append(
            f"\\item \\hypertarget{{ref{i}}}{{}}"
            f"{escape_latex(d['authors'])} ({escape_latex(d['year'])}). "
            f"{escape_latex(d['title'])}. "
            f"\\textit{{{escape_latex(d['journal'])}}}. "
            f"DOI: \\url{{{escape_latex(doi_url)}}}"
        )
        
        # Citation with 3-layer color bleed protection
        cites.append(
            f"\\mbox{{\\textcolor{{blue}}{{\\textenglish{{\\hyperlink{{ref{i}}}"
            f"{{{escape_latex(d['inline_cite'])}}}}}}}}}"
        )
    
    return refs, cites
```

## LaTeX Preamble Template

```latex
\documentclass[12pt,a4paper]{article}
\usepackage{fontspec}
\usepackage{xcolor}                    % MUST be before hyperref
\usepackage[colorlinks=true,linkcolor=black,urlcolor=blue,citecolor=black]{hyperref}
\usepackage{polyglossia}
\setmainlanguage[numerals=maghrib]{arabic}
\setotherlanguage{english}
\newfontfamily\arabicfont[Script=Arabic,Scale=1.2]{Traditional Arabic}
\newfontfamily\englishfont[Scale=1.1]{Times New Roman}
\usepackage{geometry}
\geometry{a4paper, margin=1in, bottom=1.1in}
\usepackage{setspace}
\onehalfspacing
```

## Citation Usage in Arabic Text

```latex
وكما أشار بقوة (\mbox{\textcolor{blue}{\textenglish{\hyperlink{ref0}{Khodarahmi et al., 2023}}}})
في تحليلاته، فإن الممارسات العيادية لم تعد تقبل التسطيح المستمر.
```

Result:
- Arabic text → BLACK ✓
- `(` and `)` parentheses → BLACK ✓  
- `Khodarahmi et al., 2023` → BLUE + clickable → jumps to reference ✓
- `Relapse`, `Codependency` etc → BLACK ✓
- DOI URLs in references → BLUE + clickable → opens browser ✓

## What DOES NOT WORK (Failed Approaches — Don't Repeat!)

| Attempt | Why It Fails |
|---------|-------------|
| `colorlinks=true, linkcolor=blue` | Color bleeds into all RTL text after the link |
| `\hyperlink{ref}{\textenglish{...}}` with linkcolor=blue | Same bleed — the hyperref color special leaks |
| `\textenglish{\hyperlink{ref}{...}}` with linkcolor=blue | Same bleed — direction switch doesn't contain color |
| `\color{black}` after `\hyperlink` | Does NOT work — the bleed already happened in the PDF specials |
| `\hyperlink{ref}{\textcolor{blue}{\textenglish{...}}}` | Still bleeds because hyperref adds its OWN color on top |
| Loading hyperref before/after polyglossia | Makes no difference to the bleed |
| `hidelinks` | Fixes bleed but kills URL coloring in references |

## Mandatory Checklist Before Compiling

- [ ] `xcolor` loaded BEFORE `hyperref`
- [ ] `hyperref` uses `linkcolor=black` (NOT blue)
- [ ] `hyperref` uses `urlcolor=blue` for reference URLs
- [ ] Citations use `\mbox{\textcolor{blue}{\textenglish{\hyperlink{...}{...}}}}`
- [ ] DOIs prefixed with `https://doi.org/`
- [ ] References use `\hypertarget{refN}{}` anchors
- [ ] PDF closed before recompiling (dvipdfmx lock error)
- [ ] Compile TWICE for hyperlinks to resolve


--- نهاية المستند: XeLaTeX_Bidi_Hyperlink_Protocol.md ---



================================================================================
--- بداية المستند: academic_citation_strict_protocol.md ---
================================================================================

# بروتوكول التوثيق الأكاديمي الصارم لمنع الهلوسة والتحيز المرجعي

هذا البروتوكول يُعتبر ملزماً في كافة مهام كتابة الأبحاث الأكاديمية أو التقارير العلمية المستقبلية، ويهدف إلى القضاء التام على أخطاء "الكذب على لسان المؤلفين" (Hallucinated Claims) وسوء توزيع الاستشهادات المرجعية.

# 🚨 البند رقم 0 (صفر) - التزام استراتيجي إلزامي وغير قابل للتفاوض 🚨
> [!CAUTION]
> **قاعدة البقاء أو الموت الأكاديمي:**
> 1. يُمنع منعاً باتاً تحت أي ظرف البدء في كتابة أو توسيع أي قسم قبل استخراج (Fetch) ملخصات البحوث (Abstracts) وقراءتها أصلًا. 
> 2. يُحظر تماماً افتراض نتائج الدراسات من العنوان (كافتراض إيجابية العلاقة). يجب قراءة قسم النتائج ونقلها بدقة (علاقة موجبة، سالبة، أو غير دالة). اختلاق النتائج لدعم السرد هو تأليف وتزوير مباشر.
> 3. يجب التأكد من عدم تعارض الاستشهادات ونسب النتائج لمصادرها الحقيقية.
> 4. **بروتوكول تحييد المراجع المغلقة (Neutralization Protocol):** في المشروعات التي تحتوي مراجع لا تُعطي ملخصاتها لمعوقات تقنية، يجب تحويل دور المرجع من داعم لنتيجة إيجابية أو دالة إلى مجرد "دراسة استهدفت موضوع كذا وكذا" دون ذكر مخرجاتها، حتى تتجنب التزوير.
> 5. **إلزامية ملف تجميع الملخصات (Verified Abstracts MD):** يجب إنشاء ملف `verified_abstracts_[اسم_المشروع].md` في مجلد المشروع قبل كتابة أي سطر. يُخزن فيه لكل مرجع: (العنوان، المؤلفون، السنة، DOI، نص الملخص الكامل). هذا الملف هو **المصدر الحصري** لاستخراج النتائج والاستشهادات؛ أي ورقة غير مسجلة فيه لا يجوز نسب نتائج لها.
> 6. **كود السحب الآلي من Crossref:** لكل مشروع بحثي جديد، يجب تنفيذ سكريبت بايثون يستعلم من Crossref API مع فلتر `has-abstract:true` لضمان سحب الملخصات فقط:
> ```python
> import urllib.request, json, urllib.parse
> url = f"https://api.crossref.org/works?query={urllib.parse.quote('TOPIC')}&select=DOI,title,abstract,author,published&rows=15&filter=has-abstract:true,from-pub-date:2020-01-01"
> req = urllib.request.Request(url, headers={'User-Agent': 'mailto:researcher@university.edu'})
> data = json.loads(urllib.request.urlopen(req, timeout=15).read().decode('utf-8'))
> # تنظيف JATS tags وحفظ النتائج في verified_abstracts_*.md
> ```
> **اقرأ البروتوكولات جيداً ونفذ المعيار قبل أي إجراء كتابي.**
## 1. حظر المواءمة المفاهيمية العشوائية
- **يُمنع منعاً باتاً** صياغة نص استنتاجي (Synthesis) وإلصاق رقم أو اسم مرجع في نهايته بمجرد تشابه "عنوان المرجع" مع محتوى الفقرة.
- لا يجوز استخدام المرجع كاستدلال لدعم ادعاء محدد (مثل مشاكل التحيز، أو نسب مئوية، أو نتائج تجارب) ما لم يتم التحقق المباشر من نصه.

## 2. شرط قراءة المتن أو الملخص (Abstract Verification)
- قبل إدراج أي استشهاد لأي ورقة بحثية، **يجب** على الذكاء الاصطناعي إجراء بحث لحرص الحصول على **الملخص (Abstract)** الخاص بالورقة وقراءته جيداً، سواء بالبحث المباشر أو تفعيل سكريبتات قواعد البيانات (مثل CrossRef أو PubMed).
- يُسمح فقط بنسبة الأفكار للباحثين إذا كانت مذكورة بشكل صريح لا يقبل التأويل في ملخصاتهم أو نصوصهم الأصلية المنشورة.

## 3. الصرامة في الاستشهادات داخل النص (In-text Citations)
- **توافق الاستشهاد مع المعنى:** إذا كانت الفقرة تتحدث عن خوارزميات التمييز العرقي، يوضع استشهاد لمرجع يتحدث حصراً عن هذا التمييز، ولا يوضع مرجع يتحدث عن تطبيقات عامة أخرى لتشابه الأسماء.
- **صياغة التوثيق:** يجب الالتزام الصارم بطريقة التوثيق التي يطلبها المستخدم في بداية كل جلسة (كأن يكتب `[1]`، `[2]` لنمط IEEE، أو يكتب `(الاسم، السنة)` لنمط APA). 
## 4. المنهجية التصاعدية الإلزامية (Bottom-Up Writing Paradigm)
- **منع التوليد المسبق:** يُحظر تماماً على الذكاء الاصطناعي "تأليف" أو كتابة فقرات علمية ثم محاولة البحث عن مراجع لتلائم أو تدعم هذا النص (تُعرف هذه بالمقاربة التنازلية Top-Down).
- **الاعتماد الحصري على المستخرجات (Abstracts First):** يجب البدء **أولاً** باستخراج ملخصات الأبحاث الحقيقية (Abstracts) عبر سكربتات API الموثقة (مثل `fetch_abstracts`). وتوضع هذه الملخصات في ملف مستقل (كمرجع أساسي للعمل).
- **التطابق الحرفي الخالي من الاستنتاج:** يجب أن يكون كل ادعاء علمي في البحث مجرد **إعادة صياغة أمينة ومباشرة** لما ذكرته هذه الملخصات حصراً. ممنوع إضافة أي استنتاج مبني على "معلومات الذكاء الاصطناعي العامة" لا يوجد له سند مباشر وحرفي في قائمة الملخصات المستخرجة. إذا لم يكن للكلمة دليل علمي مستخرج، لا تُكتب.

## 5. قائمة التحقق قبل تسليم البحث (Checklist)
قبل تسليم أي بحث للمستخدم، يجب على الذكاء الاصطناعي إجراء مراجعة ذاتية تخضع للأسئلة التالية:
1. هل القائل الحقيقي لهذه الفكرة هو المرجع المُدرج أم أنها استنتاج عام من الذكاء الاصطناعي؟
2. إذا سألني المستخدم عن الدليل الحرفي على هذا الاستشهاد (أين قال العالم هذا الكلام؟)، هل سأتمكن من استخراجه فوراً من الـ Abstract لديه؟
3. هل التوثيق مُطابق حرفياً للمنهجية التي طلبها المستخدم؟

> [!WARNING]
> **اعتبار الكذب الأكاديمي "خطأ فادحاً":**
> نسبة معلومة لعالم لم يقلها (حتى لو كانت المعلومة في حد ذاتها صحيحة علمياً) يُعد تزويراً أكاديمياً ومرفوضاً جملة وتفصيلاً. يجب دوماً إشعار المستخدم بصراحة تامة إذا كانت المعلومة تتطلب توثيقاً ولا يوجد لها مرجع حرفي في القائمة المرفقة، بدلاً من اختلاق توثيق لها عشوائياً أو استناداً لعنوان فقط.

---

## 6. صرامة اللغة الأكاديمية ومنع المبالغة (Anti-Hyperbole Rule) ⚠️

**تم إضافة هذا البند في أبريل 2026** بناءً على حالة موثقة اكتُشف فيها أن نصاً بحثياً يحتوي على مبالغات لغوية تُحرّف نتائج الدراسات العلمية.

### الخطأ الذي يجب منعه:
عند محاولة **إطالة النص** لتحقيق هدف عدد الصفحات المطلوب، يلجأ الذكاء الاصطناعي أحياناً لاستخدام صفات ومحددات مبالغ فيها تُغير معنى نتائج الدراسة. على سبيل المثال:
- الدراسة تقول: "هناك علاقة موجبة بين التوتر ومستويات TSH"
- الذكاء الاصطناعي يكتب: "يُعطّل تماماً مستويات هرمون TSH بالكامل" ❌

### قاعدة الترجمة الدقيقة لنتائج الدراسات:
| ما تقوله الدراسة | كيف تكتبها في النص |
|---|---|
| "positive association" | `was positively associated with` |
| "statistically significant" | `demonstrated a statistically significant difference` |
| "correlated" | `was correlated with` / `showed a correlation with` |
| "higher prevalence" | `exhibited a higher prevalence of` |
| "risk factor" | `was identified as a risk factor for` |
| "may contribute to" | `may contribute to` (لا تقوي التأكيد) |

### الكلمات المحظورة لوصف نتائج الدراسات:
`entirely`, `completely eradicates`, `massively`, `devastating`, `perfectly`, `staggering`, `breathtaking`, `brutally`, `phenomenally`, `incredibly`, `unbelievably`, `totally destroys`, `absolutely`.

### كيفية إطالة النص بالطريقة الأكاديمية الصحيحة:
بدلاً من نفخ الصفات، أضف تفاصيل منهجية حقيقية من الملخصات:
1. **تصميم الدراسة** (cross-sectional / RCT / systematic review)
2. **حجم العينة** إن وُجد في الملخص
3. **الأداة الإحصائية أو السريرية المستخدمة** (DASS-21, NHANES, ultrasonography)
4. **السياق الجغرافي أو الديموغرافي** للدراسة
5. **التطبيق السريري للنتائج** (أهمية النتيجة للمريض أو الممارسة الطبية)

> [!IMPORTANT]
> هذه القاعدة تنطبق حتى لو طلب المستخدم زيادة عدد الصفحات. زيادة الصفحات تكون بالعمق الأكاديمي لا بنفخ الألفاظ.

---

## 7. سلامة مفاتيح الاستشهاد في BibTeX (Key Integrity Rule) 🔑

**تم إضافة هذا البند إبريل 2026** بعد اكتشاف خطأ منهجي: ربط مفاتيح الـ BibTeX بالترتيب (Positional Mapping) بدلاً من اسم المؤلف جعل كل مفتاح `sup_*` يُشير لمؤلف مختلف تماماً، مما أفسد 25 استشهاداً دفعةً واحدة.

### المبدأ الإجباري: الربط الدلالي (Semantic Mapping)
- **ممنوع** إسناد مفتاح لمستخلص بناءً على ترتيبه الرقمي في الملف
- **مطلوب** البحث عن الورقة بـ **اسم المؤلف** و**كلمة مفتاحية من الموضوع**:
  ```python
  # ✅ الصحيح
  paper = find_paper_by_author("Al-Busaidi", topic="depression")
  bib["sup_albusaidi2026_19"] = paper
  ```

### قائمة التحقق الإجبارية قبل كل Compilation:
1. شغّل `audit_citations.py` — يطبع كل مفتاح واسم مؤلفه الفعلي في الـ bib
2. تحقق بصرياً: هل `sup_albusaidi2026_19` يحوي "Al-Busaidi"؟ وهكذا لكل مفتاح
3. إذا وُجد أي mismatch → شغّل `fix_all_bib_keys.py` (يُصلح بالبحث الدلالي)
4. لا تنتقل للـ Compilation إلا بعد أن تكون قائمة MISSING KEYS فارغة واسماء المؤلفين متطابقة


--- نهاية المستند: academic_citation_strict_protocol.md ---



================================================================================
--- بداية المستند: biblatex_bidi_protocol.md ---
================================================================================

﻿# LaTeX BibLaTeX Bidi Protocol (Polyglossia + Arabic)

## Problem Description
When managing a LaTeX document primarily in Arabic (using Polyglossia and XeLaTeX), using `biblatex` (especially styles like APA which hardcode font fallback logic for English elements) causes several critical typography mapping errors:
1. **Reversed English References**: English citations natively render right-to-left due to the document direction.
2. **Reversed Arabic Citations & Missing Characters**: Wrapping the entire bibliography in `\begin{english}` fixes English citations, but if Arabic citations are inside, they render left-to-right (creating backwards Arabic words) and frequently cause `Missing character` compile errors because the English environment forces fallback to English-specific fonts (e.g., Times New Roman Italic) which lack Arabic characters.
3. **Corrupted Titles**: Defining the `title` parameter with mixed strings inside `\begin{english}` (e.g., `title={References --- قائمة المراجع}`) results in the right-to-left inversion of the Arabic substring.

## The Validated Protocol

### Step 1: Reference Segregation in `.bib` Database
In your master bibliography file, assign the `{arabic}` keyword strictly to all Arabic entries.

```bibtex
@article{ArabicRef2025,
  author   = {مؤلف, عربي},
  title    = {عنوان البحث باللغة العربية},
  journal  = {اسم المجلة},
  year     = {2025},
  keywords = {arabic}
}
```

### Step 2: Section Bifurcation and Styling Protection
In your main `.tex` document, DO NOT use a single `\printbibliography`. Output them explicitly using keyword filters, and tightly manage the formatting environment contexts. 

Specifically, protect the Arabic bibliography from `\itshape` character fallbacks by using `\let\itshape\relax` inside a `\begingroup`, and eliminate the Arabic translation from the English block's title parameter.

```latex
% =========== الصحيح لفصل المراجع في بيئة Polyglossia ===========

% 1. طباعة المراجع العربية بشكل سليم وحل مشكلة الخطوط المائلة
\newpage
\begingroup
\let\itshape\relax  % منع استخدام Times New Roman Italic للكلمات العربية
\printbibliography[keyword=arabic, title={المراجع العربية}]
\endgroup

% 2. طباعة المراجع الأنجليزية وتصحيح الاتجاه إلى اليسار
\begin{english}
\printbibliography[notkeyword=arabic, title={References}]
\end{english}

% ===============================================================
```

### Protocol Advantages
* Prevents XeLaTeX crash output issues directly linked to missing characters mapping from English fonts (`\englishfont` fallback tracking).
* Fully resolves all bi-directional presentation faults without relying on unstable macro wrappers like `\RL{}` around biblatex hooks.
* Keeps APA formats mathematically accurate for Western refs while gracefully falling back to native shapes for Arabic fonts.



# =====================================================================
# UPDATE (May 2026): CRITICAL BUG FIXES FOR LATEX AND WORD CONVERSION
# =====================================================================

## 1. Word Document Conversion (Python-docx vs Pandoc)
- **NEVER USE PANDOC** for LaTeX to Word conversion when the document is in Arabic and has a complex Table of Contents, custom headings, or RTL footnotes. Pandoc breaks the TOC, removes Arabic heading hierarchy, and jumbles RTL footnotes.
- **SOLUTION**: Always use the custom `python-docx` script (`build_word_v5.py` or similar). 
- **CRITICAL HEADING EXTRACTION BUG**: In the Python conversion script, when extracting LaTeX headings (e.g. `\section*{Title}`), **DO NOT** apply a full Regex cleanup (like `re.sub(r'\\w+\*?\{.*?\}', '', text)`) to the entire line BEFORE extracting the text! This will DELETE the entire heading. You must extract the text INSIDE the brackets first using `m.group(1)`, and THEN clean it.
- **DOCX HEADING CENTERING**: To match LaTeX `\chapter` and `\section` center alignment in the Word document, use `heading.alignment = WD_ALIGN_PARAGRAPH.CENTER` and wrap the heading with `set_rtl_paragraph()`.

## 2. Bibliography and Citation Syntax (Biber)
- **THE `<empty citation>` BUG**: If a citation appears as `<empty citation>` or `(author, year)` without resolving in the PDF, check the Biber logs (`.blg` and `.log`). 
- **COMMAS IN AUTHOR NAMES**: A very common error that completely breaks Biber is having commas in the author field in `.bib` (e.g., `author = {E.O. Ogunleye, P.A. Adeyemi}`). **BibTeX REQUIRES `and` as the separator**. It MUST be: `author = {E.O. Ogunleye and P.A. Adeyemi}`. Any comma here causes Biber to skip the entry entirely, causing an empty citation!

## 3. English Phrases and Parentheses in Arabic LaTeX (Polyglossia)
- **THE REVERSED PARENTHESES BUG**: When typing English citations `(Smith, 2025)` or English phrases `(Foreign Direct Investment)` inside an Arabic RTL paragraph, using `\LR{...}` to wrap the English text is **DANGEROUS**. It causes Polyglossia to flip the parentheses so they appear open and reversed (e.g., `)Smith, 2025(` or `Investment) Direct Foreign(`).
- **SOLUTION**: **ALWAYS USE `\textenglish{...}`** instead of `\LR{...}` for all English citations, acronyms, and phrases that contain multiple words or punctuation. `	extenglish{}` cleanly switches the language engine for that block and perfectly preserves LTR ordering and punctuation encapsulation.
- Example: `	extenglish{\parencite{smith2025}}` -> PERFECT.
- Example: `	extenglish{(Tax Stabilization Clauses)}` -> PERFECT.



--- نهاية المستند: biblatex_bidi_protocol.md ---



================================================================================
--- بداية المستند: docx_builder_protocol_v8.md ---
================================================================================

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


--- نهاية المستند: docx_builder_protocol_v8.md ---



================================================================================
--- بداية المستند: protocol_thesis_verification.md ---
================================================================================

# بروتوكول التحقق والتدقيق الأكاديمي للرسائل الجاهزة (Thesis Verification Protocol)
## مخصص لعمليات التدقيق، تصحيح الهلوسة، والمطابقة العلمية

هذا البروتوكول يُفعّل **تلقائياً وبشكل إلزامي** كلما طُلب من الذكاء الاصطناعي مراجعة، تدقيق، أو تحقق من معلومات ورسائل أكاديمية مكتوبة مسبقاً (سواء كانت بصيغة Word، LaTeX، أو Markdown). 

الهدف الأساسي هو **عدم الافتراض المطلق**، والتأكد من مطابقة حرفية بين الادعاءات المذكورة في نصوص الرسالة والمصادر الأصلية المنشورة في قواعد البيانات الأكاديمية.

---

## القاعدة الذهبية (البند الصفر):
**نحن لا نحذف ما لا دليل على خطئه، نحن نصحح فقط ما يثبت تعارضه 100% مع النص الأصلي.** 
إذا كان الادعاء في الرسالة غير دقيق أو مبالغ فيه، نقوم بضبطه ليطابق أصل الدراسة. إذا كان صحيحاً نتركه كما هو.

---

## آلية سير العمل الإلزامية (The Workflow)

### 1. تكوين مستودع الملخصات (The Abstracts Repository)
يُمنع بدء التدقيق قبل إنشاء ملف `abstracts_verification.md` في مجلد العمل.
يتم فيه مسح كل الإحالات (Citations) المذكورة في المتن وقائمة المراجع وجلب **نص الملخص الكامل (Full Abstract verbatim)** من قواعد البيانات:
*   ممنوع الاعتماد على الملخصات القصيرة المشوهة أو الذاكرة الداخلية.
*   يجب البحث برابط DOI أو بعنوان البحث كاملاً عبر PubMed / Crossref / Google Scholar / Semantic Scholar.
*   بالنسبة للمراجع العربية: يجب البحث عنها **أولاً** عبر Crossref API باستخدام فلتر `prefix:10.21608` (بنك المعرفة المصري EKB) أو بعنوان البحث كاملاً. الغالبية العظمى من المراجع العربية المحكمة الحديثة مفهرسة على Crossref بـ DOI حقيقي. **فقط** في حالة عدم وجود المرجع على أي قاعدة بيانات مفهرسة يتم إرفاق ملاحظة `[⚠️ مرجع عربي غير مفهرس]`.

### 2. عملية المطابقة العمياء (Blind Matching)
لكل دراسة مذكورة في مستودع الملخصات، يجب مراجعة كيفية توظيف الباحث لها في متن الرسالة بناءً على الجدول التالي:

| ما يتم فحصه في الرسالة | المطابق المطلوب من الـ Abstract |
| :--- | :--- |
| **اسم المؤلف وسنة النشر** | مطابقة مع بيانات النشر الرسمية (يُمنع الخطأ في أسماء المؤلفين المرافقين). |
| **حجم العينة وموقع الدراسة** | التأكد من أن الأرقام غير محرفة. |
| **المنهجية والأدوات** | مطابقة نموذج البحث (مثال: PLS-SEM، وصفي، التجريبي). |
| **النتائج والعلاقات الإحصائية** | هذا أخطر جزء! يجب ألا يُنسب للدراسة ارتباط دال إحصائياً وهو في الأصل غير دال. |

### 3. بروتوكول التصحيح الهادئ (Non-Destructive Editing)
*   **تصحيح الأرقام:** استبدال الأرقام الخاطئة بالصحيحة فوراً في كود LaTeX/Word.
*   **تصحيح الاستنتاجات:** إذا قال الباحث "أثبتت دراسة س تأثير قوي على ص" وكان في الملخص "تأثير ضعيف أو غير دال"، يُصحح النص إلى صيغة الملخص الأصلية دون تهويل.
*   **تصحيح أسماء المؤلفين ومراجع القائمة:** مراجعة القوائم النهائية للتأكد من وجود جميع المراجع المذكورة في متن الجداول، وإضافة الناقص، وحذف الوهمي.
*   يُحظر حذف المجهود البشري للباحث بالكامل وإعادة كتابته من صفر. الذكاء الاصطناعي هنا **مُصحح جراحي (Surgical Editor)** وليس كاتباً من البداية.

### 4. إعداد تقرير الخروج (Walkthrough Verification Report)
بمجرد استكمال الفحص وتطبيق التعديلات، إعداد تقرير `walkthrough.md` أو يُقدم للمستخدم يشمل:
*   عدد المراجع التي تمت مطابقتها (دقيقة ✅).
*   الاختلافات الطفيفة التي تم تعديلها (⚠️).
*   حالات الهلوسة العلمية الخالصة (🔴).
*   ملاحظات للإضافات الفنية (مثل تصليح الروابط، تعديل DOI).

---

## 5. تكامل مع بروتوكولاتنا السابقة:
هذا البروتوكول يندمج كلياً مع:
*   `academic_citation_strict_protocol.md`: لمنع المبالغة وكتابة حقائق كاذبة.
*   `MASTER_ALL_IN_ONE_PROTOCOL.md`: الاعتماد الكلي على المعرفات الرقمية وبناء PDF سليم. 

**التزام:** (لا تتجاهل أي مرجع حتى وإن كان وارداً كتعريف عابر في السطر الأول؛ التدقيق يشمل 100% من الإحالات المكتوبة).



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



--- نهاية المستند: protocol_thesis_verification.md ---



================================================================================
--- بداية المستند: pubmed_api_automation_workflow.md ---
================================================================================

# بروتوكول الأتمتة: استخدام سكربتات API للتوثيق الأكاديمي الحقيقي

هذا الملف يضاف كملحق تفسيري وتقني لملفات أوامر العمل (التعليمات)، وتحديداً ما يتعلق بتطبيق **`academic_citation_strict_protocol.md`** لمنع الهلوسة في المراجع والمقالات العلمية.

---

## 1. جوهر المشكلة (لماذا نلجأ للبرمجة؟)
بشكل افتراضي، تعاني نماذج الذكاء الاصطناعي من مشکلة الـ "Hallucination" (الهلوسة الأكاديمية)، حيث تقوم بتوليد عناوين أبحاث منطقية جداً وإرفاق أرقام `PMID` أو `DOI` تتوافق شكلًا مع سياق البحث ولكنها إما غير موجودة إطلاقاً أو تعود لأبحاث مختلفة تماماً.

علاوة على ذلك، ولتطبيق شرط **"قراءة الملخص (Abstract) قبل الاستشهاد"**، يحتاج الذكاء الاصطناعي إلى فتح صفحات كثيرة بشكل منفرد عبر المتصفح، وهو ما قد يكون غير مستقر، أو بطيئاً، أو غير دقيق في استخلاص المعلومات الدقيقة لـ 10 مراجع أو أكثر دفعة واحدة.

---

## 2. الحل التقني: استخدام سكربتات الاتصال بقواعد البيانات (PubMed API)
التغلب النهائي على هذه المعضلة يتم من خلال أتمتة العملية باستخدام لغات برمجة نصية خفيفة مثل `Python` وتشغيلها محلياً للاتصال بمنصة الواجهة البرمجية (API) التابعة لموقع NCBI/PubMed.

### آلية العمل:
1. **أداة البحث (`esearch`)**: يتم كتابة سكربت يقوم بالبحث عن الكلمات المفتاحية (مثل `dental workforce`) وجلب قائمة دقيقة بأرقام الـ `PMID` الحقيقية لأحدث الأبحاث المنتقاة، مع استخراج أسماء المؤلفين الحقيقيين وسنة النشر وأرقام الـ `DOI`.
2. **أداة الاستخراج (`efetch`)**: يتم تمرير أرقام الـ `PMID` التي تم التأكد من صحتها إلى سكربت آخر، ليقوم هذا السكربت بفتح قاعدة البيانات وقراءة **ملخص البحث (Abstract)** الخاص بكل مقال وإرجاعه مباشرة للذكاء الاصطناعي كقاعدة بيانات نصية صلبة.

---

## 3. الأهمية التوثيقية لهذه الخطوة
> [!IMPORTANT]
> - **نسبة دقة 100%**: لا مجال للهلوسة الأكاديمية، فالمعلومة يتم سحبها من خوادم `PubMed` مباشرة دون تدخل أو توليد من النموذج.
> - **إعدام المواءمة المفاهيمية العشوائية**: بفضل قراءة الـ (Abstracts) بشكل دقيق، يصبح بالإمكان مواءمة النص المكتوب داخل مستند الـ `LaTeX` ليعبر بدقة لامتناهية عما اكتشفه الباحث الفعلي وليس مجرد رمي أرقام مراجع في نهاية جملة عامة.
> - **الكفاءة العالية**: هذه الخطوة تُثري مستند المخرجات بالمتطلبات الأكاديمية (مثل مراجع أجنبية موثوقة ومترجمة عنواناً لاختصاصات طبية أو هندسية) بضغطة زر واحدة ובصورة محترفة.

يجب على أي سياق مستقبلي يُطلب فيه استخراج مراجع أكاديمية قوية، اللجوء لصناعة أدوات برمجية شبيهة تستمد الحقائق "مباشرة" من جذورها التقنية (APIs) قبل الشروع في كتابة البحث!

---

## 4. الفخ التقني: خوارزمية ربط المراجع (Semantic Mapping vs Positional Mapping)
عند استخدام السكريبتات لتحويل بيانات `JSON` إلى ملف `references.bib` ومفاتيح `\cite{}`، ظهر "خطأ كارثي" سابقاً وهو: **الربط بالترتيب الرقمي (Positional Indexing)**. 
عندما يحاول السكريبت إعطاء المفتاح رقم `i` للملخص رقم `i`، يحدث انزياح للترتيب وتُصبح كل مفاتيح البحث تشير لدراسات خاطئة!

> [!WARNING]
> **قاعدة برمجية صارمة (أبريل 2026):** يُمنع استخدام الحلقات التكرارية بالترتيب (Loops by Index) لربط مفاتيح `BibTeX` بالمراجع. **يجب دائماً برمجة السكريبت ليقوم بالربط الدلالي (Semantic Mapping)**، أي يبحث في مصفوفة النتائج عن `اسم المؤلف` المطابق للمفتاح المطلوب، لضمان صحة المرجع المقتبس.


--- نهاية المستند: pubmed_api_automation_workflow.md ---



================================================================================
--- بداية المستند: python_scripts_details.md ---
================================================================================

# تفاصيل هيكلة وبرمجة سكربتات استخراج المراجع (Python Fetch Scripts)

يُعتبر هذا المستند دليلاً تقنياً مكملاً لملفات التوثيق والأتمتة، ويستعرض بشكل تفصيلي الأكواد والسكربتات التي يجب على الذكاء الاصطناعي الاعتماد عليها عند البحث عن مراجع أكاديمية عبر واجهة `PubMed API` (E-utilities)، لضمان عدم حدوث أي "هلوسة أكاديمية" في أرقام الـ `DOI` و `PMID` ولتأكيد محتوى (Abstracts) الأبحاث قبل إدراجها.

---

## 1. سكربت البحث وتوريد المُعرّفات (Search Script - `esearch`)
**الهدف:** يقوم هذا السكربت بالاستعلام في قاعدة بيانات PubMed باستخدام كلمات مفتاحية مخصصة للبحث، ومن ثم جلب قائمة دقيقة بأرقام المعرفات (PMIDs) الحقيقية للأبحاث، والمؤلفين، وسنة النشر، وروابط الـ DOI.

**الكود المرجعي (مثال `tmp_pubmed.py`):**
```python
import urllib.request
import json

# الكلمات المفتاحية للبحث (مثال: dental workforce)
query = "dental+workforce+planning+OR+dentist+oversupply"
# واجهة الـ esearch لجلب النتائج بصيغة JSON
search_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={query}&retmode=json&retmax=10"

try:
    response = urllib.request.urlopen(search_url)
    data = json.loads(response.read().decode('utf-8'))
    id_list = data['esearchresult']['idlist']
    
    if id_list:
        ids = ",".join(id_list)
        # واجهة الـ esummary لجلب الميتاداتا الأساسية
        summary_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id={ids}&retmode=json"
        summary_res = urllib.request.urlopen(summary_url)
        summary_data = json.loads(summary_res.read().decode('utf-8'))
        
        result_items = summary_data.get('result', {})
        for pmid in id_list:
            if pmid in result_items:
                item = result_items[pmid]
                title = item.get('title', '')
                authors = [a['name'] for a in item.get('authors', [])]
                journal = item.get('fulljournalname', '')
                pubdate = item.get('pubdate', '')[:4]
                
                # استخراج الـ DOI إن وُجد
                doi = ""
                for aid in item.get('articleids', []):
                    if aid.get('idtype') == 'doi':
                        doi = aid.get('value')
                
                print(f"PMID: {pmid} | DOI: {doi}")
                print(f"Title: {title}")
                print(f"Authors: {', '.join(authors)}")
                print(f"Journal: {journal} ({pubdate})")
                print("-" * 40)
except Exception as e:
    print(f"Error: {e}")
```

---

## 2. سكربت استخراج الملخصات للتحقق المفاهيمي (Fetch Script - `efetch`)
**الهدف:** يُستخدم هذا السكربت كخطوة ثانية بعد الحصول على المعرفات المؤكدة (PMIDs). يقوم بالاتصال بقاعدة البيانات لتحميل المحتوى النصي الفعلي لملخص البحث (Abstract). هذه الخطوة إلزامية لتنفيذ قانون "تطابق المفاهيم وعدم الارتجال".

**الكود المرجعي (مثال `fetch_abs.py`):**
```python
import urllib.request
import xml.etree.ElementTree as ET

# ضع هنا المعرفات المستخرجة من السكربت الأول
ids = "41863419,41804021,41793787"
# واجهة الـ efetch لاستدعاء البيانات الكاملة بصيغة XML
url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={ids}&retmode=xml"

try:
    res = urllib.request.urlopen(url).read()
    root = ET.fromstring(res)
    for article in root.findall('.//PubmedArticle'):
        pmid = article.find('.//PMID').text
        title = article.find('.//ArticleTitle').text
        
        # استخراج الملخص وتجميع فقراته
        abstract = ''
        for abstract_text in article.findall('.//AbstractText'):
            abstract += (abstract_text.text or '') + ' '
            
        print(f"PMID: {pmid}")
        print(f"Title: {title}")
        print(f"Abstract: {abstract[:800]}...") # طباعة أول 800 حرف من الملخص
        print("-" * 40)
except Exception as e:
    print(f"Error: {e}")
```

---

## 3. آلية الاستخدام التوجيهية للذكاء الاصطناعي
كلما ورَد في المهام المستقبلية طلب كتابة بحث أكاديمي يتطلب مراجع علمية حقيقية، **يجب على النموذج الذكي (AI) اتباع الآتي**:
1. إنشاء وكتابة هذين السكربتين كملفات بلاحقة `.py` في مسار عمل مؤقت (Workspace/Temp).
2. استدعاء أمر التشغيل (Execute Command) لتشغيل أدوات لغة بايثون مثل `python fetch_abs.py`.
3. قراءة مخرجات الـ (Terminal/Console).
4. ترجمة ونقل المقتطفات والمعلومات المأكدة وحقنها مباشرة في ملف الـ `LaTeX` دون أي نسبة أخطاء أو مواءمة استنتاجية خيالية.


--- نهاية المستند: python_scripts_details.md ---



================================================================================
--- بداية المستند: reference_verification_workflow.txt ---
================================================================================

================================================================================
         آلية التحقق من المراجع الأكاديمية - قواعد ملزمة
         Reference Verification Workflow - Mandatory Rules
================================================================================

تاريخ الإنشاء: 2026-03-30
الغرض: ضمان دقة 100% لكل مرجع أكاديمي يتم استخدامه في الأبحاث

================================================================================
                         المشكلة الأساسية
================================================================================

عند كتابة مراجع أكاديمية، يقوم النموذج بـ:
  1. تخمين أرقام DOI من الذاكرة → غالباً تفتح على ورقة مختلفة تماماً
  2. تخمين أرقام PMID من الذاكرة → غالباً تفتح على ورقة مختلفة تماماً
  3. حتى نتائج البحث على الويب قد تعطي PMID خاطئ

أمثلة حقيقية على المشكلة:
  - PMID 31281488 → كان المفروض Roi 2019 (salivary biomolecules)
                     لكن فتح على: "Knockdown of NEAT1 induces tolerogenic phenotype"
  - PMID 21134227 → كان المفروض Giannobile 2011 (salivary diagnostics)
                     لكن فتح على: "Microbial shift and periodontitis"
  - PMID 32247346 → كان المفروض Meleti 2020 (salivary biomarkers)
                     لكن فتح على: "Impact of Aortic Valve Replacement"
  - PMID 38722247 → كان المفروض Antonelli 2024 (dental caries)
                     لكن فتح على: "Tracing the Untraceables" (COVID-19 Korea)

================================================================================
                    الآلية المعتمدة (3 خطوات إلزامية)
================================================================================

لكل مرجع يتم إضافته للبحث، يجب اتباع الخطوات التالية بالترتيب:

───────────────────────────────────────────────────────────────────────────────
الخطوة 1: البحث بالعنوان على PubMed
───────────────────────────────────────────────────────────────────────────────

  الطريقة:
    - فتح رابط PubMed مع العنوان الكامل بين علامتي تنصيص + اسم المؤلف الأول
    - مثال: https://pubmed.ncbi.nlm.nih.gov/?term="العنوان+الكامل"+المؤلف

  لماذا بالعنوان وليس بالـ PMID؟
    - لأن أرقام PMID من الذاكرة أو البحث العادي قد تكون خاطئة
    - البحث بالعنوان يضمن الوصول للورقة الصحيحة

  في حال عدم وجود الورقة على PubMed:
    - البحث على Google Scholar بالعنوان الكامل
    - فتح صفحة الناشر الفعلية (Elsevier, Springer, MDPI, etc.)

───────────────────────────────────────────────────────────────────────────────
الخطوة 2: قراءة صفحة PubMed واستخراج البيانات
───────────────────────────────────────────────────────────────────────────────

  البيانات المطلوبة من الصفحة (وليس من الذاكرة):
    ✓ العنوان الكامل (كما يظهر في الصفحة)
    ✓ أسماء المؤلفين (كما تظهر في الصفحة)
    ✓ رقم PMID (كما يظهر في الصفحة)
    ✓ رقم DOI (كما يظهر في الصفحة)
    ✓ اسم المجلة (كما يظهر في الصفحة)
    ✓ السنة والمجلد والصفحات

  ممنوع منعاً باتاً:
    ✗ استخدام أي PMID من الذاكرة
    ✗ استخدام أي DOI من الذاكرة
    ✗ تخمين أي رقم لم يظهر في الصفحة المفتوحة

───────────────────────────────────────────────────────────────────────────────
الخطوة 3: التحقق من تطابق العنوان
───────────────────────────────────────────────────────────────────────────────

  المقارنة:
    - عنوان الصفحة المفتوحة يجب أن يطابق الورقة المطلوبة
    - إذا كان العنوان مختلف = المرجع خاطئ → لا تستخدمه

  قاعدة ذهبية:
    "لو مفتحتش الصفحة وقرأت العنوان بعيني = مش متحقق"

================================================================================
                         أمثلة على التطبيق الصحيح
================================================================================

مثال 1: Javaid 2016
  الخطوة 1: بحثت على PubMed بـ "Saliva as a diagnostic tool" + Javaid
  الخطوة 2: الصفحة أظهرت:
    - العنوان: "Saliva as a diagnostic tool for oral and systemic diseases" ✓
    - PMID: 26937373 (من الصفحة)
    - DOI: 10.1016/j.jobcr.2015.08.006 (من الصفحة)
    - المؤلفون: Mohammad A Javaid, Ahad S Ahmed, Robert Durand, Simon D Tran
  الخطوة 3: العنوان مطابق ✓ → يُستخدم

مثال 2: Roi 2019
  الخطوة 1: بحثت على PubMed بـ "A new approach for the diagnosis" + Roi
  الخطوة 2: الصفحة أظهرت:
    - العنوان: "A New Approach for the Diagnosis of Systemic and Oral Diseases
               Based on Salivary Biomolecules" ✓
    - PMID: 30906485 (من الصفحة - وليس 31281488 الخاطئ!)
    - DOI: 10.1155/2019/8761860 (من الصفحة)
    - المؤلفون: Alexandra Roi, Laura C Rusu, Ciprian I Roi, et al.
  الخطوة 3: العنوان مطابق ✓ → يُستخدم

================================================================================
                         صيغة كتابة المرجع في LaTeX
================================================================================

عند كتابة المرجع في ملف .tex:

  1. إذا وُجد DOI على صفحة PubMed:
     \href{https://doi.org/DOI_NUMBER}{DOI: DOI_NUMBER}

  2. إذا لم يوجد DOI لكن يوجد PMID:
     \href{https://pubmed.ncbi.nlm.nih.gov/PMID_NUMBER/}{PubMed: PMID_NUMBER}

  3. إذا لم يوجد على PubMed أصلاً:
     \href{رابط_الناشر_الفعلي}{Available at: رابط_الناشر}

  ممنوع:
     ✗ كتابة DOI من الذاكرة
     ✗ كتابة PMID من الذاكرة
     ✗ تخمين أي رابط

================================================================================
                              ملخص القواعد
================================================================================

  القاعدة 1: لا تخمن أي DOI أو PMID أبداً
  القاعدة 2: ابحث دائماً بالعنوان الكامل على PubMed
  القاعدة 3: استخرج البيانات فقط من الصفحة المفتوحة
  القاعدة 4: تأكد أن عنوان الصفحة يطابق الورقة المطلوبة
  القاعدة 5: إذا لم تجد الورقة → لا تخترع بيانات، ابحث على Google Scholar
  القاعدة 6 (مضافة لاحقاً): الالتزام التام بـ Semantic Mapping. لا تستخدم الفهرسة الرقمية لربط المراجع واسمائها بمفاتيح الـ BibTeX فهذا يؤدي لخلطها تماماً. بدلاً من ذلك اربط المفتاح باسم المؤلف والكلمة المفتاحية (surname + topic).
  القاعدة 7 (مكافحة المبالغة - Anti-Hyperbole): ممنوع تضخيم النتائج في الصياغة (مثل devastating أو entirely). التزم بالعبارات الأكاديمية الموجودة فعلياً في الملخص (مثل significantly associated).

================================================================================


--- نهاية المستند: reference_verification_workflow.txt ---



================================================================================
--- بداية المستند: البروتوكول الخاص LITRATURE REVIEW.md ---
================================================================================

# البروتوكول الخاص LITRATURE REVIEW (بروتوكول مراجعة الدراسات السابقة)

تم إعداد هذا البروتوكول بناءً على التوجيهات الأكاديمية الدقيقة والتعديلات المتفق عليها اليوم في هذه المحادثة لتأسيس وكتابة فصل الدراسات السابقة (Literature Review) لرسالة الماجستير في الإحصاء الرياضي بجامعة الفيوم.

---

## 1. القواعد المنهجية لتأسيس وصياغة المراجعة (Methodological Rules)

### أ. الصدق العلمي المطلق وعدم الكذب (Scientific Truthfulness & Honesty)
* **القاعدة:** يجب أن يكون كل كلام منسوب إلى باحث أو دراسة قد قيل بالفعل بواسطة صاحبها ومستخلصاً مباشرة من ملخص البحث الخاص به (Abstract).
* **الإجراء:** يُمنع تماماً تأليف أو اختراع نتائج علمية أو فرضيات أو نسب رياضيات خاطئة للعلماء. الصدق العلمي والأمانة في النقل هما الأساس.

### ب. إعادة الصياغة الاحترافية (Professional Paraphrasing)
* **القاعدة:** تُمنع المحاكاة الحرفية (Verbatim Copying) لملخصات الأبحاث لتجنب كشف الانتحال العلمي (Plagiarism / Turnitin)، ولكن يُشترط إجراء إعادة صياغة بسيطة ومحكمة تحافظ على المعنى العلمي بدقة.
* **الإجراء:** تحويل الجمل من صيغة المتحدث الجمع/المضارع التي يكتب بها الباحثون ملخصاتهم (مثل: "we introduce", "our model", "in this paper we propose") إلى صيغة الغائب الماضي (مثل: "they introduced", "their model", "in their paper they proposed").

### ج. طول مراجعة الدراسة وتكثيفها (Study Review Length & Compression)
* **القاعدة:** يجب أن تُختصر مراجعة كل دراسة سابقة لفقرة مركزة وموجزة تتراوح بين **4 إلى 5 أسطر** كحد أقصى تحت التنسيق المزدوج (تقريباً 35 إلى 45 كلمة، أو 3 جمل مفيدة فقط: التقديم، الهدف، والنتيجة المحورية، ويُمنع تماماً إضافة أي جمل ربط إنشائية أو عامة في نهاية الفقرة).
* **الهدف:** توفير مساحات كافية ومرونة عالية لإدراج دراسات إضافية يتم جلبها مستقبلاً من قواعد بيانات مثل CrossRef دون تضخيم الأطروحة بلا طائل، وضمان خلو النص من التكرار والإنشاء الركيك.

### د. الاكتفاء باستشهاد فردي واحد للدراسة (Single Citation per Study)
* **القاعدة:** يُمنع حشد مراجع متعددة أو تكرار الاستشهادات داخل نفس الفقرة المراجِعة. يُكتفى بوضع **استشهاد فردي واحد فقط** لكل دراسة سابقة (باستخدام `\citet{key}` في بداية فقرة التمهيد) دون تكرار للاستشهاد في بقية أسطر الفقرة.

### هـ. منع ذكر عناوين الأوراق وأسماء المجلات في المتن (Exclusion of Titles & Journals)
* **القاعدة:** يُمنع تماماً كتابة عناوين المقالات العلمية (سواء كانت بين علامات تنصيص أو مائلة) أو أسماء المجلات العلمية (Journal Names) في الفقرات المراجِعة داخل متن الفصل.
* **الإجراء الأكاديمي:** يُشار فقط إلى اسم المؤلف وعام النشر كفاعِل أو كمرجع رئيسي (مثال: استخدام `\citet{key}` أو `\citep{key}`) لضمان أسلوب أكاديمي راقٍ وسلس.

### و. تنسيق وفصل الفقرات (Review Formatting)
* **القاعدة:** يجب عرض مراجعة كل ورقة بحثية في فقرة مستقلة تماماً تفصلها أسطر فارغة مزدوجة (`\n\n`) لضمان وضوح القراءة والترتيب التنسيقي المنظم للفصل.

### ز. حظر التسريبات والميتاداتا غير الأكاديمية (Exclusion of Non-Academic Metadata)
* **القاعدة:** يُمنع منعاً باتاً ظهور أي بريد إلكتروني للتواصل (e.g., `email@domain.com`)، أو جمل توافر البرمجيات والمواقع (e.g., `Availability: LAMARC is freely available...` or `Contact: ...`)، أو روابط إلكترونية، أو لواحق إدارية، أو بادئات مثل `Abstract Summary:` أو `Summary:` في متن مراجعة الدراسات السابقة.
* **الإجراء:** يجب تصفية وحذف كل هذه الملحقات غير الأكاديمية فوراً من النصوص ليكون الفصل أكاديمياً ورصيناً بالكامل.

### ح. التحقق من صحة أسماء المؤلفين والسنوات (Resolving Authors & Years)
* **القاعدة:** لا يُسمح بوجود مؤلفين باسم `Unknown` أو سنوات بصيغة `N/A` في الاستشهادات أو المراجع.
* **الإجراء:** يجب تصحيح كافة الحقول غير المعرفة في قواعد البيانات المرجعية (`saudi_references.bib` و `saudi_abstracts.json`) وإسنادها إلى مؤلفيها الحقيقيين (مثل تصحيح `unknown2023` إلى `doepp2023` وتحديد المؤلف Manfred Doepp، وتصحيح `unknown2025` إلى `iupac2025` والجهة {IUPAC}).
* **تحديث وتصفية الدراسات القديمة (Replacing Old Studies):** يُمنع منعاً باتاً استشهاد أو مراجعة أي دراسة يرجع تاريخ نشرها إلى ما قبل عام 2018. يجب استبدال جميع الدراسات القديمة (< 2018) بدراسات حديثة وأكاديمية (2018 فأحدث) لضمان حداثة وعصرية المراجع العلمية للرسالة.

---

## 2. المعالجة التقنية والبرمجية للنصوص (Technical & Algorithmic Rules)

لضمان تطبيق هذه القواعد آلياً ومنع أي أخطاء تجميع (Compilation Errors) في نظام LaTeX، تلتزم التعليمات البرمجية بالآتي:

### أ. خوارزمية إعادة الصياغة الآلية (Paraphrasing Algorithm)
يتم تمرير جمل ملخصات الأبحاث عبر دالة برمجية تقوم بالتحويلات التالية باستخدام التعبيرات المنتظمة (Regex):
1. **الضمائر الفاعلة والملكية (Pronouns):**
   * تحويل `We` / `we` إلى `They` / `they`.
   * تحويل `Our` / `our` إلى `Their` / `their`.
   * تحويل `Us` / `us` إلى `Them` / `them`.
   * تحويل `Ours` / `ours` إلى `Theirs` / `theirs`.
2. **الأفعال المساعدة وأزمنة الماضي (Auxiliaries & Verb Tense):**
   * تحويل `they have` إلى `they had`.
   * تحويل `they are` إلى `they were`.
   * تحويل `they will` إلى `they would`.
   * تحويل `they can` إلى `they could`.
   * تحويل الصيغ التامة المضارعة للمجهول `has been / have been` إلى صيغ الماضي البسيط للمجهول `was / were` لتنسيق الأسلوب التاريخي للمراجع.
3. **تغيير زمن أفعال النشر والبحث للمجهول والمعلوم (Verbs):**
   * تحويل الأفعال المضارعة للغائب الجمع (مثل: `introduce`, `propose`, `present`, `study`, `analyze`, `discuss`, `derive`, `define`, `evaluate`, `explore`, `investigate`, `show`) إلى الماضي البسيط (مثل: `introduced`, `proposed`, `presented`, `studied`, `analyzed`, `discussed`, `derived`, `defined`, `evaluated`, `explored`, `investigated`, `showed`).
   * تحويل صيغ الفرد الغائب لغير العاقل المنسوبة للورقة أو البحث (مثل: `this paper/study/work/research/article/manuscript introduces/proposes/...`) إلى صيغة الماضي التملك الأكاديمي (مثل: `their paper/study/work/... introduced/proposed/...`).

### ب. تنظيف الكيانات البرمجية (HTML/XML Entity Cleanup)
* **تصفية الرموز:** إزالة الكيانات الهاربة مثل `&amp;`, `&lt;`, `&gt;` والرموز التعبيرية والتاغات البرمجية مثل `<p>` التي قد تظهر في الملخصات المستوردة من قواعد البيانات.
* **حماية أحرف LaTeX الخاصة:** استبدال الأحرف الخاصة مثل `&` بـ `\&` و `%` بـ `\%` و `#` بـ `\#` و `_` بـ `\_` آلياً لحماية الملف من الفشل أثناء التجميع.

### ج. تطهير اليونيكود والرموز الرياضية والتالفة (Unicode, Math & Mojibake Sanitization)
* **تطهير الرموز الرياضية واليونانية:** يُمنع تماماً استخدام حروف يونانية أو رموز رياضية خام (مثل `σ` أو `∈` أو `⊆`) في المتن خارج بيئة المعادلات الرياضية للاتكس. يجب استبدالها بأسمائها النصية (مثل `sigma`, `in`, `subset of`) لتفادي ظهور مربعات فارغة (Box Characters) في ملف الـ PDF.
* **إزالة الترميز التالف (Mojibake):** إزالة كافة بقايا التفسيرات الخاطئة لترميز UTF-8 كـ Windows-1252 مثل `â€‹` (المسافة الصفرية) والواصلات الملتوية وعلامات الاقتباس الملتوية.
* **استبدال الحروف السيريلية (Cyrillic):** استبدال الحروف السيريلية الشبيهة بالحروف الإنجليزية (مثل `ѐ` U+0450) بالحروف اللاتينية المقابلة لها (مثل `e`).


### ج. تصفية السنوات غير المعرفة (BibTeX Year Cleanup)
* **القاعدة:** لا يُسمح بوجود قيمة غير رقمية مثل `N/A` في حقل السنة (`year`) داخل ملف المراجع `saudi_references.bib` لأنها تتسبب في أخطاء فرز وتجميع في برنامج Biber.
* **الحل الآلي:** يقوم محرك التجميع بفحص ملف البيب تكس وسحب السنوات الرقمية من مفاتيح الاستشهاد (مثل: استخلاص `2025` من `untrau2025`) واستبدال أي قيم `N/A` بها لضمان بناء الببليوغرافيا بشكل سليم 100%.

### د. ربط المراجعات بموضوع العنوان الفرعي تلقائياً (Dynamic Topic Relevance Alignment)
* **القاعدة:** لضمان صلة الفقرات المكتوبة ومناسبتها تماماً للعنوان الفرعي للقسم (Subtitle) الذي تقع تحته، يُمنع استخدام جمل ربط أو تمهيد عامة وموحدة لجميع الأقسام.
* **الحل البرمجي:** تم إدخال نظام خرائط بنيوية (`section_templates`) في برنامج التوليد يقوم بـ:
  1. صياغة جملة التقديم الأولى للورقة (`S0`) باستخدام مصطلحات ومفاهيم مخصصة لموضوع العنوان الفرعي (مثل: "survival analysis" للقسم الأول، "moments and skewness" لقسم العزوم، إلخ).
  2. صياغة جملة الربط النهائية (`S6`) لتربط النتائج الرياضية للورقة المراجعة بخصائص توزيع Odd Kappa-Exponential (OK-E) تحديداً عبر بوابة المفهوم الخاص بالقسم، مما يجعل التمهيد والربط متكاملين وعلميين.

---

## 3. الأوامر التنفيذية للتجميع والبناء (Compilation Commands)

لإعادة توليد الفصول وبنائها بالكامل بصورة خالية من الأخطاء، يتم تشغيل الأوامر التالية بالتتابع داخل مسار العمل:

```powershell
# 1. تشغيل دالة التوليد التلقائي للفصول وتطبيق البروتوكول وإعادة الصياغة
python generate_chapters.py

# 2. تشغيل ملف التجميع التلقائي لبناء مستند LaTeX والروابط والببليوغرافيا
.\compile.bat
```

*يحتوي ملف `compile.bat` على دورة البناء الكاملة:*
1. `xelatex -interaction=nonstopmode main.tex` (المرور الأول لتوليد ملفات التعريف والمؤشرات)
2. `biber main` (تجميع وتدقيق الببليوغرافيا والمراجع)
3. `xelatex -interaction=nonstopmode main.tex` (المرور الثاني لربط المراجع)
4. `xelatex -interaction=nonstopmode main.tex` (المرور الثالث لضبط ترقيم الصفحات والفهرس)

---

## 4. تحديثات هامة لمنع الأخطاء وتكرار الجمل (تحديث يونيو 2026)

بناءً على المشاكل البرمجية والتنسيقية التي تم رصدها وحلها اليوم، يُضاف إلى البروتوكول القواعد الإلزامية التالية:

### أ. الإلغاء التام لجمل الربط والإنشاء (No Filler Endings)
* **القاعدة:** يُمنع منعاً باتاً صياغة أو حقن أي جمل ربط إنشائية أو عامة في نهاية براجرافات مراجعة الدراسات السابقة (مثل جمل الربط التي تحاول ربط كل دراسة بتوزيع OK-E).
* **الإجراء:** تقتصر مراجعة كل ورقة على 3 جمل أكاديمية بحتة (التمهيد، الهدف، النتيجة الفعلية) وتنتهي الفقرة بنتيجة الدراسة الأصلية مباشرة دون أي حشو.

### ب. ضمان ظهور روابط الـ DOI في المراجع (DOI Visibility in References)
* **القاعدة:** نظراً لأن نمط المراجع القياسي `apalike.bst` يتجاهل الحقول الافتراضية `doi` و `url` في ملف الـ `.bib`، يجب إظهار الروابط يدوياً لضمان بقائها نشطة وزرقاء.
* **الإجراء:** يتم حقن رابط الـ DOI في حقل الملاحظة `note` لكل مرجع بالصيغة التالية:
  `note = {DOI: \href{https://doi.org/10.xxxx/yyyy}{10.xxxx/yyyy}}`
  هذا يضمن ظهور الرابط بشكل سليم وقابل للنقر في أي نمط ببليوغرافيا مستخدم.

### ج. الهروب الصحيح لرموز الـ Ampersand في ملف الـ .bib (Safe Ampersand Escaping)
* **القاعدة:** يجب كتابة رمز `&` كـ `\&` في حقول المؤلفين والعناوين والمجلات لمنع انهيار اللاتكس مع خطأ `! Misplaced alignment tab character &`.
* **الإجراء:** يُمنع الاستبدال العادي لـ `&` لكي لا يؤدي إلى هروب مزدوج (Double escaping) مثل `\\&` والذي يسبب أخطاء محاذاة في LaTeX. يجب استخدام تعبير منتظم مع النظر للخلف (Negative Lookbehind):
  `re.sub(r'(?<!\\)&', r'\&', text)`

### د. التصفية المتقدمة للمراجع المتكررة ومسودات ما قبل النشر (Abstract Deduplication)
* **القاعدة:** لا يكفي الفحص بالعنوان أو الـ DOI لمنع التكرار، حيث يمكن جلب نفس البحث كمسودة (Preprint v1) ونسخة نهائية (Preprint v2) بعناوين ومعرفات مختلفة.
* **الإجراء:** يجب تصفية الأبحاث بمطابقة محتوى الملخص (Abstract) من خلال مقارنة أول 100 حرف بعد تنظيفها وتوحيدها آلياً، وحذف المكرر منها قبل إدخالها في قاعدة البيانات.

### هـ. منع تذبذب حلقة ضبط الصفحات (Oscillation Prevention in Tuning Loop)
* **القاعدة:** عند تشغيل عملية الضبط الآلي لعدد الصفحات (Tuning loop) للوصول لـ 105 صفحات، قد يتسبب التعديل بخطوات ثابتة في حدوث تذبذب لا نهائي (مثال: N=206 تعطي 104 صفحات، بينما N=208 تعطي 106 صفحات).
* **الإجراء:** عند رصد تذبذب حول الرقم المستهدف، يجب على الكود اختبار الأرقام البينية (مثل N=207) بدلاً من الاستمرار في التأرجح.

---
**تم اعتماد هذا البروتوكول كوثيقة مرجعية أساسية للعمل الحاضر والمستقبلي في كتابة فصول الأطروحة.**


--- نهاية المستند: البروتوكول الخاص LITRATURE REVIEW.md ---



================================================================================
--- بداية المستند: الدليل الشامل لإنتاج الأبحاث الأكاديمية (Antigravity Agent Research Guide).md ---
================================================================================

# الدليل الشامل لإنتاج الأبحاث الأكاديمية (Antigravity Agent Research Guide)

يُعد هذا الدليل المرجع الأساسي والملزم لـ **Antigravity Agent** في كافة مهام إنتاج الأبحاث الأكاديمية والتقارير العلمية. يهدف الدليل إلى ضمان أعلى مستويات الدقة، الموثوقية، والجودة التقنية، مع القضاء التام على ظاهرة "الهلوسة الأكاديمية" وضمان التوافق البرمجي واللغوي الكامل.

---

## 📖 تعريفات أكاديمية أساسية (يجب الالتزام بها)
- **المتن**: هو عدد الصفحات البحثية الفعلية بدون حساب صفحات الغلاف أو قائمة المراجع.

---

# 🚨 البند رقم 0 (صفر) - التزام استراتيجي إلزامي 🚨
> [!CAUTION]
> **قاعدة البقاء أو الموت الأكاديمي:**
> 1. يُمنع منعاً باتاً البدء في كتابة أو توسيع أي قسم (وخاصة الدراسات السابقة) قبل استخراج (Fetch) ملخصات البحوث (Abstracts) وقراءتها أصلًا. 
> 2. يُحظر تماماً افتراض نتائج الدراسات من العنوان فقط (كافتراض وجود علاقة إيجابية أو تأثير دال إحصائياً). يجب استقاء النتيجة الحرفية من الملخص ونقلها بدقة. تأليف نتائج وهمية لدعم البحث هو تزوير صريح ومرفوض تماماً.
> 3. يجب التأكد من عدم تعارض الاستشهادات.
> 4. **تحييد المراجع المجهولة النتائج (Neutralization):** إذا كان الحصول على الملخص مستحيلاً (كالأبحاث العربية في قواعد مغلقة)، يُمنع اختراع نتائج إيجابية لسياق البحث. يجب إدراجها بأسلوب "تناولت الدراسة"، "هدفت الدراسة الفلانية إلى قياس كذا"، دون ادعاء الوصول لأي استنتاج إحصائي أو رقمي.
> 5. **إلزامية ملف تجميع الملخصات (Verified Abstracts MD):** قبل كتابة أي محتوى بحثي، يجب إنشاء ملف `verified_abstracts_[اسم_المشروع].md` في مجلد المشروع وتجميع جميع الملخصات فيه بتنسيق موحد (عنوان، مؤلفون، سنة، DOI، ملخص كامل). هذا الملف هو **الوثيقة المرجعية الوحيدة** لكتابة الدراسات السابقة؛ كل دراسة غير مدرجة فيه تُعامل كمرجع مجهول النتائج ويُطبق عليها بروتوكول التحييد.
> 6. **آلية السحب الآلي للملخصات (Crossref API Fetching):** عند بدء أي مشروع بحثي، يجب تنفيذ سكريبت Python يسحب الملخصات من Crossref API مع فلتر `has-abstract:true` ويحفظها في ملف الـ MD:
> ```python
> import urllib.request, json, urllib.parse
> url = f"https://api.crossref.org/works?query={urllib.parse.quote('TOPIC')}&select=DOI,title,abstract,author,published&rows=15&filter=has-abstract:true,from-pub-date:2020-01-01"
> req = urllib.request.Request(url, headers={'User-Agent': 'mailto:researcher@university.edu'})
> data = json.loads(urllib.request.urlopen(req, timeout=15).read().decode('utf-8'))
> # تنظيف JATS XML tags واستخراج الملخصات وحفظها في verified_abstracts_*.md
> ```
> **الالتزام بهذا البند يسبق أي خطوة أخرى في هذا الدليل.**

---

## أولاً: بروتوكول التوثيق الأكاديمي الصارم
يُعتبر هذا البروتوكول حجر الزاوية لمنع التزوير العلمي غير المقصود الناتج عن النماذج اللغوية الكبيرة.

### 1. حظر الاستنتاج العشوائي للمراجع
*   **يُمنع منعاً باتاً** صياغة نصوص استنتاجية (Synthesis) وإلحاق مراجع بها بناءً على تشابه العناوين فقط.
*   لا يجوز دعم أي ادعاء محدد (أرقام، نسب مئوية، نتائج تجريبية) ما لم يتم التحقق المباشر من النص الأصلي للمرجع.

### 2. شرط التحقق من الملخص (Abstract Verification)
*   يجب إجراء بحث مباشر للحصول على **الملخص (Abstract)** الخاص بكل ورقة بحثية وقراءته قبل إدراج الاستشهاد.
*   يُسمح بنسبة الأفكار للباحثين فقط إذا كانت مذكورة صراحة في نصوصهم الأصلية.

### 3. دقة الاستشهادات داخل النص (In-text Citations)
*   يجب أن يتطابق محتوى الفقرة تماماً مع تخصص المرجع (مثلاً: لا يُستخدم مرجع عام في فقرة تتحدث عن خوارزمية محددة).
*   الالتزام الصارم بنمط التوثيق المطلوب (APA, IEEE, Harvard, إلخ).

---

## ثانياً: منهجية التحقق من المراجع (سير العمل الثلاثي)
يجب اتباع هذه الخطوات الثلاث لكل مرجع دون استثناء، مع حظر الاعتماد على الذاكرة الداخلية للنموذج.

### الخطوة 1: البحث بالعنوان الكامل
*   يتم البحث في **PubMed** أو **Google Scholar** باستخدام العنوان الكامل بين علامتي تنصيص مع اسم المؤلف الأول.
*   **لماذا؟** لأن أرقام الـ PMID والـ DOI المخزنة في الذاكرة غالباً ما تكون خاطئة أو منزاحة.

### الخطوة 2: استخراج البيانات من المصدر المفتوح
يجب استخراج البيانات التالية مباشرة من صفحة المرجع المفتوحة:
*   العنوان الكامل، أسماء المؤلفين، رقم **PMID**، رقم **DOI**.
*   اسم المجلة، السنة، المجلد، وأرقام الصفحات.

### الخطوة 3: مطابقة العنوان والتحقق
*   يجب التأكد من أن عنوان الصفحة المفتوحة يطابق تماماً الورقة المطلوبة.
*   **القاعدة الذهبية 1:** "إذا لم تفتح الصفحة وتقرأ العنوان بعينك، فأنت لم تتحقق".
*   **القاعدة الذهبية 2 (حظر الكيانات الوهمية للمؤلفين):** يُمنع منعاً باتاً استبدال أسماء مؤلفي البحث بأسماء المجلات أو كلمات وهمية عامة مثل (Researchers / Authors / Education Sciences) في ملف الـ `bib`. يجب استخراج وكتابة الأسماء الحقيقية للمؤلفين، ويعتبر تجاوز ذلك خللاً في الأمانة العلمية ويفسد التوثيق في متن البحث (In-text Citation).

---

## ثالثاً: أتمتة استخراج البيانات والبحث (APIs & Scripts)
لتعزيز الكفاءة، يتم استخدام واجهات البرمجة (APIs) والقواعد العلمية المفتوحة.

### 1. القواعد العلمية الموصى بها
| القاعدة العلمية | نوع البيانات | الميزة الأساسية |
| :--- | :--- | :--- |
| **Crossref** | ميتاداتا شاملة + DOI | أضخم قاعدة بيانات للمعرفات الرقمية عالمياً. |
| **OpenAlex** | فهرس عالمي متكامل | بديل مفتوح ومجاني لـ Scopus و Web of Science. |
| **PubMed** | علوم طبية وحيوية | توفر وصولاً دقيقاً عبر أدوات E-utilities. |
| **arXiv** | علوم الحاسب والفيزياء | الوصول للنصوص الكاملة والملخصات مجاناً. |

### 2. بروتوكول التعامل مع المحتوى العربي
*   بالنسبة لقواعد البيانات العربية مثل **دار المنظومة**، يُفضل استخدام أدوات الأتمتة المتصفحية (Browser Automation) نظراً لتعقيد الوصول عبر API.
*   يجب دائماً جلب الملخص لضمان "تطابق المفاهيم" قبل الحقن في البحث.

---

## رابعاً: المعايير التقنية لإنتاج الملفات (LaTeX & Word)
لضمان إنتاج ملفات PDF و Word عالية الجودة، خاصة باللغة العربية، يجب الالتزام بالمعايير التالية:

### 1. إعدادات محرك LaTeX
*   استخدام محرك **LuaLaTeX** حصراً لدعمه البرمجي المتقدم.
*   تفعيل محرك **Harfbuzz** لتصيير الخطوط العربية بدقة، مما يضمن الاحتفاظ بالخريطة العكسية (Reverse-mapping) للحروف عند التحويل لـ Word.

### 2. الهيكلة الدلالية (Tagged PDF)
*   يجب استخدام تقنية **Tagged PDF** عبر أمر `\DocumentMetadata{testphase={phase-III,tagpdf}}`.
*   هذا يضمن إنشاء شجرة هيكل دلالي (Heading 1, Paragraph, List) يفهمها برنامج Word عند التحويل، مما يمنع تشتت النص في مربعات عشوائية.

### 3. الخطوط والاتجاهات ومعالجة التشوهات
*   **تحذير هام (لمنع تفكك الحروف العربية):** استخدام حزمة `fontspec` مدمجة مع `babel` يتطلب تفعيل محرك `Harfbuzz` حصراً عبر أمر `\babelfont{rm}[Renderer=Harfbuzz]{Amiri}` وليس `\setmainfont` فقط. عدم الالتزام بهذا سيؤدي لظهور نص معكوس وحروف مقطعة.
*   استخدام حزمة `babel` مع خيار `bidi=basic` لضمان الترتيب المنطقي للنصوص (Logical Order) عبر `\usepackage[bidi=basic]{babel}`.

### 4. التوثيق والمراجع (BibLaTeX)
*   عند استخدام `biblatex` مع اللغة العربية، يُفضل استخدام `style=authoryear` أو `numeric` وتجنب `style=apa` لأن الأخير يفتقر لدعم الترجمة الافتراضية للغة العربية مما يسبب ظهور متغيرات برمجية مثل `labelyear` مكان الاستشهادات، أو يُشترط تفعيل `\DeclareLanguageMapping{arabic}{english}` لتدارك المشكلة.
*   يجب ضبط `\DocumentMetadata` بصورة صحيحة مثل `\DocumentMetadata{lang=ar, testphase={phase-III,tagpdf}}` لضمان التوافق الدلالي التام.

---

## خامساً: قائمة التحقق النهائية قبل التسليم
قبل تسليم أي بحث، يجب إجراء مراجعة ذاتية بناءً على الأسئلة التالية:

1.  **هل المراجع حقيقية؟** هل تم التحقق من كل DOI و PMID عبر فتح الرابط الفعلي؟
2.  **هل الادعاءات موثقة؟** هل المعلومة المنسوبة للمؤلف موجودة فعلاً في ملخص بحثه؟
3.  **هل التنسيق سليم؟** هل تم استخدام LuaLaTeX و Harfbuzz لضمان سلامة النص العربي؟
4.  **هل الروابط تعمل؟** هل تم إدراج روابط الـ DOI والـ PubMed بشكل صحيح في ملف LaTeX؟

---

## سادساً: بروتوكول التوسعة الأكاديمية (Content Expansion Protocol)
عند طلب المستخدم **توسيع** بحث قائم أو زيادة عدد صفحاته، يجب الالتزام بالقواعد التالية بصرامة تامة:

### 1. حظر التوسعة بلا استشهادات
*   **يُمنع منعاً باتاً** كتابة فقرات جديدة أو توسيع فقرات قائمة دون إرفاق استشهاد (`\cite{}`) واحد على الأقل بكل فقرة.
*   أي فقرة موسعة بلا مرجع تُعد **خرقاً للأمانة العلمية** وتُعامل كمعلومة ملفقة (Hallucination).

### 2. البحث أولاً ثم الكتابة (Search-First Expansion)
*   **قبل** كتابة أي محتوى موسع، يجب على الـ Agent إجراء بحث جديد في القواعد العلمية (PubMed, Crossref, OpenAlex, Google Scholar) للعثور على مراجع تغطي الموضوع المراد التوسع فيه.
*   يجب اتباع **سير العمل الثلاثي** (الخطوات 1-2-3 من القسم الثاني) لكل مرجع جديد يتم إضافته.
*   لا يجوز كتابة نص موسع ثم البحث عن مرجع لاحقاً لتبريره (Retrofitting).

### 3. تكييف المحتوى مع المراجع لا العكس
*   إذا لم يتوفر مرجع يدعم فكرة معينة مراد التوسع فيها، يجب **تغيير اتجاه المحتوى** بما يتناسب مع ما تقوله المراجع المتاحة فعلاً.
*   الأولوية دائماً للمعلومة الموثقة على الإنشاء الأدبي غير المدعوم.

### 4. تحديث ملف المراجع تلقائياً
*   عند إضافة مراجع جديدة أثناء التوسعة، يجب تحديث ملف الـ `.bib` فوراً بالبيانات الكاملة (المؤلفون الحقيقيون، DOI، PMID، المجلة، السنة).
*   يجب إعادة تجميع (Compile) ملف الـ LaTeX بعد كل جولة توسعة لضمان ظهور المراجع الجديدة في قائمة المراجع النهائية.

### 5. معيار الكثافة الاستشهادية
*   **الحد الأدنى المقبول**: استشهاد واحد لكل فقرة (Paragraph).
*   **المستوى المثالي**: 2-3 استشهادات لكل فقرة في الأقسام العلمية الثقيلة (النتائج، المنهجية، المراجعة الأدبية).
*   الفقرات الوحيدة المعفاة هي فقرات **المقدمة العامة** و**الخاتمة التلخيصية** التي تعيد صياغة ما سبق توثيقه.

> [!WARNING]
> **تحذير:** التوسعة بدون استشهادات تُحوّل البحث الأكاديمي إلى مقال رأي (Opinion Piece) وتفقده قيمته العلمية بالكامل. يجب على الـ Agent رفض أي توسعة لا يستطيع دعمها بمراجع محققة.

---

## سابعاً: حظر التوليد الذاتي للمعرفات والتدقيق المبرمج الإلزامي (Zero-Tolerance for DOI/PMID Hallucination)
نظراً لتعرض النماذج اللغوية (LLMs) لظاهرة "الهلوسة الأكاديمية" حيث تقوم بتركيب عناوين دقيقة نظرياً لأسماء باحثين حقيقيين ثم تضع لها روابط (DOI) أو (URL) تعود في الحقيقة لأبحاث أخرى تماماً (مثل فيزياء بدلاً من طب)، **يُفرض البروتوكول الصارم التالي بشكل قطعي ولا يقبل أي استثناء**:

### 1. المنع المطلق للتوليد من الذاكرة
*   **يُحرم منعاً باتاً** كتابة أي رقم DOI أو PMID أو استنتاج رابط URL لمجلة علمية من الذاكرة الداخلية للنموذج أثناء بناء ملف `references.bib`.
*   مسموح فقط باستخدام المعرفات التي تم جلبها "حرفياً" نتيجة بحث مباشر (عبر `search_web` أو استعلام API).

### 2. التدقيق المبرمج الإلزامي (Programmatic Audit Pipeline)
*   **مرحلة ما قبل الاعتماد:** يُمنع تسليم أو إنهاء أي ملف `references.bib` للمستخدم قبل كتابة وتشغيل **سكربت برمجي (Python Script)** مثل `verify_bib.py` يقوم بالاتصال بقاعدة **CrossRef** أو **PubMed API**.
*   يجب أن يقوم السكربت بتمرير كل "عنوان بحث" تم كتابته، ويستقبل الرد من السيرفر ليُطابق العناوين. 
*   في حال عودة السكربت باختلاف بين العنوان المطلوب والعنوان الموجود على الرابط، **يُعتبر المرجع مُهلوساً (Hallucinated) ويجب حذفه تماماً واستبداله فوراً** بمرجع حقيقي موثق بالبحث المباشر.

### 3. الصراحة المطلقة مع المستخدم
*   في حال عدم القدرة على سحب الأبحاث أو فشل الوصول للروابط بسبب أمن الخوادم (Cloudflare وغيرها)، يجب إبلاغ المستخدم فوراً بدوام وتجنب "تأليف" بدائل بهدف إرضائه شكلياً. الجودة الأكاديمية والنزاهة أهم ألف مرة من ملء الفراغات.

---

> [!IMPORTANT]
> **ملاحظة ختامية:** يُعد الكذب الأكاديمي (نسب معلومة لمؤلف لم يقلها أو استخدام رابط وهمي) خطأً فادحاً يؤدي لرفض العمل بالكامل. الصدق الأكاديمي والشفافية في حال عدم وجود مرجع هما الأولوية القصوى.

---

## ثامناً: مكافحة المبالغة اللغوية والتزم النبرة الصارمة (Anti-Hyperbole Policy)
**تم إضافة هذا البند في أبريل 2026**
عند محاولة إطالة النص الأكاديمي، يُمنع تماماً استخدام الكلمات الانفعالية أو المبالغ فيها التي تحرف المعنى الأصلي لنتائج الدراسات.
*   **أمثلة محظورة:** `entirely`, `completely`, `massively`, `devastating`, `staggering`.
*   **البديل الصحيح:** الالتزام بالصياغة الإحصائية مثل `significantly`, `positively associated`, `demonstrated a correlation`.
*   **كيفية الإطالة:** يمكن زيادة طول البحث حصراً عن طريق إضافة "التفاصيل المنهجية" (مثل: حجم العينة، موقع الدراسة، اسم الأداة الإحصائية) الموجودة في الملخص الفعلي.

## تاسعاً: الربط الدلالي لمفاتيح BibTeX (Semantic Citation Mapping)
**تم إضافة هذا البند في أبريل 2026**
تم منع الربط التسلسلي (Positional Mapping) منعاً باتاً لمنع تداخل مفاتيح الاستشهاد. 
*   **الخطأ المحظور:** `bib[keys[i]] = abstracts[i]` (هذا أدى مسبقاً لإسناد 25 مرجعاً لمؤلفين خاطئين).
*   **الإجراء الإلزامي:** يجب استخدام الربط الدلالي عند توليد ملف المراجع؛ أي البحث عن كل ورقة باستخدام **`اسم المؤلف الصحيح` + `الكلمة المفتاحية`** قبل تعيين المفتاح `\cite{}` لها.
*   **قائمة التحقق:** يجب دائماً تشغيل سكريبت `audit_citations.py` (أو ما يعادله) قبل الـ Compilation للتأكد أن اسم المفتاح في Text (مثل `sup_zhang`) يطابق اسم المؤلف الفعلي في المرجع (Zhang).



# =====================================================================
# تحديث هام جداً (مايو 2026): إصلاحات حرجة لمشاكل اللاتيكس وتحويل الوورد
# =====================================================================

## 1. تحويل ملف اللاتيكس إلى وورد
- **يمنع منعاً باتاً استخدام Pandoc** لتحويل الأبحاث العربية إلى وورد، لأنه يدمر الفهرس والعناوين ويفسد اتجاه الهوامش.
- **الحل**: استخدم دائماً السكربت المخصص بمكتبة python-docx. عند استخراج العناوين برمجياً، احذر من مسح أكواد اللاتيكس عبر Regex قبل استخراج النص الموجود بين الأقواس {} أولاً.

## 2. مشاكل المراجع (Biber) وظهور المرجع فارغاً
- **خطأ الفواصل في المؤلفين**: إذا ظهر المرجع فارغاً <empty citation>، فإن السبب الأبرز هو وجود فواصل (,) بين أسماء المؤلفين في ملف .bib. يجب دائماً استخدام كلمة nd للفصل بين المؤلفين، وأي فاصلة ستجعل البرنامج يتخطى المرجع تماماً.

## 3. الأقواس المقلوبة والنصوص الإنجليزية داخل اللاتيكس العربي
- **منع استخدام \LR{}**: استخدام هذا الكود لتغليف الكلمات الإنجليزية أو المراجع داخل فقرة عربية يؤدي إلى قلب الأقواس (تظهر معكوسة).
- **الحل الجذري**: **استخدم دائماً وأبداً \textenglish{...}** بدلاً من \LR{} لتغليف أي نص إنجليزي أو مرجع \parencite لضمان ظهور الأقواس واتجاه النص بشكل سليم 100%.




# =====================================================================
# تحديث (مايو 2026): منهجية صياغة الدراسات السابقة والتعامل مع الملخصات
# =====================================================================

## الأمانة الأكاديمية وصياغة المراجع (Zero Plagiarism)
- **منع النسخ الحرفي (No Verbatim Copying):** يمنع تماماً نسخ الملخصات (Abstracts) أو ترجمتها حرفياً ووضعها في البحث. هذا يضعف البحث ويزيد من نسبة الاقتباس (Plagiarism).
- **منهجية التوظيف الأكاديمي (Contextual Synthesis):** يجب قراءة وفهم الـ (Abstract) والنتيجة الأساسية للباحث، ثم **توظيف** هذه النتيجة لخدمة سياق الفقرة أو الفصل الحالي. 
- **مثال تطبيقي:** إذا كان عنوان البحث يتحدث عن ضريبة الشركات في فيتنام، فلا تقتصر على سرد النتيجة، بل اربطها بسياق (الاستقرار الضريبي في الاقتصادات الناشئة) كدليل عملي، مع الحفاظ الصارم على صحة المتغيرات (فيتنام، ضريبة الشركات، الاستثمار الأجنبي المباشر) لضمان دقة الاستشهاد وتجنب التقول (Hallucination).



--- نهاية المستند: الدليل الشامل لإنتاج الأبحاث الأكاديمية (Antigravity Agent Research Guide).md ---



================================================================================
--- بداية المستند: تعليمات ملف اللاتكس.txt ---
================================================================================

"Generate a LaTeX document using LuaLaTeX and Babel with bidi=basic. You MUST include \DocumentMetadata{testphase={phase-III,tagpdf}, pdfstandard=A-2u, lang=ar} at the very beginning. Use the Amiri font with Renderer=Harfbuzz. Ensure all Arabic text is stored in Logical Order for perfect Word conversion and Copy/Paste stability."


--- نهاية المستند: تعليمات ملف اللاتكس.txt ---



================================================================================
--- بداية المستند: تعليمات هامة اخري لملف اللاتكسس.txt ---
================================================================================

# التقرير المفصل: التحول الجذري في بناء ملفات PDF لدعم التحويل إلى Word (بيئة LuaLaTeX)

> [!NOTE]
> هذا التقرير هو شرح موسع وشامل للتقنيات والآليات المتقدمة التي تم استخدامها داخل بيئة `LaTeX` لضمان الحصول على ملف `PDF` متوافق بنسبة 100% مع خوارزميات الاستخراج الخاصة بـ Microsoft Word، خصوصاً للنصوص العربية المعقدة وثنائية اللغة.

---

## 1. جوهر المشكلة: لماذا تفشل ملفات الـ PDF التقليدية في التحول إلى وورد؟

تاريخياً، صُمم نسق `PDF` (Portable Document Format) ليكون **مُحركاً للطباعة الرقمية** وليس **مُتتبعاً للمحتوى المنطقي**.
بمعنى آخر، الـ PDF التقليدي يتعامل مع الصفحة كلوحة رسم (Canvas)؛ فهو يضع الحرف "م" عند الإحداثي السيني والصادي (X, Y)، ثم يضع الحرف "ح" بجانبه، وهكذا.
بالنسبة للقارئ البشري، يبدو النص متصلاً وواضحاً (محمد).
ولكن بالنسبة للحاسوب (أو برنامج Word)، هو مجرد مجموعة من الأشكال الهندسية المتناثرة على الصفحة بدون أي رابط هيكلي أو دلالي.

وهنا تبرز المشاكل الثلاث الكبرى للنصوص العربية:
1. **الترتيب البصري مقابل الترتيب المنطقي**: يتم وضع الحروف من اليسار لليمين بصرياً حتى لو كانت عربية.
2. **فقدان خريطة اليونيكود (Unicode)**: يتم دمج الحروف معاً برسمة واحدة (Ligatures) ولا يعرف الحاسب أصل الحروف.
3. **غياب الهيكل المستندي**: لا يوجد فرق في كود الـ PDF بين العنوان، والفقرة، والقائمة. كلها مجرد حروف متناثرة.

إليك تفصيلاً لكيفية حل كل مشكلة من هذه المشاكل الثلاث:

---

## 2. محرك التصيير `Harfbuzz`: عبقرية قراءة الخطوط وحل التشابك

الكثير من مشاكل التحويل كانت بسبب اختيار محرك خطوط عتيق. عند إعداد `LaTeX` لاستخدام محرك `Harfbuzz` (عن طريق أمر `Renderer=Harfbuzz` مع حزمة `fontspec`)، قمنا بثورة حقيقية في رسم الحروف.

> [!TIP]
> محرك `Harfbuzz` هو المعيار الذهبي المفتوح المصدر عالمياً والذي تعتمد عليه متصفحات مثل Google Chrome وبرامج مثل Adobe InDesign لتصيير (Shaping) النصوص المعقدة.

### كيف يحل المشكلة؟
عندما تُكتب كلمة مثل "الله" أو "لإدارة"، يقوم محرك الخط بدمج الحروف لإنشاء شكل جمالي أو مركب. المحركات القديمة (مثل المحركات القديمة في LuaTeX) كانت تعتمد أحياناً على استبدال الحروف الأصلية بحروف أخرى وهمية للوصول للشكل المطلوب.
عندما يقوم `Word` بتحويل الملف، يقرأ هذه الحروف الوهمية فينتج عنها **مربعات فارغة** أو أحرف غريبة.

أما موتور **`Harfbuzz`** فيقوم بعمليتين في وقت واحد:
1. يرسم الشكل المعقد والجميل للحرف (Ligature).
2. **يحتفظ بالخريطة العكسية (Reverse-mapping)**: يترك ملاحظة مخفية تقول لملف الـ PDF: "هذا الشكل الهندسي المعقد هنا هو في الأصل عبارة عن حرفي (ل + أ)".
بالتالي، عندما يقوم برنامج Word بتحويل الملف، فإنه يقرأ الملاحظة المخفية، ويعيد بناء النص العربي بدقة تامة ويحتفظ بكل حرف بشفرته الأصلية (Unicode).

---

## 3. الترتيب المنطقي ثنائي الاتجاه: Babel و `bidi=basic`

النصوص العربية تُقرأ من اليمين إلى اليسار (RTL). قديماً، لتحقيق ذلك في بيئة `LaTeX` بدون دعم كامل، كانت بعض المحركات تقوم بقلب الحروف برمجياً (Mirroring) أو ترتيبها عكسياً في تدفق بيانات الملف (Data Stream) لتظهر صحيحة على الشاشة.

> [!WARNING]
> في الترتيب البصري القديم، كلمة "مرحباً" تُسجل في باطن الملف كـ "اً ب ح ر م". يبدو شكلها صحيحاً لك، ولكن عند النسخ، يتم استخراجها معكوسة ومتقطعة!

### كيف يحل المشكلة؟
باستخدام حزمة `babel` مع تحديد خاصية `bidi=basic` بالاعتماد على محرك `LuaLaTeX`، نحن نفعل خوارزمية **الترتيب ثنائي الاتجاه (BiDi Algorithm)** القياسية الخاصة بـ Unicode.
- النص في كود المصدر يُحفظ كـ (م ر ح ب اً).
- يظل محفوظاً في قلب ملف الـ PDF كـ (م ر ح ب اً) بترتيبه المنطقي الطبيعي (Logical Order).
- ويتكفل محرك المتصفح أو قارئ الـ PDF وحده بمهمة عرضه على الشاشة من اليمين لليسار.

**النتيجة**: عند التظليل لمحاولة نسخ النص، أو عند إدخال الملف إلى منصة Microsoft Word، يتم استخراج النص من جذوره، فيقرؤه الـ Word بترتيب صحيح 100% دون كلمات متقطعة أو أسطر معكوسة، ويدرك بسهولة أماكن تداخل الكلمات الإنجليزية داخل النص العربي.

---

## 4. ثورة الهيكلة الذكية: تقنية الـ Tagged PDF (المستند الدلالي)

هذه هي القطعة الأهم من اللغز، والتي بدأت `LaTeX` أخيراً بدعمها بقوة في السنوات الأخيرة (عبر مشروع LaTeX3).

في السابق، عندما تضع عنواناً كبيراً، محرك `LaTeX` يكتفي بتكبير الخط وجعله عريضاً. لكنه لا يُخبر الـ PDF أن هذا "عنوان". الـ Word عندما يقرأ المستند، يحاول أن يٌخمن (Heuristic Guessing): يرى خطاً كبيراً فيفترض أنه عنوان، ويرى مسافة بيضاء فيفترض أنها بداية فقرة جديدة أو انتقال لعمود آخر، مما ينتج عنه ملف Word مليء بالجداول الوهمية ومربعات النصوص (Textboxes) المتناثرة التي يستحيل التعديل عليها أو ترتيبها.

### كيف يحل المشكلة؟
الأمر الذي تم استخدامه في بداية الملف `\DocumentMetadata{testphase={phase-III,tagpdf}}` يقوم بإنشاء ما يسمى بـ **شجرة الهيكل الدلالي (Document Structure Tree)** خلف الكواليس.
- بدلاً من طباعة النص فقط، يُغلف النظام العنوان بوسم (Tag) مخفي اسمه `<H1>`.
- يُغلف الفقرة العادية بوسم `<P>`.
- يربط القوائم النقطية بعلامات `<List>` و `<LI>` لتوضيح أن هذه ليست مجرد نقاط بل أجزاء متصلة من قائمة واحدة.

**النتيجة المبهرة**: محول الـ Word يتوافق مع هذه العلامات بشكل ممتاز! بدلاً من التخمين، يقوم المحول بقراءة الشجرة الدلالية ويترجمها فوراً إلى أدوات Word المقابلة.
ينتج عن ذلك مستند Word "نظيف"، حيث الفقرات هي فقرات فعلية في الوورد (تتدفق بسلاسة مع تعديل هوامش الصفحة وتغيير حجم الخط)، والعناوين تم تصنيفها كـ `Heading 1` و `Heading 2`، وليست مجرد كلمات بخط عريض، مما يجعل الملف أسهل بكثير في المراجعة وفي العمل الأكاديمي.

---

## 5. اختيار خط "Amiri": ضرورة تقنية قبل أن تكون جمالية

قد تتساءل: لماذا وقع الاختيار تحديداً على خط **Amiri** (الأميري) بدلاً من أي خط عربي آخر (مثل Arial التقليدي أو Simplified Arabic)؟

السبب يتجاوز الشكل الجمالي الكلاسيكي، ويمس صميم نجاح عملية التحويل وتصيير النصوص:
1. **دعم استثنائي لليونيكود (Unicode Compliance)**: خط الأميري مبني برمجياً ليدعم أحدث معايير اليونيكود. هذا يجعله متوافقاً بشكل أصيل مع محرك `Harfbuzz`. كل حرف مركب له مرجعية مقابلة سليمة في خريطة اليونيكود، فلا تضيع الحروف أو تتحول لمربعات فارغة عند محاولة الـ Word قراءتها.
2. **برمجة متطورة لـ OpenType (OTF)**: يحتوي الخط على جداول تقنية واسعة بداخل ملف الخط نفسه لترتيب الحركات والمشابكات (Ligatures) بشكل هندسي دقيق. هذا يعطي `LuaLaTeX` قوالب جاهزة لرسم الحركات (الفتحة، الكسرة، وتداخل الحروف) بطريقة لا تعيق محرك الـ Word عن تفكيك الكلمات واستخراجها ككلمة صحيحة.
3. **التصميم الأكاديمي للطباعة**: الخط مُصمم ليطبع بشكل مريح للكتب والمقالات العلمية المطولة. فهو يوفر توازناً مثالياً بين المتطلبات البرمجية للكمبيوتر، والمتطلبات الجمالية التي يحتاجها القارئ، خصوصاً عند تداخل الكلمات الإنجليزية ذات الخطوط اللاتينية مع النص العربي.

---

## 6. الخلاصة والعائد النهائي على المشروع

إن استخدام التوليفة التكنولوجية المختارة (محرك `LuaLaTeX` لتشغيل شفرات الـ Lua المتقدمة + حزمة `Babel` لضبط الاتجاهات + محرك `Harfbuzz` لتصيير الخطوط + أمر `Metadata/Tagpdf` لبرمجة الهيكلة) ينقل المشروع من مجرد "صورة" لملف طباعة أعمى، إلى **مستند إلكتروني فائق الذكاء ومُهيكل (Structured PDF)**.

هذا המزيج يزيل العبء تماماً من محاولة تصحيح الـ Word يدوياً بعد تحويله، وينهي وإلى الأبد كابوس النسخ المعكوس للغة العربية ومربعات النصوص العشوائية (Text boxes) التي تظهر عادة عند التعامل مع الملفات العلمية المليئة بالتركيبات المعقدة بين اللغتين العربية والإنجليزية.

---

## 7. فخ التجميع (Compilation Bug): الربط الدلالي مقابل الرقمي للمراجع (تحديث أبريل 2026)

أثناء بناء ملف `references_full.bib` وإدراج المراجع في النص عبر أوامر `\cite{}`، وقعنا سابقاً في خطأ كارثي أدى لإفساد 25 مرجعاً دفعة واحدة: **الاعتماد على الربط التسلسلي (Positional Mapping)**. 

### المشكلة:
بدلاً من تسمية كل مرجع بناءً على هوية البحث (مثل `\cite{Zhang2026_Sleep}` للبحث الخاص بـ Zhang)، قامت السكربتات بربط المراجع بترتيبها الرقمي في المصفوفة (`abstracts[i] -> keys[i]`). ما حدث هو انزياح للترتيب، فأصبح اسم الباحث في المتن مختلفاً تماماً عن اسم الباحث الذي يظهر في صفحة المراجع (مثال: الإشارة لدراسة عن النوم ووضع اسم باحث في علم الأعصاب!).

### الحل الإخباري والتقني (Semantic Mapping):
1. **منع الأرقام التسلسلية:** يُمنع توليد مراجع `BibTeX` اعتماداً على مواقعها في الملف.
2. **الربط المباشر باسم المؤلف الأول:** يجب إجبار السكربت أو الـ Agent على قراءة (Abstract) والبحث داخله عن اسم المؤلف، ثم تعيين المفتاح `\cite{Surname_Year}` بشكل مباشر لدعم التناغم الدلالي. 
3. **التوثيق الدقيق للملفات الضخمة:** في المستندات التي تتخطى 50 مرجعاً (كما في مراجعات الأدب Literature Reviews)، أداة `audit_citations.py` أو ما يشابهها أصبحت **إجبارية** قبل المرحلة النهائية للتأكد من ربط كل مفتاح במؤلفه الصحيح.


--- نهاية المستند: تعليمات هامة اخري لملف اللاتكسس.txt ---



================================================================================
--- بداية المستند: تقرير تقني_ استخراج البيانات من دار المنظومة وقواعد البيانات الأكاديمية.md ---
================================================================================

# تقرير تقني: استخراج البيانات من دار المنظومة وقواعد البيانات الأكاديمية

يستعرض هذا التقرير الجدوى التقنية لاستخراج المراجع الأكاديمية من **دار المنظومة** وقواعد بيانات عالمية أخرى، مع مقارنة الآليات المتاحة لضمان دقة البيانات وتجنب "الهلوسة الأكاديمية".

---

## 1. دار المنظومة (Dar Al-Mandoomah)

تُعد دار المنظومة المصدر الأهم للمحتوى الأكاديمي العربي، ولكنها تختلف تقنياً عن PubMed في طرق الوصول:

### التحديات والحلول التقنية:
*   **غياب API عام:** لا توفر دار المنظومة واجهة برمجة تطبيقات (API) مفتوحة للجمهور مثل PubMed. الوصول يعتمد عادةً على اشتراكات المؤسسات (IP-based) أو حسابات المستخدمين.
*   **بروتوكولات المكتبات:** تدعم المنظومة بروتوكولات مثل **Z39.50** و **OAI-PMH** لتبادل الميتاداتا مع فهارس المكتبات العالمية. يمكن استخدام مكتبات بايثون مثل `PyZ3950` للاتصال بها إذا توفرت بيانات الخادم (Host/Port).
*   **الأتمتة عبر المتصفح (Web Scraping):** في حال عدم توفر API، يمكن استخدام تقنيات الأتمتة (مثل Selenium أو Playwright) لمحاكاة عملية البحث واستخراج البيانات، ولكن هذا يتطلب التعامل مع أنظمة الحماية وتسجيل الدخول.

---

## 2. قواعد بيانات عالمية بديلة (دعم كامل للـ API)

يمكن العمل على عدة قواعد بيانات في آن واحد لتعزيز شمولية البحث. الجدول التالي يوضح أهم القواعد التي تدعم الأتمتة:

| قاعدة البيانات | نوع الوصول (API) | المكتبة المقترحة في Python | المميزات |
| :--- | :--- | :--- | :--- |
| **Scopus** | REST API (Elsevier) | `pybliometrics` | تغطية هائلة، ميتاداتا دقيقة جداً. |
| **IEEE Xplore** | REST API | `requests` (Direct API) | تخصص دقيق في الهندسة والتكنولوجيا. |
| **Crossref** | Open API | `habanero` | مجانية تماماً، ممتازة لجلب الـ DOI والميتا-داتا. |
| **arXiv** | Open API | `arxiv` | الوصول للنصوص الكاملة في الفيزياء والرياضيات وعلوم الحاسب. |
| **Semantic Scholar** | REST API | `semanticscholar` | تعتمد على الذكاء الاصطناعي في تصنيف المراجع. |

---

## 3. هيكلية السكربت الموحد (Multi-Source Fetcher)

لتحقيق هدفك في العمل على أكثر من قاعدة بيانات، نقترح تطوير "محرك بحث موحد" (Aggregator) يتبع الهيكلية التالية:

```python
import requests

class AcademicFetcher:
    def __init__(self, api_keys):
        self.keys = api_keys

    def search_pubmed(self, query):
        # الكود الموجود في ملفك (esearch + efetch)
        pass

    def search_crossref(self, query):
        url = f"https://api.crossref.org/works?query={query}&rows=5"
        response = requests.get(url).json()
        # استخراج العناوين والـ DOI
        return response['message']['items']

    def search_mandoomah_meta(self, query):
        # محاكاة البحث أو استخدام بروتوكول Z39.50
        # يتطلب بيانات دخول مؤسسية
        pass

# آلية التنفيذ:
# 1. استقبال الكلمات المفتاحية.
# 2. تشغيل البحث في جميع القواعد بالتوازي.
# 3. تنقية النتائج المكررة بناءً على الـ DOI أو العنوان.
# 4. التحقق من الملخصات (Abstracts) لضمان "تطابق المفاهيم".
```

---

## 4. التوصيات النهائية

1.  **للمحتوى العربي (دار المنظومة):** الأفضل هو استخدام أدوات الأتمتة (Browser Automation) داخل بيئة Manus للوصول للنتائج، نظراً لتعقيد الوصول عبر API.
2.  **للمحتوى العالمي:** دمج **Crossref** مع **PubMed** يعطي أفضل تغطية مجانية وموثوقة للـ DOI.
3.  **قانون "تطابق المفاهيم":** يجب دائماً جلب الملخص (Abstract) من المصدر الأصلي قبل الحقن في ملف LaTeX، وهو ما تدعمه جميع القواعد المذكورة أعلاه.

**الخلاصة:** نعم، يمكن العمل على أكثر من قاعدة بيانات بنفس الكيفية، بل ويفضل ذلك لضمان أعلى جودة أكاديمية.


--- نهاية المستند: تقرير تقني_ استخراج البيانات من دار المنظومة وقواعد البيانات الأكاديمية.md ---



================================================================================
--- بداية المستند: دليل القواعد العلمية ذات واجهات البرمجة (APIs) المجانية والمفتوحة.md ---
================================================================================

# دليل القواعد العلمية ذات واجهات البرمجة (APIs) المجانية والمفتوحة

يوفر هذا الدليل قائمة شاملة بالقواعد الأكاديمية التي تتيح الوصول لبياناتها برمجياً بشكل مجاني، مما يسمح بأتمتة استخراج المراجع والملخصات (Abstracts) بدقة عالية.

---

## 1. القواعد العلمية المفتوحة (بدون مفتاح API أو قيود معقدة)

تعتبر هذه القواعد الأسهل في الدمج مع سكربتات بايثون نظراً لسياساتها المفتوحة:

| القاعدة العلمية | نوع البيانات | المتطلبات التقنية | المميزات |
| :--- | :--- | :--- | :--- |
| **Crossref** | ميتاداتا شاملة + DOI | لا يتطلب مفتاح (يفضل إضافة بريد إلكتروني) | أضخم قاعدة بيانات للمعرفات الرقمية (150M+ سجل). |
| **arXiv** | علوم الحاسب، الفيزياء، الرياضيات | مفتوح تماماً (Atom/XML) | الوصول للنصوص الكاملة والملخصات مجاناً. |
| **OpenAlex** | فهرس عالمي متكامل | لا يتطلب مفتاح (يوجد "Polite Pool" للملتزمين) | بديل مفتوح المصدر لـ Scopus و Web of Science. |
| **DataCite** | بيانات الأبحاث والرسائل | مفتوح تماماً (JSON) | ممتاز لجلب بيانات الأبحاث التي تحتوي على مجموعات بيانات. |
| **Unpaywall** | الأبحاث المفتوحة (Open Access) | يتطلب بريد إلكتروني فقط | يركز على جلب روابط الـ PDF القانونية والمجانية. |

---

## 2. قواعد تتطلب تسجيلاً بسيطاً (Free Tier)

توفر هذه القواعد وصولاً مجانياً ولكن بحدود معينة لعدد الطلبات:

*   **Semantic Scholar API:** محرك بحث مدعوم بالذكاء الاصطناعي. يوفر ملخصات دقيقة جداً وتحليلاً للاقتباسات. (يسمح بـ 100 طلب كل 5 دقائق مجاناً).
*   **CORE API:** أكبر تجميع للأبحاث مفتوحة المصدر في العالم. يتطلب مفتاح API مجاني للوصول للملخصات والنصوص الكاملة.
*   **PubMed (E-utilities):** (القاعدة التي تستخدمها حالياً) توفر وصولاً واسعاً للمجال الطبي والحيوي.

---

## 3. أمثلة برمجية لاستخراج البيانات (Python)

### مثال 1: استخراج ملخص بحث باستخدام Crossref
```python
import requests

def fetch_crossref_abstract(doi):
    url = f"https://api.crossref.org/works/{doi}"
    # إضافة البريد الإلكتروني يضعك في المسار السريع (Polite Pool)
    params = {'mailto': 'your-email@example.com'}
    
    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        item = data.get('message', {})
        title = item.get('title', ['No Title'])[0]
        abstract = item.get('abstract', 'No Abstract Available')
        return title, abstract
    return None, None

# تجربة السكربت
title, abstract = fetch_crossref_abstract("10.1038/s41586-020-2003-x")
print(f"Title: {title}\nAbstract: {abstract}")
```

### مثال 2: البحث في OpenAlex (البديل المفتوح لـ Scopus)
```python
def search_openalex(query):
    url = f"https://api.openalex.org/works?search={query}"
    response = requests.get(url)
    results = response.json().get('results', [])
    
    for paper in results[:3]: # عرض أول 3 نتائج
        print(f"Title: {paper.get('display_name')}")
        print(f"DOI: {paper.get('doi')}")
        print("-" * 20)

search_openalex("artificial+intelligence+in+medicine")
```

---

## 4. نصائح تقنية للأتمتة
1.  **الالتزام بالأدب البرمجي (Etiquette):** دائماً أضف بريدك الإلكتروني في الـ Header أو كـ Parameter؛ هذا يضمن عدم حظر الـ IP الخاص بك ويوفر لك سرعة استجابة أعلى.
2.  **توحيد البيانات:** استخدم الـ DOI كمعرف رئيسي لدمج النتائج من عدة قواعد بيانات (مثلاً: ابحث في Crossref لجلب الـ DOI، ثم استخدم OpenAlex لجلب الملخص).
3.  **تجنب الهلوسة:** الاعتماد على هذه الـ APIs يضمن أن الأرقام والتواريخ والملخصات حقيقية 100% ومستمدة من قاعدة البيانات مباشرة.

**الخلاصة:** للعمل المجاني والمفتوح، أنصح بالبدء بدمج **Crossref** و **OpenAlex** مع **PubMed** للحصول على تغطية أكاديمية شاملة وموثوقة.


--- نهاية المستند: دليل القواعد العلمية ذات واجهات البرمجة (APIs) المجانية والمفتوحة.md ---


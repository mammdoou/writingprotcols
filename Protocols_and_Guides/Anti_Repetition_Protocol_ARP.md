# بروتوكول منع التكرار في التوليد الأكاديمي التلقائي
## Anti-Repetition Protocol for Automated Academic Text Generation (ARP)

**الإصدار:** 1.0  
**التاريخ:** 2026-07-21  
**المؤلف:** تم استخلاصه من تجربة V14 لرسالة ياسمين منصورة  
**الحالة:** ✅ مُصادَق عليه — مُطبَّق ومُختبَر بنجاح (510 جملة، 0 تكرار)

---

## 1. المشكلة الجذرية (Root Cause)

عند توليد نص أكاديمي طويل (100+ صفحة) باستخدام **pools من الجمل المُعدة مسبقاً**، يحدث تكرار حتمي عندما:

| السبب | المثال | النتيجة |
|-------|--------|---------|
| عدد الجمل في الـ Pool **أقل** من عدد الفقرات المطلوبة | Pool = 5 جمل، فقرات = 8 | كل جملة تتكرر ~2 مرة |
| استخدام **Prime-Step Rotation** بدون tracking | `LEGAL[(idx * 11) % 15]` | نفس الجملة تظهر 10 مرات |
| **Pools مشتركة** بين أقسام مختلفة | DEPTH, LEGAL, CONCLUSION تُستخدم في كل الفصول | تكرار هائل عبر المستند |
| **عدم وجود فحص آلي** بعد التوليد | لا duplicate check | المشكلة تُكتشف متأخراً |

### الفشل النموذجي (V11):
```
Pool DEPTH: 15 جملة
Pool LEGAL: 15 جملة  
Pool CONCLUSION: 12 جملة
فقرات الباب الأول: 118 فقرة

النتيجة: 76 جملة مكررة (بعضها 10 مرات!)
```

---

## 2. القواعد الإلزامية (Mandatory Rules)

### القاعدة ١: حجم الـ Pool ≥ عدد الفقرات المستهدفة

```
❌ خطأ:   Pool "تجربة_المانيا" = 5 جمل → مخصص لـ 8 أوراق
✅ صحيح:  Pool "تجربة_المانيا" = 8 جمل → مخصص لـ 8 أوراق
```

**القاعدة الذهبية:**
```
len(pool) >= عدد الأوراق المخصصة للموضوع
```

### القاعدة ٢: التتبع العالمي (Global Tracking)

كل جملة تُستخدم مرة واحدة **عبر كامل المستند** وليس فقط داخل القسم:

```python
_used_thematic = set()  # تتبع عالمي

def get_unique_sentence(pool, idx):
    ti = idx % len(pool)
    attempts = 0
    while pool[ti] in _used_thematic and attempts < len(pool):
        ti = (ti + 1) % len(pool)
        attempts += 1
    _used_thematic.add(pool[ti])
    return pool[ti]
```

### القاعدة ٣: البناء التركيبي (Compositional Construction)

بدلاً من جمل كاملة مُعدة مسبقاً، اِبنِ الجمل من **مكونات فرعية** تُركَّب ديناميكياً:

```python
# ❌ الطريقة القديمة (Pool ثابت = تكرار حتمي)
LEGAL = [
    "ومن المنظور القانوني، يستوجب ذلك إرساء إطار تشريعي...",
    # 15 جملة فقط!
]
sentence = LEGAL[idx % 15]  # ← تكرار بعد 15 فقرة

# ✅ الطريقة الصحيحة (تركيبي = 400 تركيبة فريدة)
LEGAL_PREFIX = ["ومن المنظور القانوني،", "وعلى الصعيد التنظيمي،", ...]  # 20
LEGAL_BODY = ["يستوجب إرساء إطار تشريعي...", "يتعين صياغة لوائح...", ...]  # 20

# 20 × 20 = 400 تركيبة ممكنة!
combo = (prefix_idx, body_idx)
while combo in _used_legal:
    body_idx = (body_idx + 1) % len(LEGAL_BODY)
    combo = (prefix_idx, body_idx)
_used_legal.add(combo)
sentence = f"{LEGAL_PREFIX[prefix_idx]} {LEGAL_BODY[body_idx]}"
```

### القاعدة ٤: فحص ما بعد التوليد (Post-Generation Verification)

**إلزامي** بعد كل عملية توليد — لا يُقبل أي ملف بدون فحص:

```python
from collections import Counter

def verify_zero_duplicates(docx_path):
    """يجب تشغيل هذا بعد كل عملية توليد."""
    doc = Document(docx_path)
    sentences = []
    for p in doc.paragraphs:
        text = p.text.strip()
        if len(text) < 20: continue
        for s in text.split('.'):
            s = s.strip()
            if len(s) > 15:
                sentences.append(s)
    
    counts = Counter(sentences)
    duplicates = {s: c for s, c in counts.items() if c > 1}
    
    if duplicates:
        raise ValueError(f"FAIL: {len(duplicates)} duplicated sentences found!")
    
    print(f"PASS: {len(sentences)} sentences, 0 duplicates")
```

### القاعدة ٥: كتابة النتائج بـ UTF-8

الـ console في Windows (cp1256) لا يعرض العربية بشكل صحيح. **اكتب التقارير في ملف UTF-8:**

```python
# ❌ خطأ: الطباعة المباشرة (تظهر رموز ؟؟؟)
print(f"[2x] {sentence}")

# ✅ صحيح: ملف UTF-8 للتقرير المفصل
with open("dup_report.txt", "w", encoding="utf-8") as f:
    for s, c in duplicates.items():
        f.write(f"[{c}x] {s}\n")
```

---

## 3. القالب المرجعي (Reference Template)

### هيكل المحرك المثالي:

```
محرك_توليد/
├── build_bab_N.py          # السكربت الرئيسي
│   ├── THEMATIC = {}       # pools موضوعية (≥12 جملة لكل pool)
│   ├── DEPTH_PREFIX = []   # 20 بادئة تعميق
│   ├── DEPTH_BODY = []     # 20 جسم تعميق
│   ├── LEGAL_PREFIX = []   # 20 بادئة قانونية
│   ├── LEGAL_BODY = []     # 20 جسم قانوني
│   ├── CONCL_PREFIX = []   # 20 بادئة استخلاص
│   ├── CONCL_BODY = []     # 20 جسم استخلاص
│   ├── _used_* = set()     # tracking sets (عالمية)
│   ├── compose()           # دالة التركيب (بدون تكرار)
│   └── main()              # البناء + الفحص
├── check_duplicates.py     # فحص مستقل
└── build_refs_bab_N.py     # قائمة المراجع + DOI
```

### الحد الأدنى لحجم المكونات:

| المكون | الحد الأدنى | السبب |
|--------|-------------|-------|
| THEMATIC pool لكل موضوع | ≥ عدد الأوراق المخصصة | منع تكرار الجملة الموضوعية |
| DEPTH_PREFIX | ≥ 20 | تنوع بداية جملة التعميق |
| DEPTH_BODY | ≥ 20 | 20×20 = 400 تركيبة فريدة |
| LEGAL_PREFIX | ≥ 20 | تنوع المنظور القانوني |
| LEGAL_BODY | ≥ 20 | 20×20 = 400 تركيبة فريدة |
| CONCL_PREFIX | ≥ 20 | تنوع بداية الاستخلاص |
| CONCL_BODY | ≥ 20 | 20×20 = 400 تركيبة فريدة |

---

## 4. قائمة التحقق قبل التسليم (Pre-Delivery Checklist)

```
□ كل THEMATIC pool يحتوي ≥ عدد الأوراق المخصصة له
□ كل المكونات التركيبية (PREFIX × BODY) تعطي ≥ عدد الفقرات
□ يوجد _used_* tracking لكل مكون (thematic, depth, legal, conclusion)
□ تم تشغيل check_duplicates.py والنتيجة = 0
□ التقرير المفصل (dup_report.txt) يؤكد صفر تكرار
□ لا يوجد console output يعتمد على عرض النص العربي مباشرة
□ الملف يعمل مع random.seed(42) لضمان إعادة الإنتاجية
```

---

## 5. الدروس المستفادة (Lessons Learned)

### ١. Prime-Step Rotation لا يكفي
استخدام `array[(idx * 7) % len(array)]` يبدو ذكياً لكنه **يُعيد نفس الدورة** عندما `len(array)` و الـ step يشتركان في عوامل مشتركة. الحل: **tracking بـ set** وليس حساب رياضي.

### ٢. الـ Encoding يُخفي المشكلة
على Windows، الـ cp1256 encoding يُظهر الجمل العربية كرموز `???`. هذا يجعلك **تعتقد** أن الناتج صحيح بينما هو مليء بالتكرار. الحل: **اكتب التقارير دائماً في ملفات UTF-8**.

### ٣. الفحص على مستوى الفقرة ≠ الفحص على مستوى الجملة
الفقرات قد تكون فريدة لأن الـ footnote مختلف، لكن **الجمل داخلها مكررة**. الحل: افحص على **مستوى الجملة** (split by `.`).

### ٤. الـ Pools المشتركة هي العدو الأول
عندما يشترك DEPTH و LEGAL و CONCLUSION بين كل الفصول، التكرار **حتمي**. الحل: إما pools كبيرة جداً + tracking، أو **بناء تركيبي**.

### ٥. عدد الجمل المطلوب = عدد الأوراق وليس عدد المباحث
خطأ شائع: "عندي 10 مباحث فأحتاج 10 جمل". الصواب: "عندي 118 فقرة فأحتاج 118 جملة فريدة".

---

## 6. الأرقام المرجعية (Reference Numbers — V14 Case Study)

```
المشروع:     رسالة دكتوراه ياسمين منصورة — الباب الأول
الأوراق:     251 ورقة بحثية (مُصنفة حسب الموضوع)
الفقرات:     118 فقرة
الجمل:       510 جملة
التكرار:     0 (صفر — بعد تطبيق البروتوكول)
الـ Pools:   13 موضوع × 8-12 جملة = 130+ جملة موضوعية
المكونات:    20 × 20 × 3 = 1200 تركيبة تحليلية فريدة
الهوامش:     118 هامش سفلي (حقن XML مباشر)
المراجع:     118 مرجع مع روابط DOI
```

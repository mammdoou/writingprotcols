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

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

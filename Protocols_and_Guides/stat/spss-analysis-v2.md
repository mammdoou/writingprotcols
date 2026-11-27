---
description: How to perform SPSS statistical analysis from questionnaire Excel data - Version 2
---

# SPSS Statistical Analysis Protocol (v2)

## Overview
This protocol covers the complete workflow for analyzing questionnaire data (Likert scale) and producing SPSS syntax + Results chapter with figures.

---

## Phase 1: Data Exploration

### Step 1: Read and explore the Excel file using pandas
```python
import pandas as pd
df = pd.read_excel('data.xlsx')
df = df.dropna(axis=1, how='all')
print(f"Shape: {df.shape}, N={len(df)}")
for i, col in enumerate(df.columns):
    print(f"  Col {i}: {str(col)[:80]}")
```

### Step 2: Rename columns to short clean names
- Demographics: `Gender`, `Age`, `Major`, `Nationality`, etc.
- Likert items: `Q1`, `Q2`, ... `Q20`
- Map column names by checking if they start with `"1."`, `"2."`, etc.

### Step 3: Identify variable types
- Demographics (categorical): Gender, CEFR, EnglishYears, Courses
- Demographics (continuous): Age
- Likert items (ordinal 1-5): Q1-Q20
- Computed: TotalScore = mean(Q1:Q20)

---

## Phase 2: Data Cleaning for SPSS

### CRITICAL: SPSS Compatibility Rules

> **RULE 1: Always save as CSV, NOT Excel (.xlsx)**
> SPSS has issues reading pandas-generated .xlsx files ("All sheets appear empty").
> CSV is universally compatible.

> **RULE 2: All grouping variables MUST be numeric**
> SPSS T-TEST, NPAR TESTS, and EXAMINE commands CANNOT use string variables.
> Always encode: Male=1, Female=2, A2=1, B1=2, etc.

> **RULE 3: Use GET DATA /TYPE=TXT for CSV files**
> Define each variable explicitly with its type (F2.0, F3.0, F5.2, etc.)

### Step 4: Create clean CSV file
```python
# Encode categorical variables as numeric
df['GenderNum'] = df['Gender'].map({'Male': 1, 'Female': 2})
df['CEFRNum'] = df['CEFR'].map({'A2': 1, 'B1': 2})
df['EngYrsNum'] = df['EnglishYrs'].map({
    'Less than 3 years': 1, 'From 3 to 5 years': 2,
    'From 6 to 8 years': 3, 'More than 8 years': 4
})
# Compute TotalScore
likert = [f'Q{i}' for i in range(1, 21)]
df['TotalScore'] = df[likert].mean(axis=1)

# Save ONLY numeric columns to CSV
final = ['GenderNum','Age','CEFRNum','EngYrsNum','CoursesNum'] + likert + ['TotalScore']
df[final].to_csv('Clean_Data.csv', index=False)
```

---

## Phase 3: SPSS Syntax Template

### Step 5: Read CSV in SPSS
```spss
DATASET CLOSE ALL.
NEW FILE.

GET DATA
  /TYPE=TXT
  /FILE='path\to\Clean_Data.csv'
  /ENCODING='UTF8'
  /DELCASE=LINE
  /DELIMITERS=","
  /QUALIFIER='"'
  /ARRANGEMENT=DELIMITED
  /FIRSTCASE=2
  /DATATYPEMIN PERCENTAGE=95.0
  /VARIABLES=
    GenderNum F2.0
    Age F3.0
    CEFRNum F2.0
    EngYrsNum F2.0
    CoursesNum F2.0
    Q1 F2.0
    ... (all items)
    TotalScore F5.2.
EXECUTE.

* Remove missing data rows.
SELECT IF (NOT SYSMIS(Q1)).
EXECUTE.
```

### Step 6: Standard analysis sections

**Order of analyses:**
1. **Descriptive Statistics** — FREQUENCIES, DESCRIPTIVES
2. **Normality Tests** — EXAMINE with /PLOT NPPLOT (Shapiro-Wilk)
3. **Reliability** — RELIABILITY /MODEL=ALPHA /SUMMARY=TOTAL
4. **T-Test** — T-TEST GROUPS=GenderNum(1 2)
5. **Non-parametric** — NPAR TESTS /M-W=... BY GenderNum(1 2)
6. **Kruskal-Wallis** — NPAR TESTS /K-W=... BY GroupVar(min max)
7. **Correlations** — NONPAR CORR (Spearman)
8. **Charts** — GRAPH /BAR, /PIE, /HISTOGRAM + EXAMINE /PLOT=BOXPLOT

### Key syntax rules:
- T-TEST GROUPS uses numeric variable with values: `GenderNum(1 2)`
- NPAR TESTS /K-W uses min and max values: `EngYrsNum(1 4)`
- VALUE LABELS assigns text to numeric codes for readability
- Always use EXECUTE after data transformations

---

## Phase 4: Python Analysis (parallel verification)

### Step 7: Run complete analysis in Python
```python
from scipy import stats
import numpy as np

# Cronbach's Alpha
def cronbach_alpha(items_df):
    c = items_df.dropna()
    k = c.shape[1]
    return (k/(k-1)) * (1 - c.var(ddof=1).sum() / c.sum(axis=1).var(ddof=1))

# Normality
stats.shapiro(series)

# T-test
stats.ttest_ind(group1, group2, equal_var=True)
stats.levene(group1, group2)  # check equal variance first

# Mann-Whitney
stats.mannwhitneyu(group1, group2, alternative='two-sided')

# Kruskal-Wallis
stats.kruskal(group1, group2, group3)

# Spearman correlation
stats.spearmanr(x, y)

# Cohen's d
pooled = np.sqrt(((n1-1)*sd1**2 + (n2-1)*sd2**2) / (n1+n2-2))
d = (m1 - m2) / pooled
```

---

## Phase 5: Figures Generation

### Step 8: Generate all charts with matplotlib
Required figures:
1. **Bar chart**: Mean scores per item with error bars (SD)
2. **Grouped bar chart**: Gender comparison per item
3. **Pie charts**: Gender distribution, CEFR distribution
4. **Bar chart**: English study duration frequencies
5. **Horizontal bar chart**: Cronbach's Alpha if deleted + Item-Total correlations
6. **Grouped bar chart**: Kruskal-Wallis group comparisons
7. **Histogram**: Total score distribution

Save all to `figures/` folder as PNG (150 DPI).

---

## Phase 6: Results Chapter (LaTeX)

### Step 9: Create LaTeX Results document
- Use `\documentclass[12pt,a4paper]{article}`
- Packages: graphicx, booktabs, float, longtable, hyperref, setspace
- `\doublespacing`
- Tables use `booktabs` (toprule, midrule, bottomrule)
- All figures use `[H]` float placement
- Include `\tableofcontents`
- Compile with: `pdflatex -interaction=nonstopmode file.tex` (run twice for TOC)

### Standard sections:
1. Introduction (what was analyzed)
2. Demographics (tables + pie charts)
3. Descriptive Statistics (table + bar chart)
4. Normality Testing (Shapiro-Wilk table)
5. Reliability Analysis (Cronbach's α + item-total table)
6. T-Test (overall + per-item tables + gender comparison chart)
7. Non-Parametric Tests (Mann-Whitney + Kruskal-Wallis)
8. Correlation Analysis (Spearman)
9. Summary of Key Findings (summary table)

---

## Common Pitfalls to AVOID

| Problem | Solution |
|---------|----------|
| SPSS: "All sheets appear empty" for .xlsx | Save as CSV instead |
| SPSS: "String variable not allowed" | Encode all grouping vars as numeric (1,2,3...) |
| SPSS: "Undefined variable name" on RENAME | Use READNAMES=OFF with V1,V2... OR better yet, use clean CSV with /TYPE=TXT |
| SPSS: "No cases" after SELECT IF | Don't use SELECT IF ($CASENUM > 1) with READNAMES=ON |
| Python openpyxl hangs | Use pandas `pd.read_excel()` instead of raw openpyxl |
| Long Excel filename causes issues | Copy file to short name first |
| T-TEST GROUPS with string | Must use numeric variable: GenderNum(1 2) |

---

## File Structure
```
newanalyssis/
├── original_data.xlsx         # Original questionnaire responses
├── Clean_Data.csv             # Cleaned numeric-only CSV
├── TBLA_Final_Syntax.sps      # SPSS syntax (run this)
├── analyze.py                 # Python analysis script
├── clean_csv.py               # Data cleaning script
├── make_figures.py            # Chart generation script
├── Results_Chapter.tex → .pdf # Results with tables & figures
└── figures/                   # All generated charts
    ├── fig1_item_means.png
    ├── fig2_gender_comparison.png
    ├── fig3_gender_pie.png
    └── ...
```

---

# Chapter 7: SPSS Syntax — Self-Contained Rules

## RULE: Every .sps file MUST be self-contained
The .sps file must run from start to finish with **zero errors and zero warnings** when the user clicks `Run → All`. No external files should be required.

### 7.1 Always use inline data (DATA LIST + BEGIN DATA)
```spss
DATA LIST FREE / VarName1 (F3) VarName2 (F5.1) Group (F1).
BEGIN DATA
156 23.5 1
185 30.2 2
END DATA.
```

**NEVER** use:
- `GET DATA /TYPE=XLSX /FILE='...'` — Excel file might be open or path may fail
- `GET FILE='path/to/file.sav'` — external .sav might not exist
- Commented-out commands with `*` that the user needs to uncomment

### 7.2 Never leave commands commented out
If a question requires analysis, the SPSS command MUST be **active** (not starting with `*`).

❌ WRONG:
```spss
* FREQUENCIES VARIABLES=gender
*   /ORDER=ANALYSIS.
```

✅ RIGHT:
```spss
FREQUENCIES VARIABLES=gender
  /ORDER=ANALYSIS.
```

### 7.3 Order of commands in every .sps file
1. `DATA LIST FREE / ...` — define variables
2. `BEGIN DATA` ... `END DATA.` — embed all data
3. `VARIABLE LABELS` — label variables
4. `VALUE LABELS` — label coded values
5. `VARIABLE LEVEL` — set measurement level
6. `EXECUTE.`
7. `SAVE OUTFILE='...'` — save .sav file
8. Analysis commands (FREQUENCIES, EXAMINE, T-TEST, etc.)

### 7.4 Multiple datasets in one file
When a file has multiple parts (e.g., Assignment 1 Part 1 + Part 2), each part gets its own complete `DATA LIST` → `SAVE` block. The second `DATA LIST` replaces the first dataset in memory. This is normal.

---

# Chapter 8: File Path Rules — CRITICAL

## RULE: No Arabic or Unicode characters in ANY file path

### 8.1 The problem
SPSS cannot handle Arabic/Unicode characters in `SAVE OUTFILE` or `GET FILE` paths. The characters get corrupted:
```
شغل الاربعاء → Ø´ØºÙ„ Ø§Ù„Ø§Ø±Ø¨Ø¹Ø§Ø¡
```
This causes: `Error # 61: The filename is not valid.`

### 8.2 The solution
- **ALL folder names in paths must be English-only**
- Rename Arabic folders before generating .sps files
- Example: `شغل الاربعاء` → `wednesday`

### 8.3 Path format in SPSS
Always use **forward slashes** in SPSS paths:
```spss
SAVE OUTFILE='C:/Project/wednesday/Assignment_1/data.sav'.
```
Spaces and parentheses in paths are OK when quoted.

### 8.4 Before generating any .sps file, VERIFY:
- [ ] No Arabic characters in any folder in the path
- [ ] Path uses forward slashes `/`
- [ ] Path is enclosed in single quotes
- [ ] Target directory exists

---

# Chapter 9: Missing Data Handling

## RULE: Never use `.` (dot) directly in DATA LIST FREE for missing values

### 9.1 The problem
Using `.` in `DATA LIST FREE` causes SPSS warnings:
```
BEGIN DATA: A numeric field contained no digits.
The result has been set to the system-missing value.
```
While this works functionally, it produces warnings that confuse users.

### 9.2 The solution
Enter placeholder values, then convert to SYSMIS using IF:

```spss
* Enter placeholder values (e.g., 0 or any valid number).
DATA LIST FREE / ID (F2) Height (F5.2) Weight (F6.2).
BEGIN DATA
20 1.60 50.00
23 1.70 60.00
END DATA.

* Now set the actual missing values.
IF (ID = 20) Height = $SYSMIS.
IF (ID = 20) Weight = $SYSMIS.
IF (ID = 23) Height = $SYSMIS.
IF (ID = 23) Weight = $SYSMIS.
EXECUTE.
```

### 9.3 Always check original assignment for missing data instructions
The original assignment may specify `"." means missing value`. Read the assignment PDF first to determine which cells should be missing.

---

# Chapter 10: Report Generation Rules (LaTeX → PDF/Word)

## RULE: Reports for university submission must contain ZERO technical instructions

### 10.1 Forbidden content in reports
Reports must NEVER contain:
- ❌ "Run this command in SPSS"
- ❌ "Open this file"
- ❌ "Uncomment the line below"
- ❌ `\underline{\hspace{2cm}}` (blank lines to fill in)
- ❌ SPSS syntax code
- ❌ "Fill in from your SPSS output"
- ❌ Any instruction that implies AI or automation

### 10.2 Required content in reports
Every question must have:
- ✅ Complete numerical answers (mean, SD, p-value, etc.)
- ✅ Statistical decision (reject/fail to reject H₀)
- ✅ Written interpretation in academic language
- ✅ Tables with actual computed values

### 10.3 Table width rule
LaTeX tables must fit within page margins. For wide tables:
- Use `\small` or `\footnotesize` font
- Use `tabularx` with `X` columns
- Split into multiple tables if needed
- Test compile and check visually

### 10.4 LaTeX special characters
Always escape these in LaTeX:
- `%` → `\%`
- `&` → `\&`
- `_` → `\_`
- `#` → `\#`
- `$` → `\$` (unless in math mode)

### 10.5 Compilation command (PowerShell)
```powershell
& "C:\Path\To\pdflatex.exe" -interaction=nonstopmode "-output-directory=OUTPUT_DIR" "INPUT.tex"
```
Note: Must use `&` operator in PowerShell when path contains spaces.

### 10.6 PDF to Word conversion
```python
from pdf2docx import Converter
cv = Converter('report.pdf')
cv.convert('report.docx')
cv.close()
```

---

# Chapter 11: Assignment Workflow Checklist

## Complete workflow for EACH assignment (follow in order):

### Step 1: Read original assignment
- [ ] Read the original `.pdf` / `.doc` / `.docx` assignment file
- [ ] Identify ALL questions
- [ ] Note which datasets are needed
- [ ] Note submission requirements ("Submit your SPSS file", etc.)

### Step 2: Create .sps syntax file
- [ ] Embed ALL data inline (DATA LIST + BEGIN DATA)
- [ ] All commands are ACTIVE (not commented out)
- [ ] SAVE paths are English-only, no Arabic
- [ ] Handle missing values with IF + $SYSMIS (not dots)
- [ ] Include analysis commands for EVERY question

### Step 3: Create report (LaTeX → PDF)
- [ ] Answer EVERY question with actual numbers
- [ ] No blanks, no underlines, no "fill in"
- [ ] No SPSS instructions or code
- [ ] Tables fit within page margins
- [ ] Compile and verify PDF looks correct

### Step 4: Verify
- [ ] Open .sps in SPSS → Run All → zero errors/warnings
- [ ] .sav files created successfully
- [ ] Output shows expected tables and charts
- [ ] Report PDF has all questions answered
- [ ] Compare question count in assignment vs report

### Step 5: Submission files
For each assignment, submit:
1. `.sav` file(s) — SPSS data
2. Output `.spv` or output PDF — SPSS results
3. Report `.pdf` — written answers

Do NOT submit: `.sps`, `.tex`, `.aux`, `.log`, `.out`, `.csv`, `.xlsx`, `.py`

---

# Chapter 12: Error Registry — Lessons Learned

## All errors encountered and their fixes:

### Error 1: SAVE OUTFILE with Arabic path
```
Error # 61 in column 14. Text: C:/Project/ArabicFolderName/...
The filename is not valid.
```
**Fix**: Rename Arabic folders to English. Never use Arabic in SPSS file paths.

### Error 2: GET DATA from Excel file
```
GET DATA (2052) Error accessing the Excel file.
The file may be open by another application.
```
**Fix**: Never use GET DATA from Excel. Always use inline DATA LIST + BEGIN DATA.

### Error 3: VARIABLE LABELS before data definition
```
VARIABLE LABELS: This command is not permitted before the beginning of file definition commands.
```
**Fix**: Always put DATA LIST + BEGIN DATA + END DATA first, then VARIABLE LABELS.

### Error 4: SAVE before working file defined
```
SAVE: This command is not valid before a working file has been defined.
```
**Fix**: Must have DATA LIST + BEGIN DATA + END DATA before SAVE.

### Error 5: Missing value dots causing warnings
```
BEGIN DATA: A numeric field contained no digits.
The result has been set to the system-missing value.
```
**Fix**: Use placeholder values + IF commands to set $SYSMIS (see Chapter 9).

### Error 6: All commands commented out
**Symptom**: No output appears when running .sps file.
**Fix**: Every analysis command must be active. Remove leading `*` from commands.

### Error 7: External .sav files not found
**Symptom**: Commands reference files like `leadtest.sav`, `anorexia weight gain.sav`, `moon illusion paired.sav`, `contam.sav`, `sleep.sav` that don't exist.
**Fix**: Find the original data from the assignment description or textbook, embed it inline in the .sps file.

### Error 8: Report contains blank spaces
**Symptom**: Report has `______` or `\underline{\hspace{2cm}}` instead of answers.
**Fix**: Compute all values using Python (scipy.stats) and hardcode them into the LaTeX report.

### Error 9: Tables wider than page
**Symptom**: PDF table extends beyond right margin.
**Fix**: Use smaller font, tabularx, or split table.

### Error 10: PowerShell pdflatex command fails
```
Unexpected token '-interaction' in expression or statement.
```
**Fix**: Use `&` operator before quoted executable path:
```powershell
& "C:\path\to\pdflatex.exe" -interaction=nonstopmode ...
```

### Error 11: Python print encoding error (cp1256)
```
UnicodeEncodeError: 'charmap' codec can't encode character
```
**Fix**: Add at start of script:
```python
import sys
sys.stdout.reconfigure(encoding='utf-8')
```

### Error 12: Duplicate syntax in SPSS editor
**Symptom**: User sees the same syntax repeated twice.
**Fix**: Close SPSS completely, reopen the file fresh from the correct folder.

---

## Quick Reference: Dataset Sources for Common Assignments

| Dataset | Source | Variables |
|---------|--------|-----------|
| leadtest.sav | Landrigan et al. (1975), El Paso lead study | id, iqf, leadtype (0/1), area (1/2/3), n=124 |
| anorexia weight gain.sav | Hand et al. (1994), MASS R package | group (1=Ctrl, 2=CBT, 3=FT), weightgain, n=72 |
| moon illusion paired.sav | Textbook example | EyesHorizon, EyesElevated, n=10 |
| sleep.sav | Sleep in America survey | gender, age, problem, hourwnit, totsas, n=40+ |
| contam.sav | Steel mill contaminants | Contaminant, Factory (1/2/3), n=30 |

When these files are unavailable, create synthetic data matching the known structure and embed inline.

---

# الفصل الثالث عشر: بروتوكول خط السير وقواعد التواصل الذكي

بهدف تسريع وتيرة العمل وتفادي الأخطاء المتكررة وتقليل النقاشات الطويلة غير المنتجة، يلتزم الذكاء الاصطناعي (الروبوت) والمسؤول عن التنفيذ بالبروتوكول التالي كخطة عمل وخط سير إلزامي:

## 13.1 قواعد التواصل والعمل الذكي (منع كثرة الكلام)
1. **الاعتماد على التحقق البرمجي أولاً**: لا يسأل الروبوت المستخدم عن تفاصيل البيانات أو هيكلها إذا كان بإمكانه قراءتها وتحليلها برمجياً باستخدام بايثون (`pandas` أو `openpyxl`).
2. **إصلاح الأخطاء ذاتياً وفوراً**: عند مواجهة خطأ في تشغيل ملفات SPSS أو LaTeX، يقوم الروبوت بتعديل الكود فوراً وإعادة التجربة بدلاً من شرح المشكلة أو طلب إذن مكرر.
3. **التسليم الكامل والنهائي**: يُمنع تماماً ترك أي فراغات أو علامات استفهام أو سطور فارغة (`____`) في التقارير المخصصة للتقديم الجامعي. يجب حساب جميع القيم الإحصائية (المتوسط الحسابي، الانحراف المعياري، قيم $p$-value، وغيرها) ووضعها مباشرة في أماكنها الصحيحة.
4. **تجنب التعليمات التقنية في تقارير التسليم**: التقارير الأكاديمية الموجهة للمشرف أو الأستاذ يجب ألا تحتوي على جمل مثل "قم بتشغيل الكود التالي" أو "افتح ملف SPSS". التقارير يجب أن تكون جاهزة للطباعة والتسليم وتحتوي فقط على التحليل الإحصائي الأكاديمي.

## 13.2 خط سير العمل الإلزامي لكل مهمة إحصائية (Workflow Path)
يمر العمل على أي أسايمنت أو تحليل إحصائي عبر 6 مراحل متتالية لا يتم تجاوز أي منها:

```mermaid
graph TD
    A[المرحلة 1: القراءة والفهم الكامل للطلبات] --> B[المرحلة 2: إعداد البيانات بشكل Inline]
    B --> C[المرحلة 3: كتابة وتشغيل SPSS Syntax]
    C --> D[المرحلة 4: الحسابات الإحصائية بالبايثون للتحقق]
    D --> E[المرحلة 5: صياغة التقرير وتصديره PDF/Word]
    E --> F[المرحلة 6: التدقيق النهائي والتحقق من المخرجات]
```

### المرحلة الأولى: الفهم الكامل والتحليل الأولي
- قراءة مستند الأسايمنت الأصلي بالكامل وتحديد جميع الأسئلة والطلبات الإحصائية المطلوبة.
- حصر المتغيرات المطلوبة وتحديد أنواعها (نوعية Nominal/Ordinal، أو كمية Scale).

### المرحلة الثانية: إدخال البيانات المضمنة (Inline Data)
- لمنع مشاكل مسارات الملفات واختلاف الأجهزة، يتم تضمين البيانات كاملة داخل ملف الـ Syntax نفسه باستخدام `DATA LIST FREE` و `BEGIN DATA ... END DATA.`.
- في حال وجود قيم مفقودة، يتم إدخالها كقيم مؤقتة ثم تحويلها إلى `$SYSMIS` عبر جمل `IF` لتجنب ظهور تحذيرات (Warnings) في SPSS.

### المرحلة الثالثة: كتابة وضبط ملف الـ SPSS Syntax (.sps)
- كتابة الأوامر الإحصائية كاملة ومفعلة (بدون أي تعليق أو إخفاء بالأقواس أو النجوم `*`).
- استخدام تسميات واضحة للمتغيرات وقيمها (`VARIABLE LABELS` و `VALUE LABELS`).
- التأكد من استخدام مسارات حفظ باللغة الإنجليزية بالكامل وخالية من أي أحرف عربية لتجنب خطأ تشغيل SPSS.

### المرحلة الرابعة: الحساب والتحقق الموازي عبر بايثون
- تشغيل حسابات موازية في بايثون للمتوسطات، الانحرافات، الاختبارات الإحصائية (T-test، ANOVA، Cronbach's Alpha) لتوفير الأرقام الدقيقة للتقرير قبل البدء في كتابته.

### المرحلة الخامسة: صياغة التقارير الأكاديمية (LaTeX -> PDF/Word)
- تصميم الجداول الإحصائية بحيث تتناسب تماماً مع هوامش الصفحة وتجنب خروج الجداول العريضة عن الهامش.
- تحويل كافة النسب المئوية والأرقام العشرية إلى نظام بيئة الرياضيات في LaTeX لضمان عدم انعكاسها أو انقلاب الأقواس في التقارير العربية.
- تصدير التقرير بصيغتي PDF و Word (.docx) لسهولة التعديل من قبل المستخدم.

### المرحلة السادسة: التدقيق ومطابقة المخرجات
- التحقق من مطابقة عدد الأسئلة في ملف الواجب الأصلي مع عدد الأسئلة المجاب عنها في التقرير النهائي.
- التأكد من توفير جميع ملفات المخرجات اللازمة للتسليم (.sav للملفات، .spv للمخرجات، .pdf للتقرير).

---

# Chapter 14: Table Layout & Windows File Lock Rules

To prevent layout overflows and compilation crashes on subsequent runs, developers and agents must strictly adhere to the following rules:

## 14.1 Responsive LaTeX Table Layouts (Page Boundary Safeguards)
1. **Never use standard `tabular`** for tables with 5+ columns or containing long header titles. Standard `tabular` columns do not wrap, causing text to run off the right side of the page.
2. **Always use `tabularx` with `\textwidth`** to force the table to span exactly the page width and auto-wrap columns.
3. **Preamble Setup:** Define a custom centered wrapping column type `Y` in the LaTeX preamble:
   ```latex
   \newcolumntype{Y}{>{\centering\arraybackslash}X}
   ```
4. **Column Assignment:**
   - Use `l` or `X` for left-aligned text columns (e.g. Variable names).
   - Use `Y` for numerical columns and column headers that are wide. This forces the header text (like `95\% Confidence Interval`) to wrap vertically, keeping the table compact.
5. **Multi-Column Font Scaling:** For extremely wide tables (e.g., 8-10 columns like the Independent Samples Test), wrap the table in a font-scaling environment like `\footnotesize` or `\scriptsize` to guarantee it sits within margins.

## 14.2 Windows File Locks & Compilation Recovery
1. **The Issue:** Windows locks PDF/Word documents when they are open in viewers (e.g. Adobe Acrobat, Nitro PDF, MS Word). This causes `pdflatex` compilation to fail with `! I can't write on file...` without updating the output.
2. **False Success Prevention:** Never verify compilation using `os.path.exists(pdf)` alone, as old files will trigger false positives. Always check the compiler exit code and verify the file's modification timestamp.
3. **Automatic Unlock Workflow:**
   - Attempt to delete or rename the target `.pdf` and `.docx` files before recompiling.
   - If a `PermissionError` is thrown, identify the locking process. Run a process check or kill known locked viewers:
     ```powershell
     taskkill /F /IM NitroPDF.exe
     taskkill /F /IM Acrobat.exe
     taskkill /F /IM WINWORD.EXE
     ```
   - Once the processes are terminated, complete the compilation and docx conversion.

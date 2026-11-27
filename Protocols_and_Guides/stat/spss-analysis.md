---
description: How to perform SPSS statistical analysis from questionnaire Excel data
---

# SPSS Statistical Analysis Protocol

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

# LaTeX BibLaTeX Bidi Protocol (Polyglossia + Arabic)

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


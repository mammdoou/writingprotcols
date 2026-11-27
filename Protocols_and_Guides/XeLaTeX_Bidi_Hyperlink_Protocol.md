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

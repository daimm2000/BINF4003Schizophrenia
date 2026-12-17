from pathlib import Path
import re,json,shutil,zipfile
base=Path('outputs/manuscript_draft_2026-12-13'); repo=base/'repository'; out=Path('outputs/jamia_template_revision_2026-12-13'); src=out/'overleaf';src.mkdir(exist_ok=True)
for name in ['main.tex','body.tex','combined.tex']:
 shutil.copy2(repo/name,src/('submission_'+name))
for name in ['supplementary.tex','appendix_taxonomy.tex','appendix_evaluation.tex','appendix_cases.tex','citation.bib','references.tex']:
 shutil.copy2(repo/name,src/name)
style=(repo/'JAMIA.sty').read_text().replace('%\\usepackage{fontspec}',r'\usepackage{fontspec}')
# Keep the supplied template, with portable fonts and an accurate course-draft header.
style=style.replace(r'\ProvidesPackage{JAMIA}',r'\ProvidesPackage{JAMIA}'+'\n'+r'\usepackage{iftex}'+'\n'+r'\ifPDFTeX\PackageError{JAMIA}{Select XeLaTeX in Overleaf}{This template uses fontspec.}\fi')
style=style.replace(r'\usepackage{fontspec}',r'''\usepackage{fontspec}
\IfFontExistsTF{Arial}{\newcommand{\JAMIASans}{\fontspec{Arial}}}{\newcommand{\JAMIASans}{\fontspec{TeX Gyre Heros}}}
\IfFontExistsTF{Arial Bold}{\newcommand{\JAMIABold}{\fontspec{Arial Bold}}}{\newcommand{\JAMIABold}{\fontspec{TeX Gyre Heros}\bfseries}}
\IfFontExistsTF{Gillius ADF No2 Cond}{\newcommand{\JAMIAAffil}{\fontspec{Gillius ADF No2 Cond}}}{\newcommand{\JAMIAAffil}{\fontspec{TeX Gyre Heros}}}''')
# Replace only subsequent uses; preserve definitions above.
a,b=style.split('%==============================',1)
b=b.replace(r'\fontspec{Arial Bold}',r'\JAMIABold').replace(r'\fontspec{Arial}',r'\JAMIASans').replace(r'\fontspec{Gillius ADF No2 Cond}',r'\JAMIAAffil')
style=a+'%=============================='+b
style=style.replace(r'\textit{Journal of the American Medical Informatics Association,} 2024, Vol. xx, No. x',r'\textit{Schizophrenia taxonomy | BINF G4003 course manuscript}')
(src/'JAMIA.sty').write_text(style)
body=(repo/'body.tex').read_text()
pat=re.compile(r'\\begin\{center\}\\small\\singlespacing\s*\\textbf\{Table (\d+)\. ([^\n]+)\}\s*\\begin\{longtable\}\{(.*?)\}\s*(.*?)\\bottomrule\\end\{longtable\}\s*(.*?)\\end\{center\}',re.S)
count=[0]
def convert(m):
 count[0]+=1
 spec=m[3].replace(r'\linewidth',r'\textwidth')
 # Widths originally sum to .9; tabular* supplies the remaining space after cell padding.
 spec=spec.replace('p{',r'>{\raggedright\arraybackslash}p{')
 content=m[4].replace(r'\endhead','')
 return (r'\begin{table*}[!t]'+'\n'+r'\centering\small\singlespacing'+'\n'+r'\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.18}'+'\n'+r'\caption{'+m[2]+'}\n'+r'\label{tab:results'+m[1]+'}\n'+r'\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}'+spec+'@{}}\n'+content+r'\bottomrule\end{tabular*}'+'\n'+r'\par\vspace{3pt}\begin{minipage}{\textwidth}\footnotesize '+m[5].strip()+r'\end{minipage}'+'\n'+r'\end{table*}')
body=pat.sub(convert,body)
assert count[0]==4,count
(src/'body.tex').write_text(body)
d=json.loads((base/'manuscript_content.json').read_text())
old=(repo/'main.tex').read_text()
abstract=old.split(r'\section*{ABSTRACT}',1)[1].split(r'\clearpage',1)[0]
parts=re.findall(r'\\textbf\{(?:Objective|Materials and Methods|Results|Discussion|Conclusion):\} (.*?)\\par',abstract,re.S)
assert len(parts)==5
head=r'''% Based on https://github.com/JinqianPan/JAMIA-paper-template
% Compile with XeLaTeX, then BibTeX and XeLaTeX twice (Overleaf handles this).
\documentclass[twocolumn,10pt]{article}
\usepackage{JAMIA}
\usepackage{longtable,amsmath}
\usepackage[hidelinks]{hyperref}
\usepackage{xurl}
\setlength{\headheight}{15pt}
\setlength{\emergencystretch}{1em}
\title{A Guideline Driven Taxonomy of Positive and Negative Symptoms in Schizophrenia}
\author{Michelle Dai}
\affil{BINF G4003 course project}
\date{}
\begin{document}
\twocolumn[{
\begin{minipage}{\textwidth}
\noindent\rule{\textwidth}{0.2em}
\begin{minipage}{.96\textwidth}
\maketitle
\small
\abstractSection
'''
head+='\n'.join('{'+p.strip()+'}' for p in parts)+'\n{Schizophrenia; Phenotype; Ontologies; Natural Language Processing; Large Language Models}\n'
head+=r'''\end{minipage}
\par\vspace{5pt}\noindent\rule{\textwidth}{0.2em}
\end{minipage}\vspace{12pt}
}]
\input{body}
'''
tail=old.split(r'\section*{ACKNOWLEDGMENTS}',1)[1].split(r'\input{references}',1)[0]
tail=r'\section*{ACKNOWLEDGMENTS}'+tail
# No false statement that appendix is missing from course combined version.
ref=r'''\bibliographystyle{vancouver}
{\footnotesize\bibliography{citation}}
\section*{SUPPLEMENTARY MATERIAL}
Appendix A contains the complete taxonomy. Appendices B and C provide judging details and the case-report inventory.
'''
(src/'main.tex').write_text(head+tail+ref+r'\end{document}'+'\n')
(src/'combined.tex').write_text(head+tail+ref+r'''
\clearpage\onecolumn
\appendix
\input{appendix_taxonomy}
\input{appendix_evaluation}
\input{appendix_cases}
\end{document}
''')
# Archived submission body must remain paired with its original wrapper.
for name in ['submission_main.tex','submission_combined.tex']:
 f=src/name;f.write_text(f.read_text().replace(r'\input{body}',r'\input{submission_body}'))
(src/'README.md').write_text('''# JAMIA template version

Adapted from JinqianPan/JAMIA-paper-template. Main scientific text and all reported numerical results are unchanged.

## Overleaf
1. Upload this folder's files (or import the source ZIP).
2. Select **XeLaTeX** as compiler. This is required by the template's fontspec package.
3. Choose `main.tex` for the two-column manuscript or `combined.tex` for the manuscript followed by the full single-column appendices.
4. Recompile; Overleaf runs BibTeX for the Vancouver bibliography automatically.

`submission_main.tex` and `submission_combined.tex` preserve the earlier double-spaced submission layout; they use `submission_body.tex`. `supplementary.tex` remains available separately.

## Template adaptations
- Full-width title and structured abstract; two-column main text; four full-width table floats.
- Template sans-serif title/headings and superscript numeric citations; Vancouver bibliography generated from citation.bib.
- XeLaTeX font fallbacks preserve compilation when Arial or Gillius fonts are unavailable.
- Accurate course-manuscript running header replaces the template's fictitious journal volume/issue/year.
- Standard article uses 10-point type. The original template's 8pt option is unsupported by the article class and falls back to 10pt.
- Complete author affiliation/contact details and declarations still require confirmation before journal submission.

Local TeX compilation could not be completed: the required TeX bundle is not cached and the environment cannot resolve the download host. This source version has been checked for input references, matching environments, preservation of text/numbers and two-column compatibility; visual PDF verification remains pending in Overleaf. Existing Word/PDF files in the repository show the earlier single-column submission layout.
''')
for f in src.iterdir():shutil.copy2(f,repo/f.name)
with zipfile.ZipFile(out/'Schizophrenia_JAMIA_Template_Overleaf.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in src.iterdir():z.write(f,f.name)
print('Converted 4 tables and created template main/combined versions; preserved prior submission sources.')

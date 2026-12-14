# JAMIA template version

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

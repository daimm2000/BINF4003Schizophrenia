# Paired case annotations

[Browse 10 selected examples](https://daimm2000.github.io/BINF4003Schizophrenia/annotations/) or [open the CSV](annotations.csv).

Each row represents one observation. Multiple rows may refer to the same source passage. Paper titles link to PubMed. Paragraph and context identifiers come from the study extraction and may refer to a block of text, a table, an abstract or an excerpt. Findings are summaries. The public export omits verbatim evidence spans.

The comparison covers 175 symptom observations and 41 conditional indicators. Each vocabulary allows one primary code. The integrated vocabulary contains 59 HPO and 84 local identifiers. Empty code fields indicate that no suitable code was selected.

The main analysis grades 152 affirmed or historical symptom observations. F means full representation of the key feature, P partial representation and U uncoded. Blank grades indicate observations outside that analysis. The original coding reason explains the selection. Updated review notes take priority for the 18 reassessed observations. These grades reflect preliminary judgments and do not establish clinical accuracy.

Run `python3 annotations/build.py` from the repository root to rebuild the page from annotations.csv and examples.csv.

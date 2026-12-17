# Rechecking the manuscript

Run these commands from the project root.

- `python3 analysis/audit.py taxonomy analysis` uses Python 3.9 or later and its standard library. It checks the graph and figure data, counts clinical roles, and recalculates information preservation and weighted annotation scores from the paired ratings.
- `Rscript --vanilla analysis/Fig1.R` regenerates img/Fig1.pdf from layout.csv using macOS Quartz, Arial and R grid.

Each paired_C.csv row records one judge, paragraph and criterion. The difference equals the extended score minus the HPO score. The analysis uses stored scores and does not contact a model. It does not rerun extraction or establish clinical validity.
The 152 observation grades in coverage.csv include the 18 AI-assisted reassessments documented in review_18.csv. F means full, P partial and U uncoded. The paragraph judges did not assign these grades.

Run `python3 analysis/sensitivity.py` and then `Rscript --vanilla analysis/Fig2.R` to rebuild Figure 2. The raw paired scores preserve all 20 pairs for auditing. Only the 16 pairs with different codes enter the sensitivity analysis. The four same-code pairs inform the calibration discussion only. The agreement output lists vocabulary (0 HPO, 1 integrated), criterion, exact agreement and linearly weighted kappa.

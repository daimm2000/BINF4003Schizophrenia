# A Guideline-Driven Taxonomy of Positive and Negative Symptoms in Schizophrenia

**[Explore the interactive circular taxonomy →](https://daimm2000.github.io/BINF4003Schizophrenia/)**

Search by term or identifier, select a node to read its definition, or switch between symptom groups and HPO alignment. [Download the offline HTML](https://github.com/daimm2000/BINF4003Schizophrenia/raw/main/docs/index.html).

**[Browse paired case annotations →](https://daimm2000.github.io/BINF4003Schizophrenia/annotations/)**

Compare full HPO and integrated taxonomy codes side by side for 216 observations from 75 passages in 20 reports. Search by paper, passage, term or ID and inspect the coding reasons and review notes. [View the CSV](annotations/annotations.csv).

## Abstract

**Objective.** We developed a taxonomy to help researchers identify and compare positive and negative symptoms of schizophrenia across clinical narratives.

**Materials and Methods.** We extracted concepts and definitions from diagnostic standards, guidelines and assessment instruments. We independently screened the Human Phenotype Ontology (HPO) and combined relevant HPO terms with the clinical concepts. GPT-6.2 Sol and Claude Sonnet 5.5 each scored 20 definitions and 20 subtype relationships. For 20 paragraphs from 14 case reports, each model scored two sets of annotations, one using the full HPO and the other using the extended taxonomy.

**Results.** Of 92 clinical concepts, 21 (22.8%) had an exact or close HPO match. The six-level taxonomy combined 59 HPO and 84 local identifiers. Of its 143 clinical entries, 89 concerned positive symptoms and 54 concerned negative symptoms. The annotation rate raised from 64.47% to 83.55% on the 20 cases reports annotation for HPO only and HPO-based extension. On a five-point scale, both models rated the extended taxonomy higher for evidence support but disagreed on coding specificity. Weighted mean annotation scores rose from 4.105 to 4.120 for GPT and from 3.495 to 3.765 for Claude.

**Discussion.** The taxonomy distinguishes symptoms from observations that may support their assessment. Both models scored information preservation lowest for each vocabulary. Limited agreement between models makes small score differences difficult to interpret.

**Conclusion.** The taxonomy could help researchers retrieve specific symptom descriptions. Clinical experts should test its accuracy and usefulness on independent records.

## Figure 1. Taxonomy construction and hierarchy

[![Screening of clinical concepts and HPO terms, the six-level hierarchy, and an example path to command auditory hallucinations](Latex/img/Fig1.png)](Latex/img/Fig1.pdf)

## Repository structure

- [code/](code/) contains the research scripts and explorer builder.
- [analysis/](analysis/) contains the figure scripts, paired scores and checks for the 16-pair sensitivity analysis.
- [taxonomy/](taxonomy/) contains the [complete taxonomy (JSON)](taxonomy/Guideline-driven%20taxonomy.json), an [interactive hierarchy](taxonomy/Hierarchy.html), and CSV files for concepts, relationships, and HPO mappings.
- [Latex/](Latex/) contains the manuscript, figures, references, and appendices. Compile [main.tex](Latex/main.tex) with XeLaTeX to render the full paper.

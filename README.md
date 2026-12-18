# A Guideline-Driven Taxonomy of Positive and Negative Symptoms in Schizophrenia

**[Explore the interactive circular taxonomy →](https://daimm2000.github.io/BINF4003Schizophrenia/)**

Search by term or identifier, select a node to read its definition, or switch between symptom groups and HPO alignment. [Download the offline HTML](https://github.com/daimm2000/BINF4003Schizophrenia/raw/main/docs/index.html).

**[Explore 10 selected annotation examples →](https://daimm2000.github.io/BINF4003Schizophrenia/annotations/)**

Each example pairs a short published excerpt with both annotations and explains the extra detail the integrated taxonomy captured. We selected favorable examples for illustration. [All 216 observations and coding reasons](annotations/annotations.csv).

**[Explore eight few-shot examples for concept extraction](code/concept_extraction/)**

See how to retain source wording, mark missing definitions and distinguish symptoms from assessment instructions. These post-study demonstrations use synthetic passages based on the eight concepts that reused HPO identifiers. [Prompt](code/concept_extraction/prompt.txt) · [JSONL](code/concept_extraction/examples.jsonl) · [HPO crosswalk](code/concept_extraction/crosswalk.md)

## Abstract

**Objective.** We developed a taxonomy to help researchers identify and compare positive and negative symptoms of schizophrenia across clinical narratives.

**Materials and Methods.** We extracted concepts and definitions from diagnostic standards, guidelines and assessment instruments. We independently screened the Human Phenotype Ontology (HPO) and combined relevant HPO terms with the clinical concepts. We annotated each observation using both full HPO and the extended taxonomy, choosing the most specific code the narrative supported when one was available. GPT-6.2 Sol and Claude Sonnet 5.5 each scored 20 definitions, 20 subtype relationships and paired annotations of 20 paragraphs from 14 reports.

**Results.** Of 92 clinical concepts, 21 (22.8%) had an exact or close HPO match. The six-level taxonomy combined 59 HPO and 84 local identifiers. Of its 143 clinical entries, 89 concerned positive symptoms and 54 concerned negative symptoms.

In our preliminary review of 152 affirmed or historical symptom observations, the assigned code fully captured the key clinical feature in **98/152 (64.5%) with full HPO and 134/152 (88.2%) with the extended taxonomy**. This difference of **23.7 percentage points** represents 36 additional observations. [Review the observation-level grades](analysis/coverage.csv).

**Discussion.** In a post hoc sensitivity analysis of 16 paragraphs from 11 reports where primary codes differed, mean information preservation scores rose from 2.06 to 2.12 for GPT and from 2.38 to 2.75 for Claude on a five-point scale. GPT gave equal scores in 15 of 16 pairs and Claude in 10.

**Conclusion.** The extended taxonomy captured additional details in some published narratives. Independent clinical review should assess whether these distinctions improve retrieval.

## Figure 1. Taxonomy construction and hierarchy

[![Screening of clinical concepts and HPO terms, the six-level hierarchy, and an example path to command auditory hallucinations](img/Fig1.png)](https://daimm2000.github.io/BINF4003Schizophrenia/)

[Open the interactive figure](https://daimm2000.github.io/BINF4003Schizophrenia/) · [View the vector PDF](img/Fig1.pdf)

The circular view shows 155 nodes with the root at the center. Two additional groups support retrieval by symptom dimension. Solid lines indicate subtype relationships and dashed lines guide browsing.

## Repository structure

- [annotations/](annotations/) contains paired codes, coding reasons and 18 reassessment notes.
- [code/](code/) contains the research scripts and explorer builder.
- [analysis/](analysis/) contains the figure scripts, paired scores and checks for the 16-pair sensitivity analysis.
- [taxonomy/](taxonomy/) contains the [complete taxonomy (JSON)](taxonomy/Guideline-driven%20taxonomy.json), an [interactive hierarchy](taxonomy/Hierarchy.html), and CSV files for concepts, relationships, and HPO mappings.
- [Latex/](Latex/) contains the manuscript, figures, references, and appendices. Compile [main.tex](Latex/main.tex) with XeLaTeX to render the full paper.

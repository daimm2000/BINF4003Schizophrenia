# A Guideline-Driven Taxonomy of Positive and Negative Symptoms in Schizophrenia

**[Explore the interactive circular taxonomy →](https://daimm2000.github.io/BINF4003Schizophrenia/)**

Search by term or identifier, select a node to read its definition, or switch between symptom groups and HPO alignment. [Download the offline HTML](https://github.com/daimm2000/BINF4003Schizophrenia/raw/main/docs/index.html).

**[Explore 10 selected annotation examples →](https://daimm2000.github.io/BINF4003Schizophrenia/annotations/?v=e4b1f90)**

Each example pairs a short published excerpt with both annotations and explains the extra detail the integrated taxonomy captured. We selected favorable examples for illustration. [All 216 observations and coding reasons](annotations/annotations.csv).

**[Explore eight few-shot examples for concept extraction](code/concept_extraction/)**

See how to retain source wording, mark missing definitions and distinguish symptoms from assessment instructions. These post-study demonstrations use synthetic passages based on the eight concepts that reused HPO identifiers. [Prompt](code/concept_extraction/prompt.txt) · [JSONL](code/concept_extraction/examples.jsonl) · [HPO crosswalk](code/concept_extraction/crosswalk.md)

## Abstract

**Objective:** We developed an HPO-extended taxonomy to help researchers identify and compare positive and negative symptoms of schizophrenia across clinical narratives.

**Materials and Methods:** We extracted concepts and definitions from diagnostic standards, guidelines and assessment instruments. We independently screened the Human Phenotype Ontology (HPO) and combined relevant HPO terms with the clinical concepts. To evaluate the usefulness of the taxonomy, we selected 20 case reports from PubMed and annotated the symptoms using both HPO full vocabulary and our HPO-extended taxonomy. Then we used llm as judges to assess the concept definition, hierarchy validity, and case annotation quality.

**Results:** The final taxonomy contained 92 clinical concepts extracted from guidelines and standards, and we reused 8 HPO term definition in the taxonomy. From HPO vocabulary, we merged 59 HPO terms to form the final hierarchy, that gives us a final node count of 143 concepts in the hierarchy. Of its 143 clinical entries, 89 are positive symptoms and 54 are negative symptoms. In our case annotation task, the annotation rate increased from 64.5% (98/152) with full HPO to 88.2% (134/152) with the integrated taxonomy, a gain of 23.7 percentage points. LLM judges both rated higher on the extended taxonomy.

**Discussion:** The extended taxonomy captured specific symptom features that broader HPO terms missed. Both judges also gave the extended taxonomy higher mean scores for evidence support and information preservation.

**Conclusion:** Integrating clinical guidelines and assessment instruments with HPO can improve symptom representation and support more precise retrieval of positive and negative symptoms in schizophrenia.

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

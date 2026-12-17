# Project code

Start with the [interactive explorer](https://daimm2000.github.io/BINF4003Schizophrenia/) or [analysis instructions](../analysis/README.md). The analysis scripts use saved scores, so they require no API key.

## Rebuild the explorer

From the repository root, run the following commands with Python 3 and Node.js.

```sh
cd code/explorer
python3 build.py
node test.js
```

The builder reads the three taxonomy CSV files and the figure layout. It writes a self-contained HTML file to docs/index.html. The smoke test checks the graph and search data using a simulated document. GitHub Pages serves the docs directory.

## Concept extraction

[Eight synthetic few-shot examples](concept_extraction/) pair source passages with expected JSON output. The accompanying crosswalk is for review after extraction.

## Research scripts

| Stage | Source |
|---|---|
| Source extraction and clinical screening | [Extraction protocol](outputs/source_extraction_v07/Extraction_protocol.md), [extraction scripts](outputs/source_extraction_v07/.work/), and filtering, verification and normalization directories under [outputs](outputs/) |
| Hierarchy construction and review | [Construction](outputs/taxonomy_construction_v08/Reproduction/), [audit](outputs/taxonomy_semantic_audit_v081/Reproduction/) and [revision](outputs/taxonomy_v15/) |
| HPO retrieval and alignment | [Lexical search](outputs/hpo_concept_alignment_v09/Reproduction/), [mapping review](outputs/hpo_mapping_audit_v091/Reproduction/), [semantic search](outputs/taxonomy_revision_v10/semantic.py) and [integration](outputs/hpo_extension_v11/) |
| Clinical narratives | [Extraction](outputs/case_extraction_v12/), [review](outputs/case_review_v121/) and [paired annotation](outputs/comparative_annotation_v14/) |
| Model evaluation | [Judge code](llm_judge_pilot/), including the [calibrated evaluation](llm_judge_pilot/abc20_v16.py) |
| Final figures and checks | [R and Python scripts](../analysis/) |

The outputs directory archives scripts from several research stages. Earlier scripts use different samples and scoring rules. Use analysis for the final figures and statistics. Some source directories contain a hidden .work subdirectory.

The archive does not reproduce the entire study from a clean checkout. It excludes licensed documents, full case narratives, model files, private evaluation keys, raw responses and intermediate workbooks. Replace local path placeholders before using archived scripts. Some figure and spreadsheet builders require the original runtime. Review scripts before running them as they may overwrite local outputs or make paid API requests. Keep credentials outside Git.

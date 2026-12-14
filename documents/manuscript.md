# A Guideline Driven Taxonomy of Positive and Negative Symptoms in Schizophrenia

Michelle Dai

Main text: 3901 words excluding headings, tables, abstract and references. Abstract: 215 words.

## Abstract

**Objective.** To develop a guideline-driven, Human Phenotype Ontology (HPO)-aligned taxonomy for encoding positive and negative symptoms in schizophrenia narratives and evaluate representation coverage and annotation fidelity.

**Materials and Methods.** We screened concepts from clinical guidance and diagnostic descriptions, aligned retained targets with a frozen HPO release, and constructed a source-guided hierarchy inspired by DISTILL. We analyzed 20 published reports and used two large language model (LLM) judges to assess 10 definitions, 10 relations and paired HPO-only versus HPO-plus-local annotations for 10 paragraphs.

**Results.** Screening retained 61 of 201 review entries. The representation contained 78 defined nodes and 75 candidate subtype links across five levels. Twenty-five clinical concepts had direct/close HPO alignments. Among 144 positive/negative-related findings, descriptive full-mapping coverage increased from 67.4% to 85.4%. Both judges completed all evaluations. GPT rated local additions lower for evidence support and specificity but higher for context and information preservation; Claude showed opposite mean directions.

**Discussion.** Descriptive union coverage and annotation quality measured different properties. Local concepts complemented selected HPO mappings, but additive annotations introduced redundancy and unsupported specificity. Judge disagreement, selected samples and absence of independent clinical adjudication limit validity claims.

**Conclusion.** The taxonomy provides a reviewable representation of clinical symptom distinctions. Coverage gains did not establish consistent annotation-quality improvement. Independent adjudication and evaluation of an integrated annotation policy are needed.

**Keywords:** Schizophrenia; Phenotype; Ontologies; Natural Language Processing; Large Language Models

## Background and Significance

Schizophrenia narratives describe perceptual experiences, beliefs, emotional expression and motivated behavior at different levels of detail. Assessment guidelines identify clinically important phenomena, but a guideline does not itself provide a reusable structure for encoding every narrative description. The Canadian assessment guideline addresses diagnostic features alongside risk, functioning and differential considerations.[1] European Psychiatric Association guidance distinguishes five negative symptom domains and identifies limitations of historical assessment items.[2] Diagnostic descriptions also specify distinctions within positive symptoms, including different hallucination modalities and experiences involving thought or agency.[3] These sources contain complementary knowledge, but their terms cannot simply be combined into an undifferentiated symptom list.

A clinical taxonomy can organize this knowledge into defined concepts linked by justified subtype relationships. Such organization supports representation at the specificity permitted by the text: a command auditory hallucination is an auditory hallucination, whereas an unspecified hallucination cannot be assigned an auditory modality without further evidence. Related observations also require distinct meanings. Reduced social interaction concerns behavior, while asociality concerns reduced social motivation. Confusing them can add an interpretation that the narrative does not establish. A useful representation must therefore accommodate both detailed descriptions and incomplete information.

The Human Phenotype Ontology (HPO) provides an established vocabulary for phenotype annotation and computational comparison.[4] Its seizure subontology offers a relevant precedent: clinically informed restructuring supported descriptions at multiple granularities and propagation through subtype relationships.[5] That work motivates evaluating what a representation preserves from patient data, rather than treating a larger concept count as sufficient evidence of usefulness. For schizophrenia, the practical question is whether guideline-grounded local concepts complement existing HPO candidates without encouraging unsupported specificity.

## Objective

We followed the application-oriented principles of Ontology Development 101, which emphasize scope, terminology reuse, iterative class construction and separation of classes from other relationships.[6] We also adapted the recursive category-proposal and assignment approach of DISTILL.[7] Our objective was to develop a guideline-driven, HPO-aligned taxonomy of positive and negative symptoms and evaluate its suitability for encoding published schizophrenia narratives. We examined descriptive mapping coverage and separately assessed definitions, relations and case annotations using explicit large language model (LLM) judging rubrics. The study evaluates a local representation, not an official HPO revision or a diagnostic decision system.

## Materials and Methods

### Clinical sources and concept screening

Initial extraction used three source families: the Canadian assessment and diagnosis guideline, EPA negative symptom assessment guidance, and the World Health Organization ICD-10 Clinical Descriptions and Diagnostic Guidelines, restricted to schizophrenia section F20.[1,2,8] We extracted explicitly described symptoms, subjective experiences and observable manifestations from predefined diagnostic and assessment sections. Historical assessment vocabulary and relevant context were retained for subsequent review. Each occurrence remained traceable to a source location. Normalization shortened wording without assuming that similar labels were synonymous. The resulting inventory comprised source occurrences, subsequently integrated into review entries rather than presumed independent symptoms.

Screening preceded HPO alignment. We retained positive or negative symptom constructs, source-supported subtypes and necessary indicators or contrasts when their meaning was sufficiently clear for text encoding. We separated contextual qualifiers from symptom classes, excluded concepts outside the selected scope, and deferred expressions lacking adequate meaning or boundaries. Assessment origin alone was not an exclusion criterion: a scale item could remain if it denoted a clear clinical phenomenon. Conversely, an evaluative label such as poor rapport did not automatically justify a distinct symptom class. HPO match availability did not determine inclusion.

Definitions were subsequently reviewed using WHO ICD-11 clinical descriptions and glossary entries, EPA domain definitions, and additional professional sources where needed.[2,3] WHO ICD-11 therefore supplemented definition development but was not a fourth original extraction source. Definition records included the preferred label, local operational wording, source locator and boundary information. Source-derived components, composed subtypes and organizational categories were explicitly distinguished from directly source-grounded clinical definitions. All were paraphrases or local operational formulations. Definition availability was not treated as evidence of independent clinical validation.

Screening also preserved disagreements across sources instead of resolving them by majority mention. A concept appearing in several publications was not automatically better defined, because those publications could repeat terminology or address different purposes. Historical subtype wording remained evidence about a description rather than a current diagnostic classification. We did not infer that a phenomenon was specific to schizophrenia merely because a schizophrenia guideline mentioned it. These rules distinguish clinical relevance from diagnostic specificity.

### HPO alignment and local representation

We used the supplied HPO release dated September 1, 2026, containing 19,894 active terms. Candidate retrieval ranked token overlap across active labels, synonyms and definitions, supplemented by previously identified and targeted candidates. Retrieval considered the complete release rather than a restricted list of schizophrenia terms. Only selected candidates received semantic review; retrieval was neither embedding-based nor an exhaustive semantic adjudication of the ontology. Candidate-ranking scores were not acceptance thresholds.

The conversational LLM compared clinical meanings with candidate HPO definitions and ancestry. Relationships were recorded as direct, close, broader, narrower, related, insufficient evidence or unresolved. Broader and narrower describe the HPO candidate relative to the clinical concept. Direct and close candidates counted as accepted alignments under the current review; other categories preserved important differences or uncertainty. A shared label or synonym did not establish equivalence. A missing definition could prevent a defensible correspondence but did not prove that HPO lacked a suitable concept. Official HPO definitions remained unchanged.

Local concepts retained meanings needed for annotation even when an accepted HPO alignment was unavailable. Local identifiers therefore signify project representations, not necessarily new clinical constructs or demonstrated gaps in HPO. The definition revision preserved the previously proposed hierarchy and alignment decisions pending reassessment. This versioning decision allowed evaluation of a stable candidate structure, but it also means that the revised definitions did not receive a complete new edge-by-edge alignment audit before judging.

### Hierarchy construction

The conversational LLM constructed the candidate hierarchy in four documented rounds. First, it proposed alternative organizations and selected a phenomenon-type hierarchy with separate clinical groupings. Second, it assigned each retained clinical target to a candidate concept without unverified synonym merging. Third, it refined branches supported by sources, including hallucination modality and auditory content, delusional themes, altered agency and pleasure-related distinctions. Fourth, refinement stopped when no further source-supported distinctions were selected. This combined organization of specific concepts with proposal of broader categories follows the iterative orientation of Ontology Development 101.[6]

For each proposed subtype relation, the governing criterion was subsumption: every instance satisfying the child definition must also satisfy the parent definition. In logical notation, Child(x) implies Parent(x) for all x. Candidate review considered whether a counterexample could satisfy the child without satisfying the parent, and whether the connection instead represented an indicator or grouping relationship. The recorded graph distinguishes is_a, has_indicator and member_of. These labels are modeling conventions in the local representation, not a claim that all links have formal ontology axioms. Patient findings, assertion and time remain in a separate annotation layer.

DISTILL informed recursive category proposal, concept assignment and use of ancestry during refinement.[7] Its real-world drug vectors and numerical information-gain stopping rule were not implemented. Our stopping decision was source-guided judgment, with no computed epsilon or information-gain threshold. Construction and initial semantic review occurred within the conversational LLM workflow; later API judges evaluated selected artifacts independently of that conversation. Neither stage constituted independent expert adjudication. A supplemental structural check examined retained endpoints, duplicate edges, cycles and maximum subtype depth. Such checks assess graph structure, not clinical truth.

The intended competency questions concerned annotation and retrieval: which reported findings are specific auditory hallucinations; which social observations explicitly establish diminished drive; and which descriptions support only a broad or uncertain code? These questions guided scope, but no completed query-performance experiment is reported. Maximum depth was measured only along is_a paths, counting the root as the first level. Indicator and grouping links were excluded from this depth calculation. Multiple parents were permitted when each proposed subsumption was justified.

### Case corpus and descriptive mapping coverage

We assembled 20 PubMed-indexed reports with identifiable index-patient narratives and a reported schizophrenia diagnosis. Selection was purposive, combining eight previously shortlisted reports with twelve additional reports identified through targeted searches. Narrative accessibility and useful symptom detail guided inclusion; no systematic search yield or formal independent quality appraisal is claimed. One index narrative was analyzed per publication. Previously used reports, including the Molnar case,[9] remained exposed development material. Cross-publication patient duplication was not exhaustively excluded.

The conversational LLM extracted psychiatric, behavioral, cognitive, motor and functional observations from available patient sections and case-specific abstracts. Generic background statements, relatives, literature-review tables, aggregate scale totals and unrelated medical findings were excluded as index-patient symptom evidence. Repeated mentions of a normalized phenomenon within an article were combined, retaining evidence locations and stage information. Records represented reported, historical, explicitly absent or uncertain findings. Reported and historical records entered affirmed-finding coverage; absence and uncertainty remained separate. The primary scope was positive/negative-related findings, assigned before calculating coverage. This scope classification was exploratory rather than independently validated.

Each record received a full, partial or unresolved correspondence for HPO and for the 61 local clinical targets. Full required an adequate representation of the reported phenomenon at its stated granularity. Broader, narrower, related or uncertain interpretations were partial. The additional organizational nodes were not matching targets. Full coverage was the number of full correspondences divided by eligible records. Descriptive HPO-plus-local coverage used the better existing grade for each record. Thus, its increase is union coverage by construction, not an automatic routing experiment or accuracy against a reference standard. We report both the primary symptom scope and the broader affirmed-finding denominator.

Coverage depended on the adequacy of each selected correspondence, not on exact string identity. A synonym could support candidate retrieval while still requiring a boundary review. Likewise, a broad HPO candidate could be useful without receiving full credit for a more specific observation. We did not automatically add parent findings to inflate the evidence denominator. An improvement or resolution statement retained the earlier finding as historical evidence, and unreported information was not converted into explicit absence.

### Source-based LLM evaluation

We used GPT-6.2 Sol and Claude Sonnet 5.5 with medium reasoning effort, as recorded by the API requests and returned model identifiers. Effort settings are provider-specific and do not establish equal computational budgets. Each item received one stateless request per model, with no browsing or tools. Task A sampled 10 definitions; task B sampled 10 relationships; revised task C comprised two submissions for each of 10 focal paragraphs from 10 publications. The reported analysis includes 40 successful judgments per model. Earlier local-only C results were excluded from this comparison.

Task A supplied the target definition, clinical source excerpts and neighboring definitions. It scored source fidelity, boundary clarity and operational clarity. Neighbor availability varied: some targets had several clinically informative contrasts, whereas others had only a broad parent. Task B supplied the proposed typed relation, endpoint definitions, source material and a comparison catalog. It scored subsumption validity, relation-type correctness and placement specificity. Seven sampled links were retained candidates; three previously rejected subtype proposals served as challenge items. Their retained/rejected status was hidden. Subsumption and placement were not applicable to indicator or membership links.

Task C reviewed submitted annotations against the focal paragraph, cited supporting passages and neighboring context within the same section where available. Seventeen reports had usable XML paragraph caches; the three reports supported only by earlier web review were ineligible for these packets. Sampling preserved the previously selected ten paragraphs and considered publication balance and scope/assertion diversity, not prior mapping success. Annotations included proposed findings, concepts, patient attribution, assertion, time and evidence references. Judges could challenge the extraction itself. Earlier extracted findings were submissions to assess, not reference answers.

The revised contrast was HPO-only versus HPO plus local additions. The baseline retained all existing HPO candidate annotations, including imperfect mappings. The extended submission preserved that baseline and added local candidates unless a frozen direct/close HPO counterpart already appeared for the same evidence. Selection did not consult earlier full/partial/unresolved grades or judge scores. This was an additive comparison, not replacement of weak HPO candidates. Both submissions received identical source passages and the same comparison catalog. Concept identifiers were masked and condition order shuffled. Earlier verdicts, construction decisions and expected gains were withheld. Clinical wording could still reveal origin, so complete blinding is not claimed.

Task C scored evidence support, appropriate specificity, context fidelity and information preservation. All criteria used anchored integer scores from 1 to 5: fundamental failure, major limitations, material partial fulfillment, minor limitations and full fulfillment. Insufficient evidence and nonapplicability were explicit statuses without numeric scores. Rubrics did not reward annotation count or hierarchy depth. We summarized each criterion using assessed-score means and medians. For each paragraph and criterion, the paired difference equaled the extended score minus the baseline score. We also counted higher, equal and lower scores, and separated paragraphs with additions from unchanged submissions. No composite quality score or inferential significance test was used.

For model m and criterion r, the mean was the sum of numeric scores divided by the number of assessed items, denoted V(m,r). Paired differences used only paragraphs with numeric scores in both conditions. Inter-model agreement was summarized using exact agreement, agreement within one point, and linear-weighted Cohen's kappa. Linear disagreement weights were the absolute score difference divided by four. Expected disagreement used the product of marginal score proportions. These descriptive statistics concern agreement between judges, not agreement with clinical truth.

## Results

### Concept inventory, alignment and hierarchy

Extraction produced 242 source-concept occurrences and 201 integrated review entries. Screening retained 61, placed 45 outside scope, designated 35 as context or qualifiers, and deferred 60 (Table 1). Among retained concepts, 12 alignments were direct and 13 close, yielding an accepted candidate alignment rate of 25/61 (41.0%). Other judgments were 16 broader, one narrower, 13 related, five insufficient-evidence and one unresolved correspondence. Sixty concepts had selected candidate identifiers representing 33 distinct HPO terms. These counts describe reviewed candidates rather than confirmed ontology deficits.

The representation contained 78 nodes: 61 clinical concepts, 15 proposed intermediate categories and two clinical grouping nodes. All had local definitions. Provenance comprised 37 source-grounded definitions, 13 source-derived components, 13 source-composed subtypes, one ontology-assisted definition, 12 organizational definitions and two grouping definitions. There were 75 retained candidate is_a links, 11 indicator links and 10 membership links, alongside nine rejected proposals. The subtype graph had no detected cycles and reached five levels including the root. Positive and negative clinical groupings remained outside that subtype path. Appendix A lists all nodes and typed links.

The distinction between alogia and reduced speech quantity illustrates the representation strategy. The local indicator preserves reduced verbal output without requiring the complete domain construct. HPO Poor speech was an insufficient-evidence candidate for alogia because the frozen entry lacked a definition establishing the intended quantity/elaboration meaning. In contrast, auditory hallucination had a direct HPO alignment. Local definition writing therefore served both existing alignments and additional distinctions; it did not amount to defining 78 novel symptoms.

**Table 1. Clinical screening, candidate alignment and representation structure**

| Measure | Count |
|---|---|
| Source-concept occurrences / integrated entries | 242 / 201 |
| Screening: retained / outside scope / context / deferred | 61 / 45 / 35 / 60 |
| HPO alignments: direct / close | 12 / 13 |
| HPO candidate broader / narrower | 16 / 1 |
| Related / insufficient evidence / unresolved | 13 / 5 / 1 |
| Nodes: clinical / intermediate / clinical grouping | 61 / 15 / 2 |
| Retained is_a / has_indicator / member_of links | 75 / 11 / 10 |
| Rejected candidate links | 9 |
| Maximum levels including root / is_a edge depth | 5 / 4 |

Alignment directions describe the HPO candidate relative to the clinical target. Counts describe candidate judgments. Intermediate and grouping nodes are not additional symptom matching targets.

### Coverage of the 20-report corpus

The ledger contained 326 evidence records: 221 reported, 59 historical, 34 explicitly absent and 12 uncertain. The affirmed/historical denominator was 280, including 144 positive/negative-related records. Within that primary scope, HPO provided 97 full correspondences (67.4%), and the descriptive union provided 123 (85.4%), an increase of 26 records or 18.1 percentage points (Table 2). Across all 280 eligible records, full coverage increased from 181 (64.6%) to 207 (73.9%), a 9.3-point difference. Selected HPO candidates involved 45 distinct identifiers within the primary scope and 87 across all affirmed/historical records.

These totals are pooled evidence-record proportions, not averages of publication percentages or counts of independent patients. The extension retained HPO coverage for out-of-scope findings rather than requiring every finding to map to a local concept. The union cannot decrease under its scoring rule. Its higher coverage therefore demonstrates complementarity of the existing candidate judgments, while leaving extraction completeness, mapping correctness and candidate-search misses open to review.

**Table 2. Descriptive full-mapping coverage across 20 published reports**

| Evidence scope | Eligible records | HPO-only full | Union full | Gain (pp) |
|---|---|---|---|---|
| Positive/negative-related | 144 | 97 (67.4%) | 123 (85.4%) | 18.1 |
| All reported/historical findings | 280 | 181 (64.6%) | 207 (73.9%) | 9.3 |

Union uses the better existing HPO/local grade per record. It is descriptive complementarity, not an evaluated automatic selection policy, precision, recall or accuracy. Explicitly absent and uncertain records are excluded from these denominators. pp, percentage points.

### Definition and relationship judgments

Both models completed the definition and relationship samples. For definitions, GPT mean scores were 3.78 for source fidelity, 3.70 for boundary clarity and 3.60 for operational clarity. Claude means were 3.70, 2.90 and 3.00, respectively (Table 3). GPT abstained on one source-fidelity judgment, leaving nine numeric scores for that criterion. All other definition means used ten scores. Claude assigned operational clarity a score of three for every definition. Exact inter-model agreement was 7/29 numeric criterion pairs, whereas 27/29 differed by no more than one point.

Among retained relationships, subsumption means were 4.00 for GPT and 4.25 for Claude, based on four subtype links. Relation-type means were 5.00 and 4.00 across all seven retained links; placement means were 3.50 and 4.00 across four subtype links. For the three challenge proposals, GPT means were 1.00, 1.33 and 3.67, and Claude means were 3.00, 3.33 and 3.33. Placement scores do not override invalid subsumption. The largest retained placement disagreement concerned alogia under Speech or language finding, scored one by GPT and five by Claude. These results identify review targets rather than certify the full graph.

Across relationship criteria, the models agreed exactly on 3/24 numeric pairs and within one point on 16/24. Linear-weighted kappa was 0.219 for relationships and -0.015 for definitions. Nonapplicable relationship criteria and the single definition abstention were excluded. The low agreement estimates should be interpreted alongside the small selected samples and differences in how the models used the score scale, rather than treated as population-level reliability estimates.

**Table 3. Definition and relation judgments: mean score (assessed n)**

| Sample | Criterion | GPT-6.2 Sol | Claude Sonnet 5.5 |
|---|---|---|---|
| Definitions | A1 Source fidelity | 3.78 (9) | 3.70 (10) |
| Definitions | A2 Boundary clarity | 3.70 (10) | 2.90 (10) |
| Definitions | A3 Operational clarity | 3.60 (10) | 3.00 (10) |
| Retained links | B1 Subsumption | 4.00 (4) | 4.25 (4) |
| Retained links | B2 Relation type | 5.00 (7) | 4.00 (7) |
| Retained links | B3 Placement | 3.50 (4) | 4.00 (4) |
| Challenge links | B1 Subsumption | 1.00 (3) | 3.00 (3) |
| Challenge links | B2 Relation type | 1.33 (3) | 3.33 (3) |
| Challenge links | B3 Placement | 3.67 (3) | 3.33 (3) |

Scores range from 1 to 5. B1/B3 apply only to is_a links. Challenge links are rejected proposals, not retained hierarchy edges. Placement scores cannot establish the validity of a relation.

### Revised HPO-plus-extension comparison

Both models completed all 20 revised C submissions. Six paragraph pairs received 12 additional candidate annotations in total; four pairs had identical baseline and extended submissions. Each criterion had ten numeric scores per condition and model. GPT rated the extended condition lower for evidence support and specificity, with mean paired differences of -0.60 and -0.50, but higher for context fidelity and information preservation, with differences of +0.30 and +0.20. Claude showed the opposite directions: +0.10, +0.20, -0.10 and -0.20 (Table 4). No criterion showed the same direction of mean improvement in both judges.

For GPT evidence support, eight pairs tied and two favored baseline; for Claude, nine tied and one favored extension. On the six pairs with additions, evidence-support differences averaged -1.00 for GPT and +0.17 for Claude. Some identical submissions received different specificity or context scores in separate calls. Thus, small mean changes partly reflected judge variability. Qualitative issues included duplicate broad/specific annotations, inappropriate inference of externally controlled actions, and a thought-broadcasting code that reversed whose thoughts were accessible. The judges did not resolve every issue consistently.

Across the 20 revised submissions, criterion-specific exact inter-model agreement ranged from 15% to 50%, while agreement within one point ranged from 70% to 90%. Linear-weighted kappa ranged from 0.014 for information preservation to 0.245 for evidence support. These values summarize paired scores on the same submissions and should not be confused with extension-minus-baseline differences. Complete raw rationales and paragraph identifiers remain available for examining individual disagreements.

**Table 4. Revised paired case-annotation judgments**

| Judge | Criterion | HPO only | HPO + local | Paired delta | Higher/tie/lower |
|---|---|---|---|---|---|
| GPT | C1 | 3.20 | 2.60 | -0.60 | 0/8/2 |
| GPT | C2 | 2.50 | 2.00 | -0.50 | 0/6/4 |
| GPT | C3 | 3.10 | 3.40 | +0.30 | 3/6/1 |
| GPT | C4 | 2.80 | 3.00 | +0.20 | 3/6/1 |
| Claude | C1 | 2.80 | 2.90 | +0.10 | 1/9/0 |
| Claude | C2 | 2.80 | 3.00 | +0.20 | 2/8/0 |
| Claude | C3 | 3.50 | 3.40 | -0.10 | 1/7/2 |
| Claude | C4 | 2.90 | 2.70 | -0.20 | 0/8/2 |

n=10 per condition and criterion. Delta is extension minus baseline. C1, evidence support; C2, specificity; C3, context fidelity; C4, information preservation. Six pairs contain additions; four are identical submissions. All numeric-pair medians of the paired difference are zero.

## Discussion

### Representation coverage and annotation fidelity

The study produced a source-linked symptom representation and showed why representation coverage and annotation fidelity require separate evaluation. The local concepts increased descriptive union coverage, particularly within the intended positive/negative scope. However, the revised paired experiment did not establish a consistent quality advantage over HPO-only annotations. A vocabulary can offer an adequate concept while a submitted annotation still chooses it incorrectly, adds unsupported detail or mishandles time. The results therefore support further investigation of useful clinical distinctions, not an unconditional claim that adding local concepts improves annotation.

The additive C design is especially informative about this separation. It preserved imperfect baseline annotations and could add a narrower candidate without removing a broader or conflicting one. This exposes the cost of treating extension as simple accumulation. Duplicate annotations can obscure whether one finding has multiple descriptions or whether several findings are asserted. A subsequent integrated annotation policy should specify when a local representation supplements, refines or replaces an HPO candidate. That policy must be fixed before evaluation and applied without selecting whichever output obtains the higher judge score.

The taxonomy offers a concrete contribution beyond a guideline list: explicit clinical definitions, a proposed subtype structure and distinct indicator/grouping relations that can be inspected and revised. This approach is compatible with reuse of HPO without implying that every unmatched target requires a new official term. The seizure subontology precedent illustrates the value of clinically coherent concepts and inference across granularities.[5] Our work has not demonstrated comparable propagation benefits. The present comparison concerns candidate annotations and does not isolate the effect of hierarchy from definitions, concept availability or annotation choices.

### Evaluation limitations and next steps

LLM judgments were useful for locating problems but were not a clinical reference standard. The two judges disagreed on both score levels and the direction of condition differences, and repeated identical submissions sometimes received different scores. Task A also exposed a design limitation: boundary clarity depends on relevant contrast definitions and source evidence, which were unevenly available across targets. A future review should specify clinically confusable concepts for each definition, distinguish overlap from incorrect boundaries, and permit abstention when the supplied material cannot support the distinction.

The hierarchy remains a candidate clinical model. Definition revisions were not followed by independent re-adjudication of every relation, and structural consistency does not prove semantic subsumption. The relationship sample included only four retained subtype links, three other retained links and three challenge proposals. These deliberately selected items cannot estimate accuracy across all 75 subtype links. Claims about domain membership likewise require caution: an indicator may justify recording an observation without justifying a complete negative symptom domain. Expert review should examine source fidelity and counterexamples separately from placement preferences.

The case corpus is small, purposive and enriched for detailed or unusual published presentations. It does not represent routine clinical documentation, prevalence or treatment response. Normalized within-article records combine repeated mentions and may mix stages, limiting independence. Scope assignments and extraction completeness lack an adjudicated reference set. Ten paragraphs from accessible reports underwent judging, leaving much of the 20-report corpus unevaluated by that procedure. Molnar and other previously used reports were exposed throughout development, so neither corpus analysis should be described as a held-out evaluation.

Next steps should prioritize independent clinical adjudication, a fixed annotation policy and evidence-based competency tests. These tests could ask whether broad auditory-hallucination retrieval includes supported command-hallucination annotations while excluding unspecified hallucinations, or whether reduced social interaction can be retrieved without asserting reduced motivation. Such tests would evaluate the practical consequences of graph structure. A larger publication-separated evaluation with clinically adjudicated findings would then permit retrieval precision and recall. Until that work is completed, the appropriate claim is a reproducible, reviewable local representation with descriptive coverage gains and mixed source-based quality judgments.

A further limitation concerns what counts as a symptom instance. A taxonomy classifies clinical phenomena, whereas a patient may exhibit several phenomena that share components. Treating the patient as the instance of every symptom class can confuse co-occurrence with subsumption. Our typed links reduce this ambiguity by recording domain indicators separately, but the current representation does not fully formalize those semantics. Future specification should define whether links apply to symptom episodes, observations or domain-level assessments before implementing automatic inference over patient records.

## Conclusion

A guideline-driven, HPO-aligned taxonomy organized 61 clinical concepts within a 78-node representation and increased descriptive full-mapping coverage in published positive/negative symptom findings. Source-based LLM evaluation identified important limitations and did not show consistent annotation-quality improvement from local additions. Future validation should test an integrated annotation policy, adjudicate clinical boundaries and evaluate the consequences of hierarchy through explicit retrieval tasks.

## Acknowledgments

This work was prepared as a BINF G4003 course project. Additional acknowledgments require author confirmation.

## Competing interests

Declaration to be completed by the author before submission.

## Funding

Funding statement to be confirmed by the author before submission.

## Author contributions

Author contribution statement to be confirmed before submission. LLM assistance is disclosed separately and does not confer authorship.

## Data availability

The accompanying supplement lists the taxonomy, definitions, provenance and typed links. Case evidence derives from the publications listed in Appendix C. Evaluation inputs and outputs are maintained locally; a public archival location and redistribution permissions have not been established.

## Ethics statement

This analysis reused published case narratives and did not recruit participants or access private clinical records. No institutional ethics determination is claimed.

## Use of artificial intelligence

Conversational LLM assistance supported concept extraction, normalization, local definitions, candidate hierarchy construction, case mapping and manuscript drafting. GPT-6.2 Sol and Claude Sonnet 5.5 provided source-based rubric judgments through separate API calls, as described in Methods. AI outputs have not received independent clinical adjudication. The author must review the draft, verify its scientific claims and references, and take responsibility for the final text. No generative artwork was used.

## References

1. Addington D, Abidi S, Garcia-Ortega I, et al. Canadian Guidelines for the Assessment and Diagnosis of Patients with Schizophrenia Spectrum and Other Psychotic Disorders. Can J Psychiatry. 2017;62:594-603. doi:10.1177/0706743717719899. https://doi.org/10.1177/0706743717719899

2. Galderisi S, Mucci A, Dollfus S, et al. EPA guidance on assessment of negative symptoms in schizophrenia. Eur Psychiatry. 2021;64:e23. doi:10.1192/j.eurpsy.2021.11. https://doi.org/10.1192/j.eurpsy.2021.11

3. World Health Organization. Clinical descriptions and diagnostic requirements for ICD-11 mental, behavioural and neurodevelopmental disorders. Geneva: World Health Organization; 2024. https://www.who.int/publications/i/item/9789240077263

4. Gargano MA, Matentzoglu N, Coleman B, et al. The Human Phenotype Ontology in 2024: phenotypes around the world. Nucleic Acids Res. 2024;52:D1333-D1346. doi:10.1093/nar/gkad1005. https://doi.org/10.1093/nar/gkad1005

5. Lewis-Smith D, Galer PD, Balagura G, et al. Modeling seizures in the Human Phenotype Ontology according to contemporary ILAE concepts makes big phenotypic data tractable. Epilepsia. 2021;62:1293-1305. doi:10.1111/epi.16908. https://doi.org/10.1111/epi.16908

6. Noy NF, McGuinness DL. Ontology Development 101: A Guide to Creating Your First Ontology. Stanford Knowledge Systems Laboratory Technical Report KSL-01-05; 2001. https://protege.stanford.edu/publications/ontology_development/ontology101-noy-mcguinness.html

7. Fang Y, Ryan P, Weng C. Knowledge-guided generative artificial intelligence for automated taxonomy learning from drug labels. J Am Med Inform Assoc. 2024;31:2065-2075. doi:10.1093/jamia/ocae105. https://doi.org/10.1093/jamia/ocae105

8. World Health Organization. The ICD-10 classification of mental and behavioural disorders: clinical descriptions and diagnostic guidelines. Geneva: World Health Organization; 1992. https://www.who.int/docs/default-source/classification/other-classifications/9241544228_eng.pdf

9. Molnar MJ, Jimoh IJ, Zeke H, et al. Early-Onset Schizophrenia With Predominantly Negative Symptoms: A Case Study of a Drug-Naive Female Patient Treated With Cariprazine. Front Pharmacol. 2020;11:477. doi:10.3389/fphar.2020.00477. https://doi.org/10.3389/fphar.2020.00477

## Supplementary material

Appendix A provides all 78 node definitions and the 96 retained typed links. Appendix B provides the full judging rubrics and sampled A/B items. Appendix C lists the 20 case reports and article-level descriptive coverage.

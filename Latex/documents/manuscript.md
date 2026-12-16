# A Guideline-Driven Taxonomy of Positive and Negative Symptoms in Schizophrenia

Michelle Dai | BINF G4003

## Abstract

**Objective** To organize clinical findings relevant to schizophrenia and assess how well the Human Phenotype Ontology (HPO) preserves their meaning.

**Materials and Methods** We extracted terms and definitions from diagnostic standards, guidelines and assessment instruments. We constructed a hierarchy independently of HPO, separating subtype relations from conditional evidence and symptom group membership. We compared clinical concepts with HPO definitions and ancestral constraints.

**Results** The taxonomy contained 53 clinical phenomena, 28 conditional indicators and 11 related findings. Its 106 nodes were connected by 230 relationships. Nine of 92 clinical concepts had Exact HPO matches and 12 had Close matches (combined 22.8%). Correspondence was higher for phenomena (30.2%) than for indicators (14.3%). Eight concepts qualified for direct identifier reuse. Only 10 of 110 subtype links had distinct Exact or Close endpoints, all involving hallucinations or delusions.

**Discussion** Clinical role influenced the interpretation of coverage. A term could preserve an observation while omitting its clinical significance, or imply restrictions unsupported by the observation.

**Conclusion** Separating findings from the evidence used to infer them makes the limits of HPO representation explicit. Independent clinical review and testing on patient narratives are needed.

**Keywords** Schizophrenia, positive symptoms, negative symptoms, clinical taxonomy, Human Phenotype Ontology

# Background and significance

A patient gives short answers throughout an interview. A researcher searching for reduced speech output would want to retrieve that observation. A researcher studying alogia would also want to know whether the patient had opportunities to elaborate, whether the interviewer asked only closed questions, and whether guardedness could explain the replies. Assigning both concepts from the same observation would obscure the distinction that the second researcher needs.

Clinical guidelines and diagnostic manuals describe what to assess in schizophrenia [1–3]. Rating instruments separate aspects of a presentation into items that can be scored. These sources serve different purposes. An item may capture an observable behavior, a subjective experience or a clinician's interpretation of several observations. Combining their labels into a single list leaves the reader to decide which meanings can be inherited and which require additional evidence.

The Human Phenotype Ontology (HPO) provides identifiers and hierarchical relationships for sharing phenotype data [4]. Work on seizure phenotypes illustrates how clinical distinctions can guide the organization of an ontology [5]. For schizophrenia, the relevant question is how much meaning survives when a finding is represented by an HPO identifier. A code that captures hearing a sound may omit whether a voice gave a command. A more specific code can introduce an equally consequential error if it implies a feature the patient never described.

# Objective

We developed a taxonomy of findings relevant to positive and negative symptoms in schizophrenia and examined how closely HPO represents each finding. We asked which distinctions require separate concepts, when an observation supports a symptom inference, and how often HPO provides an equivalent or closely corresponding term.

# Materials and methods

## Source selection and concept formation

We purposively selected diagnostic standards, assessment guidelines, consensus descriptions and symptom instruments. Sources included Canadian and European Psychiatric Association guidance, the ICD-11 clinical descriptions, ICD-10 diagnostic guidelines and DSM-5-TR [1–3,6,7]. Assessment materials included the Scales for the Assessment of Positive and Negative Symptoms, the Positive and Negative Syndrome Scale, the Brief Negative Symptom Scale (BNSS), the Clinical Assessment Interview for Negative Symptoms and the Psychotic Symptom Rating Scales. We used the available manuals, forms and instrument publications. Access to individual rating anchors was incomplete.

We extracted each document separately, recording the original expression, its location and any accompanying definition or description. We distinguished explicit definitions from examples and retained the source wording alongside proposed clinical labels. We compared expressions in context before consolidating equivalent meanings. We retained distinctions in perceptual modality, direction of thought access, the experience of an event and the belief offered to explain it.

The normalization review traced 341 source records across 186 entries. One entry could express several findings, and several records could support the same concept. We reviewed 126 normalized candidates for clinical relevance, definitional support and independence from other concepts. We represented attributes and assessment modalities separately from the findings they qualified. When an original source lacked a definition, we sought a corresponding definition in another authoritative source and recorded where local synthesis remained necessary.

## Building and testing the hierarchy

We constructed the clinical hierarchy before examining HPO candidates. We used iterative grouping and refinement informed by ontology development principles and knowledge-guided taxonomy learning [8,9]. For each proposed subtype relation, we compared the child and parent definitions and sought an example that would satisfy the child while violating the parent. We considered a more specific parent when its defining restrictions applied to every instance. Multiple parents were permissible when the child satisfied each independently.

We distinguished three relationships. A subtype inherits the defining restrictions of its parents. A conditional indicator can support a clinical interpretation when specified conditions hold. Membership places a finding in a positive or negative symptom retrieval group and records its role. Only subtype links support automatic inheritance. We examined alternative explanations for indicators and tested graph behavior with 51 predefined questions about retrieval and inference.

## HPO search and semantic review

We searched all 19,894 active terms in the September 1, 2026 HPO release. Searches used character sequences of length four in labels and synonyms, stemmed definition words and expanded queries incorporating source expressions. Each route returned up to 80 ranked hits. We inspected neighboring terms and compared candidate definitions, synonyms and ancestral restrictions. The clinical concept, including its required inherited constraints, was the unit of comparison. Organizational classes and retrieval groups were excluded from the clinical denominator.

We asked whether every instance of the clinical concept satisfied the HPO definition and whether the converse held. Exact required both directions under the selected interpretation. Broader meant that HPO included the clinical concept and additional instances. Narrower meant that the HPO term covered a subset. Close indicated the same central event with a limited unresolved difference. Related indicated material overlap with different defining conditions. We recorded No adequate match when the search yielded no suitable candidate and Unresolved when the evidence did not support a decision.

We distinguished the nearest semantic candidate from an identifier suitable for use without adding unsupported information. A broader alternative had to preserve a meaningful clinical feature. We withheld direct reuse when an ancestor contradicted the intended sense. We also inspected HPO identifiers selected for multiple clinical concepts to determine whether a shared representation would obscure a distinction.

## Analysis

We report counts and percentages for the entire inventory and separately by clinical role and symptom dimension. Exact plus Close measures semantic proximity. We examined sensitivity to three readings of the same evidence. The strict reading applied explicit entry requirements literally. The hierarchy-aware reading tested their compatibility with related classes. The primary interpretation weighed the defining event against contextual qualifications and recorded unresolved inheritance concerns separately.

For each direct local subtype link, we checked whether its endpoints had distinct HPO identifiers meeting the mapping criterion. We then looked for a direct parent or a more distant ancestor in the same direction. The analysis was descriptive. The same AI-assisted review process informed construction and mapping, with no independent clinical adjudication.

# Results

## Composition and evidence

Of 126 candidates, 19 represented attributes and four represented modalities. Four were consolidated with other concepts, six were deferred and one was excluded. The resulting 92 clinical concepts comprised 53 phenomena, 28 conditional indicators and 11 related findings (Table 1). Of the 53 phenomena, 40 concerned positive symptoms and 13 concerned negative symptoms.

An explicit original definition supported 32 concepts. Original descriptive or operational material supported 28, and another authoritative source supplied the definition for 18. Three definitions combined supported components and 11 required local synthesis. These differences in evidence are important when interpreting agreement with an ontology term.

**Table 1. Clinical findings by dimension and role.**

| Role | Positive | Negative | Total |
| --- | --- | --- | --- |
| Phenomenon | 40 | 13 | 53 |
| Conditional indicator | 9 | 19 | 28 |
| Related finding | 7 | 4 | 11 |
| Total | 56 | 36 | 92 |

## Hierarchical organization

The taxonomy contained 106 nodes. The 92 clinical concepts and 12 organizational classes formed a directed acyclic graph rooted at Psychiatric clinical finding. Two retrieval groups sat outside the subtype hierarchy. The longest path spanned six levels including the root. Seven concepts had multiple direct parents.

Of 110 subtype links, 32 joined clinical concepts, 67 connected a clinical concept to an organizational class and 11 connected organizational classes. The graph also contained 28 indicator links and 92 qualified membership links, for 230 relationships. All 51 internal checks passed.

A command auditory hallucination inherits the properties of a verbal auditory hallucination, an auditory hallucination and a hallucination. A search for hallucinations can therefore retrieve a command experience. In contrast, poverty of speech and reduced spontaneous elaboration share a speech and language parent with alogia. Either observation can prompt assessment of alogia without automatically classifying the patient as having it.

## Correspondence with HPO

Nine concepts had an Exact match (9.8%) and 12 had a Close match (13.0%). Related was the largest category (34/92, 37.0%). In 32 comparisons, one definition encompassed the other (Table 2). The search yielded a selected candidate for 87 concepts, encompassing 57 distinct HPO identifiers.

**Table 2. HPO scope relative to each clinical concept.**

| Relation | Count | Percent |
| --- | --- | --- |
| Exact | 9 | 9.8 |
| Close | 12 | 13.0 |
| Broader | 22 | 23.9 |
| Narrower | 10 | 10.9 |
| Related | 34 | 37.0 |
| No adequate match | 3 | 3.3 |
| Unresolved | 2 | 2.2 |

Exact or Close correspondence was more frequent for phenomena (16/53, 30.2%) than for conditional indicators (4/28, 14.3%) or related findings (1/11, 9.1%). The corresponding proportions were 16/56 (28.6%) for positive and 5/36 (13.9%) for negative findings. The groups differed in composition, particularly in the proportion of conditional indicators.

## Identifier reuse and information loss

Eight concepts met the criteria for direct identifier reuse. For another 42, a broader term could preserve part of the meaning under specified conditions. These 50 options used 21 HPO identifiers. The remaining 42 concepts lacked an option meeting the reuse criteria.

Somatic hallucinations illustrate the distinction between entry meaning and inherited meaning. The local definition specifies an internally located bodily sensation. Visceral hallucination (HP:5200215) describes internal sensations, yet the higher-level Hallucination entry (HP:0000738) invokes external space. We retained the entry-level Exact judgment and withheld automatic reuse.

Eighteen identifiers were selected for multiple clinical concepts. Six clusters showed a loss of distinction under a meaningful shared representation. Three mixed common scope with partial associations, and nine arose from imperfect comparisons. For example, an auditory code can preserve the sound component of thought echo while omitting the experience of hearing one's own thoughts.

## Sensitivity and structural comparison

The strict interpretation yielded 17 Exact or Close mappings (18.5%), the hierarchy-aware interpretation 19 (20.7%) and the primary interpretation 21 (22.8%). The corresponding Exact counts were 10, two and nine. Combining Exact and Close therefore obscured substantial variation in judgments of equivalence.

No direct subtype link had two Exact endpoints. Allowing Close endpoints made 10 of 110 links comparable. Eight corresponded to direct HPO links and two to longer paths in the same direction. All ten involved one of two parents, Hallucinations or Delusions. The remaining 100 links could not be evaluated under this criterion.

# Discussion

The strongest correspondence with HPO occurred among clinical phenomena. Restricting the analysis to those phenomena would yield a proximity estimate of 30.2%. Including the observations and related findings that clinicians may document brings that estimate to 22.8%. The denominator therefore changes the question being answered. The first estimate concerns symptom constructs, while the second also reflects the vocabulary needed to describe evidence for those constructs.

## Implications for clinical retrieval

The distinction between inheritance and evidence changes which records a search would return. A researcher interested in speech quantity could retrieve poverty of speech directly. A researcher interested in alogia could retrieve assessed cases and separately inspect records containing suggestive observations. Keeping these results separate would let the researcher broaden a search without silently changing the case definition.

This distinction also matters when comparing symptom dimensions. Conditional indicators comprised 19 of 36 negative findings and nine of 56 positive findings. A lower correspondence rate for the negative group may partly reflect the kinds of concepts selected. The observed difference cannot establish a general deficit in HPO representation of negative symptoms.

## Implications for ontology alignment

The nearest HPO term and the most defensible coding choice answer different questions. A close candidate can identify precisely where meanings diverge. A broader identifier may be preferable for exchange if the receiving system would infer an unsupported feature from the closer candidate. In such cases a local qualifier could preserve the omitted information, provided that its meaning remains accessible to the recipient.

Structural agreement was concentrated in two branches. A change in the interpretation of either parent could affect several comparisons simultaneously. The ten links provide useful examples for review but little evidence about the organization of other branches, particularly negative symptoms. Independent assessment of local parent choices remains necessary even where HPO offers no comparable pair.

## Limitations and next steps

The sources were selected purposively. Access to scale materials varied, and repeated descriptions across documents do not constitute independent corroboration. Several definitions depend on local interpretation. Search ranking may have missed relevant HPO terms, and natural-language descriptions can leave necessary conditions ambiguous. The sensitivity analyses share evidence and a reviewer and cannot estimate interrater reliability.

The internal questions test whether the graph implements its intended behavior. They cannot determine whether clinicians endorse its definitions or whether the representation improves retrieval. Independent reviewers should examine the source evidence, challenge multiple-parent placements and assess mapping direction without seeing the proposed decisions. A subsequent study could compare HPO alone with HPO supplemented by local concepts on unseen narratives, measuring evidence support, specificity, context fidelity and information preservation.

# Conclusion

The taxonomy separates 53 clinical phenomena from 39 indicators and related findings while retaining links between them. HPO supplied an Exact or Close candidate for 21 of 92 concepts, and eight met the criteria for direct reuse. These findings identify where clinical meaning may be lost during coding and which decisions require review before the taxonomy is applied to patient narratives.

## Acknowledgments

This work was prepared for BINF G4003.

## Competing interests

Author declaration pending.

## Funding

Author confirmation pending.

## Author contributions

Author confirmation pending.

## Data availability

The supplement provides definitions, relationships and concept-level mappings. Machine-readable tables accompany the manuscript. Source materials remain subject to their respective licenses.

## Ethics statement

This terminology study used published materials and ontology entries. It involved no recruitment or access to private clinical records.

## Use of artificial intelligence

Conversational AI assisted with extraction, definition synthesis, hierarchy construction, HPO comparisons and drafting. The proposed classifications await independent clinical adjudication.

## Supplementary material

Appendix A lists concepts and sources, Appendix B lists relationships and Appendix C reports HPO comparisons.

# References

1. Addington D, Abidi S, Garcia-Ortega I, et al. Canadian Guidelines for the Assessment and Diagnosis of Patients with Schizophrenia Spectrum and Other Psychotic Disorders. Can J Psychiatry. 2017;62:594-603. doi:10.1177/0706743717719899.

2. Galderisi S, Mucci A, Dollfus S, et al. EPA guidance on assessment of negative symptoms in schizophrenia. Eur Psychiatry. 2021;64:e23. doi:10.1192/j.eurpsy.2021.11.

3. World Health Organization. Clinical descriptions and diagnostic requirements for ICD-11 mental, behavioural and neurodevelopmental disorders. Geneva: World Health Organization; 2024.

4. Gargano MA, Matentzoglu N, Coleman B, et al. The Human Phenotype Ontology in 2024: phenotypes around the world. Nucleic Acids Res. 2024;52:D1333-D1346. doi:10.1093/nar/gkad1005.

5. Lewis-Smith D, Galer PD, Balagura G, et al. Modeling seizures in the Human Phenotype Ontology according to contemporary ILAE concepts makes big phenotypic data tractable. Epilepsia. 2021;62:1293-1305. doi:10.1111/epi.16908.

6. World Health Organization. The ICD-10 classification of mental and behavioural disorders: clinical descriptions and diagnostic guidelines. Geneva: World Health Organization; 1992.

7. American Psychiatric Association. Diagnostic and Statistical Manual of Mental Disorders. 5th ed, text revision. Washington, DC: American Psychiatric Association Publishing, 2022.

8. Noy NF, McGuinness DL. Ontology Development 101: A Guide to Creating Your First Ontology. Stanford Knowledge Systems Laboratory Technical Report KSL-01-05; 2001.

9. Fang Y, Ryan P, Weng C. Knowledge-guided generative artificial intelligence for automated taxonomy learning from drug labels. J Am Med Inform Assoc. 2024;31:2065-2075. doi:10.1093/jamia/ocae105.
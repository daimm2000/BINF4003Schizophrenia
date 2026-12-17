from pathlib import Path
import json,csv,re,shutil
w=Path('overleaf'); out=Path('..'); E=out/'hpo_extension_v11'
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def esc(s):
 return ''.join({'&':r'\&','%':r'\%','_':r'\_','#':r'\#','$':r'\$','{':r'\{','}':r'\}','→':r'$\rightarrow$','≤':r'$\leq$','≥':r'$\geq$','−':'-','ε':r'$\epsilon$'}.get(c,c) for c in s)
body=(w/'body.tex').read_text()
intro=body[:body.index(r'\section*{Objective}')]
methods=body[body.index(r'\subsection*{Source selection}'):body.index(r'\subsection*{Building')] if r'\subsection*{Source selection}' in body else body[body.index(r'\subsection*{Source selection'):body.index(r'\subsection*{Building')]
(w/'body.tex').write_text(intro+r'''\section*{Objective}

We developed an HPO-based taxonomy for positive and negative symptoms of schizophrenia. We examined which clinical distinctions could be represented by existing HPO terms and how accurately a focused extension could encode the same case narratives.

\section*{Materials and methods}

'''+methods+r'''\subsection*{Extraction of relevant HPO terms and integration}

We extracted the HPO component independently of the clinical source inventory. We parsed all 19,894 active terms in the September 1, 2026 HPO release, including names, synonyms, definitions and parent links. We screened the mental function branch, searched labels and synonyms across branches, and reviewed terms retrieved by comparison with clinical concepts. We included symptom phenomena and selected observable indicators or related findings when their definitions supported a role in assessing positive or negative symptoms. Reverse screening allowed an HPO term to enter the taxonomy even when it had no direct counterpart among the source-derived concepts.

We compared the two inventories in both directions. For clinical-to-HPO retrieval, we compared embeddings of names, synonyms and definitions and reviewed candidate meanings and ancestral restrictions. For HPO-to-clinical retrieval, we ranked character-based similarity of names and synonyms and word-based similarity of names and definitions, weighted 0.48 and 0.52, respectively. Candidate review distinguished Exact, Close, Broader, Narrower and Related correspondence, with direction defined for HPO relative to the clinical concept. We recorded an unresolved decision when the evidence did not establish a relation.

We merged the screened HPO terms with the clinical inventory. A clinical concept could reuse an HPO identifier when its definition and inherited constraints supported equivalence. Otherwise it retained its local identifier and any supported mapping. We preserved official HPO definitions alongside source-derived definitions. A missing HPO definition qualified for a local supplement only if the clinical concept had an established equivalent meaning. For uncertain matches we retained the proposed gloss with its source and scope restriction.

\subsection*{Clinical hierarchy}

We used iterative grouping and refinement informed by ontology development and knowledge-guided taxonomy learning\cite{r8,r9}. For each proposed subtype, we checked whether every instance met the parent's defining conditions. We encoded conditional evidence separately: reduced speech output can prompt assessment of alogia, but the inference also depends on the opportunity to speak. Group membership supports retrieval by symptom dimension. A navigation link allows a user to browse clinically related material when strict subsumption cannot be established. We checked identifier resolution and acyclicity after integration.

\subsection*{Case extraction and paired annotation}

We purposively selected 20 published case reports. We reviewed available case sections for 17 reports and excerpts for three. Keyword-assisted retrieval and targeted review identified patient-specific passages. We retained source locations, split passages describing distinct phenomena, and linked repeated descriptions of the same observation across text and tables where identifiable. We screened observations against published clinical descriptions, preserving the patient or observer account, denial, uncertainty and course in the evidence record. Our primary symptom analysis included affirmed or historical phenomena, including improving symptoms. We also retained negated and uncertain observations to test contextual coding. Conditional indicators formed a supplementary stratum.

An AI-assisted reviewer assigned up to one primary code to each observation under two vocabularies. The HPO arm could use any of the 19,894 active terms. The HPO-based extension arm could use any clinical identifier in the focused taxonomy formed by merging the extracted HPO subset with the clinical concepts. Both arms received the same observation boundaries and source passages. Candidates were retrieved from names, synonyms and definitions. A reviewer could select a broader code with the original qualifier or leave the observation uncoded. A denial of verbal hallucinations, for example, qualified that specific experience and did not imply absence of all auditory hallucinations.

\subsection*{Language-model evaluation}

We specified three tasks for GPT-6.2 Sol and Claude Sonnet 5.5, each at medium reasoning effort. With a fixed seed (121520), we sampled without replacement 20 definitions from the 92 source-derived concepts, 20 distinct active subtype edges from 126, and 20 unique focal passages from 74 eligible passages. Each model received a separate submission for each annotation arm of each sampled passage, giving 80 judgments per model. The paired submissions used the same passage, supporting context, observation boundaries and candidate catalog. Term identifiers were masked and submission order was randomized. Judges saw the submitted code and the available shortlist for that arm. Preliminary representation grades and arm labels were withheld.

\begin{table*}[t]\centering\small
\caption{Criteria used by the language-model judges. Each applicable criterion receives an ordinal score from 1 to 5.}
\begin{tabular}{@{}lp{0.27\textwidth}p{0.52\textwidth}@{}}\toprule
Task & Criterion & Question guiding the score \\ \midrule
A1 & Source fidelity & Does the definition preserve the defining features and qualifications in the cited material? \\
A2 & Boundary clarity & Can the reader distinguish the concept from nearby phenomena? \\
A3 & Operational clarity & Can a reviewer distinguish supported, unsupported and uncertain instances? \\
B1 & Subsumption validity & Does every instance of the child satisfy the parent definition? \\
B2 & Relation type & Does the evidence support a subtype relation? \\
B3 & Placement specificity & Does the catalog contain a better supported intermediate parent? \\
C1 & Evidence support & Does the source passage support the assigned clinical meaning? \\
C2 & Appropriate specificity & Is this the most specific supported choice among the permitted candidates shown? \\
C3 & Context fidelity & Are patient attribution, assertion, timing and course preserved? \\
C4 & Information preservation & Which clinically material distinctions survive coding of the focal passage? \\ \bottomrule
\end{tabular}\end{table*}

A score of 5 indicated that the criterion was met, 3 indicated a material qualification or ambiguity, and 1 indicated a fundamental error or loss of meaning. Judges cited evidence for each assessed criterion and flagged unsupported inferences and redundant annotations. Missing, inapplicable and unassessable scores were excluded from criterion-specific denominators. We specified paired within-passage score differences for Task C and exact agreement and linearly weighted kappa for inter-model agreement. Appendix C gives the full anchors.

\section*{Results}

\subsection*{Integrated taxonomy}

The clinical sources yielded 92 concepts, comprising 53 phenomena, 28 conditional indicators and 11 related findings. Nine concepts had Exact and 12 had Close HPO matches (21/92, 22.8\%). HPO was broader for 22, narrower for 11 and related for 33. Three lacked an adequate candidate and two remained unresolved. Eight Exact matches met the identifier reuse criteria. For internal somatic hallucinations, the entry-level definition of visceral hallucination matched, but the external-location restriction of its HPO ancestor precluded automatic reuse.

HPO screening yielded 59 clinical identifiers, including 17 that had not been selected as primary targets in the clinical-to-HPO alignment. These included delusional misidentification and delusions of infestation. Merging the 59 HPO identifiers with 84 retained local identifiers yielded 143 clinical identifiers, 89 in the positive and 54 in the negative dimension. These totals include clinical indicators and related findings. All 59 HPO entries had official definitions. Two additional candidates, Poor speech and Incomprehensible speech, lacked definitions and had unresolved scope differences. Their local glosses were retained as proposals.

The focused taxonomy contained 157 nodes including 14 organizing or grouping nodes. Its 331 links comprised 126 subtype relations, 28 conditional indicator links, 143 group memberships and 34 navigation links. The longest path in the focused display spanned six levels including the root. Only subtype edges carried inherited meaning.

\subsection*{Narrative evidence and evaluation sample}

Across 145 source units we identified 416 evidence spans and screened 312 candidate observations. We retained 220 observations after clinical relevance review. Four related findings fell outside the paired analysis, leaving 175 symptom phenomena and 41 supplementary indicators. Of the 175 phenomena, 152 were affirmed or historical (131 positive and 21 negative). Counts refer to observations across encounters. The 20 passages sampled for judging contained 59 observations from 12 reports. Seven pairs shared all primary code identifiers.

% INSERT FINAL ABC20 JUDGE RESULTS HERE. Report assessed denominators by model and criterion, paired C differences, missing scores and inter-model agreement.

\section*{Discussion}

Bidirectional extraction changes which distinctions the extension can preserve. Delusional misidentification entered from HPO and was available to both annotation arms. A narrative describing a voice giving an instruction could be represented more specifically by the local command auditory hallucination concept, provided the passage established both auditory modality and directive content. These examples illustrate why the evaluation assesses evidence support alongside specificity. A more detailed code can also add a claim that the patient never made.

The sources and cases were purposively selected. Three reports were available as excerpts, and repeated observations from a single report can reflect the same illness course. Taxonomy development and case screening shared clinical material and AI-assisted review. The evaluation therefore describes performance on a development corpus. The candidate shortlists limit what judges can establish about the best available code, and clinical labels can reveal a vocabulary's origin despite masking. Independent clinical adjudication and testing on newly selected cases would address these limitations.

\section*{Conclusion}

The focused extension brings existing HPO phenotypes and source-defined symptom distinctions into one clinical hierarchy. Its representation of narrative evidence can be examined against the complete HPO vocabulary using paired passages and explicit criteria for clinical support, specificity and context.
''')
ab=['To develop an HPO-based taxonomy for representing positive and negative symptoms in schizophrenia case narratives.','We extracted concepts from clinical standards, guidelines and assessments, screened HPO for relevant phenotypes, and merged the two inventories. We annotated shared observations from published cases using the complete HPO vocabulary and the focused extension. A paired language-model evaluation assessed the resulting annotations alongside sampled definitions and subtype relations.','Screening identified 59 HPO terms. Of 92 source-derived concepts, eight reused HPO identifiers and 84 retained local identifiers. The integrated taxonomy contained 143 clinical identifiers. The case corpus yielded 175 symptom observations and 41 supplementary indicators from 20 reports.','Typed relationships distinguish symptom subtypes from observations that can support a clinical inference. The comparison uses a development corpus with repeated observations across encounters.','The extension preserves HPO identifiers alongside clinical distinctions drawn from psychiatric sources and provides an explicit basis for evaluating narrative representation.','Schizophrenia, positive symptoms, negative symptoms, clinical taxonomy, Human Phenotype Ontology']
for name in ['main','combined','submission_main','submission_combined']:
 f=w/(name+'.tex');s=f.read_text()
 if name.startswith('submission'):
  a=s.index(r'\textbf{Objective}');b=s.index(r'\clearpage',a)
  s=s[:a]+'\n\n'.join(r'\textbf{'+h+'} '+v for h,v in zip(['Objective','Materials and Methods','Results','Discussion','Conclusion'],ab))+'\n'+s[b:]
 else:
  a=s.index(r'\abstractSection')+len(r'\abstractSection');b=s.index(r'\end{minipage}',a)
  s=s[:a]+'\n'+'\n'.join('{'+v+'}' for v in ab)+'\n'+s[b:]
 s=s.replace('Appendix C reports HPO comparisons','Appendix C reports HPO comparisons, case sources and scoring anchors')
 f.write_text(s)
def appendix(name,title,entries):
 (w/(name+'.tex')).write_text(r'\clearpage\section*{'+title+r'}\begingroup\small\raggedright\setlength{\parskip}{5pt}'+'\n'+'\n'.join(r'\noindent\textbf{'+esc(a)+'} '+esc(b)+r'\par' for a,b in entries)+'\n'+r'\endgroup'+'\n')
appendix('appendix_taxonomy','Appendix A. Concepts and definitions',[(x['id']+' '+x['name'], ' '.join(v for v in [x['dimension'],x['role'],('HPO definition. '+x['official_definition']) if x['official_definition'] else '',('Clinical definition. '+x['local_definition']) if x['local_definition'] else '',x['source']] if v)) for x in rows(E/'Nodes.csv')])
appendix('appendix_evaluation','Appendix B. Focused taxonomy relationships',[(x['subject']+' '+x['relation']+' '+x['object'],x['term']+' / '+x['target']+'. '+x['reason']) for x in rows(E/'Relationships.csv')])
items=[(x['local']+' '+x['name'],x['relation']+'. '+x['HPO']+' '+x['HPO_name']+'. '+x['action']+'. '+x['reason']) for x in rows(E/'Alignment.csv')]
for x in rows(out/'case_review_v121/Cases.csv'):items.append((x['article'],x['title']+' '+x['url']))
rub=json.load(open(out/'llm_judge_comparative_annotation_v14/ABC20/rubrics.json'))
for task in 'ABC':
 for k,x in rub[task].items():items.append((k+' '+x['name'],' '.join(i+' = '+v+'.' for i,v in x['anchors'].items())))
appendix('appendix_cases','Appendix C. Alignment, case sources and judge rubrics',items)
for f,d in [('Nodes','taxonomy_nodes'),('Relationships','taxonomy_relations'),('Alignment','hpo_alignment')]:shutil.copyfile(E/(f+'.csv'),w/'taxonomy'/(d+'.csv'))

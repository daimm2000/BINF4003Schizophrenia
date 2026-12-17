from pathlib import Path
import json,csv,collections
ROOT=Path('/path/to/project/code');OUT=ROOT/'outputs/taxonomy_source_review_v05';notes=ROOT/'outputs/project_notes';notes.mkdir(exist_ok=True)
oldmaster=Path('/path/to/home/Documents/Codex/2026-11-03/co-de/outputs/project_notes/Schizophrenia_Project_Working_Plan.md');newmaster=notes/'Schizophrenia_Project_Working_Plan.md'
x=json.loads((OUT/'Schizophrenia_Taxonomy_v0.5.json').read_text())
log=[
('A-001','Delusion','Adopt','Preserve WHO alternative falsity/non-sharing wording and brief modification; add unknown/unsupported guidance.'),
('A-002','Delusional perception','Adopt with source-model qualification','Add independent conceptual journal support; require the particular genuine perception to acquire delusional significance; identify the two-link operationalization.'),
('A-003','Special mission','Partially adopt','Remove mandatory assignment; retain as a composed historical-example subtype, not a fully standardized glossary term; retain Delusion parent.'),
('A-004','Alogia','Adopt coding clarification; no unsupported logical weakening','Separate quantity and elaboration and unknown assessment; do not infer a universal and/or sufficiency rule.'),
('A-005','Blunted affect','Partially adopt; do not merge source conventions','Explicitly choose EPA domain wording and document WHO severity convention separately; do not automatically impose severe-short-of-flat or a one-channel sufficiency rule.'),
('A-006','Facial emotional expression','Adopt','Include reduced/absent facial expression; facial absence alone does not establish complete affect flattening.'),
('A-007','Asociality','Adopt','Use due to reduced drive, not merely associated with it; require supported attribution when interpreting narrative.'),
('A-008','Reduced social interaction','Retain with coding clarification','Keep behavioral participation separate from drive and eye contact. No invented deficiency based on an otherwise favorable score.'),
('A-009','Referential experience','Adopt','Use random/coincidental scope; unknown conviction is not subdelusional conviction.'),
('A-010','Externally controlled feelings','Adopt','Add optional delusional explanation and the distinction from ordinary emotional influence; apply parallel clarification to actions.'),
('B-001','Alogia → Speech finding','Do not adopt automatic component-parent suggestion','GPT proposed quantity/elaboration as intermediate is_a parents. Source component descriptions do not settle clinical class/observation ontological semantics. Retain neutral speech parent and typed indicator links.'),
('B-002','Facial expression → Expression finding','Retain','Do not infer facial-only reduction is_a whole blunted/restricted affect from a listed component.'),
('B-003','Religious identity → Religious delusion','Adopt definition alignment','Make possible/acceptance criterion identical in parent and child; retain the content-based subtype relation.'),
('B-004','Special mission → Grandiose delusion','Already rejected; maintain rejection','This was a challenge proposal, not a retained edge. It does not need to be removed from the active hierarchy a second time.'),
('B-005','Alogia has_indicator speech quantity','Clarify semantics','Explicit domain-to-observation modeling convention; some features come from definitional components; no sufficiency or automatic patient inference.'),
('B-006','Alogia member_of negative domains','Retain','Membership is a clinical grouping, not a universal subtype root or diagnosis.'),
('B-007','Reduced interaction → Social finding','Adopt wording clarification','Parent includes reported as well as directly observed engagement; organizational finding class is distinguished from grouping.'),
('B-008','Asociality has_indicator reduced interaction','Clarify semantics','Nonspecific indicator; behavior does not prove reduced drive, causal attribution or primary-negative status.'),
('B-009','Reduced interaction → Asociality','Already rejected; maintain rejection','A reduced-drive requirement cannot be inferred from behavioral withdrawal.'),
('B-010','Speech quantity → Alogia','Do not adopt proposed and/or weakening','This was a rejected challenge edge. Claude qualified its favorable rating on an unresolved reading. Do not revise the definition just to make that edge pass.'),
('C-v03','Thought access, eye contact, control and duplicates','Adopt annotation rules; distinguish mapping from ontology','Do not reverse thought broadcasting, equate eye contact with social interaction, infer controlled actions from passivity, or pile up generic and specific rows. Corrected C inputs already exist separately.'),
('Source review','Thought echo parent','Adopt more specific source-supported placement','Replace direct Perceptual finding parent with Auditory hallucination, using cached DI-PAD explicit auditory definition.'),
('Source review','Delusional perception parent','Adopt more specific placement under selected model','Replace direct Thought-content finding parent with Delusion; source identifies a primary delusion. The choice of conceptual model remains explicit.'),
('Source review','Apathy parent','Conservative repositioning','Place under Clinical finding while deferring narrower motivational placement; ROB18 intentionally defines observed goal-directed activity rather than inferred motivation.')]
md=['# LLM feedback adjudication and source-based taxonomy changes\n\nThe scores refer to frozen v0.4 definitions and selected relations. These decisions are source-based project revisions, not a second expert validation or consensus vote. Challenge relations are separated from retained edges.\n\n| Input | Target | Decision | Reason / implementation |\n|---|---|---|---|\n']
for r in log:md.append('| '+' | '.join(r)+' |\n')
(OUT/'Judge_Feedback_Adoption_Log.md').write_text(''.join(md))
with (OUT/'Judge_Feedback_Adoption_Log.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Input','Target','Decision','Reason_implementation']);w.writerows(log)
# Human-readable authoritative paths, not copies of every historical artifact.
groups={
'Current taxonomy and audit':[
 OUT/'Schizophrenia_Taxonomy_v0.5.json',OUT/'Schizophrenia_Taxonomy_v0.5.md',OUT/'Taxonomy_Nodes_Definitions_Sources_v0.5.csv',OUT/'Taxonomy_Edge_Review_v0.5.csv',OUT/'Judge_Feedback_Adoption_Log.md',OUT/'search_plan.json',OUT/'verification_report.json'],
'Prior taxonomy and matching versions':[
 ROOT/'outputs/hierarchy_definition_review_v04/Schizophrenia_Hierarchy_Definitions_v0.4.json',ROOT/'outputs/hierarchy_definition_review_v04/Schizophrenia_Hierarchy_Definitions_v0.4.xlsx',ROOT/'outputs/hierarchy_definition_review_v04/Schizophrenia_Hierarchy_Definitions_v0.4.md',ROOT/'outputs/hierarchy_definition_review_v04/definition_audit_data.json',ROOT/'outputs/screen_match_hierarchy_v03/Schizophrenia_Screen_Match_Hierarchy_v0.3.json',ROOT/'outputs/screen_match_hierarchy_v03/Schizophrenia_Screen_Match_Hierarchy_v0.3.xlsx',ROOT/'outputs/hierarchy_201_review/Schizophrenia_Hierarchy_201_Screened.json',ROOT/'outputs/hierarchy_201_review/Schizophrenia_201_Concept_Screening_and_Hierarchy.xlsx',ROOT/'outputs/hierarchy_pilot/Schizophrenia_Hierarchy_Pilot_v0.1.json',ROOT/'outputs/crosswalk_v02/Schizophrenia_Atomic_Concept_HPO_Crosswalk_v0.2.xlsx',ROOT/'outputs/mapping_review_list/Schizophrenia_All_201_Mappings_Review.xlsx',ROOT/'outputs/source_checked_review/Schizophrenia_All_201_Mappings_Source_Checked.xlsx',ROOT/'outputs/judge_v02_data.json',Path('/path/to/home/Downloads/hp.obo')],
'Working progress and source extraction':[
 newmaster,oldmaster,ROOT/'outputs/Schizophrenia_Project_Working_Plan.md',ROOT/'outputs/project_notes/Schizophrenia_Taxonomy_Meeting_Brief_2026-11-18.md',ROOT/'outputs/project_notes/Schizophrenia_Positive_Symptom_Definition_Cards.md',Path('/path/to/home/Documents/Codex/2026-11-03/co-de/outputs/project_notes/Schizophrenia_Symptoms_Three_Source_Extraction.md'),Path('/path/to/home/Documents/Codex/2026-11-03/co-de/outputs/project_notes/Molnar_2020_Negative_Symptom_Mapping_Pilot.md')],
'Judge code and run configuration':sorted(p for p in (ROOT/'llm_judge_pilot').iterdir() if p.is_file() and p.suffix in ['.py','.sh','.json','.md','.txt']),
'Judge inputs, findings and summaries':[
 ROOT/'outputs/llm_judge_pilot_v02/judge_inputs.jsonl',ROOT/'outputs/llm_judge_pilot_v02/instructions.txt',ROOT/'outputs/llm_judge_pilot_v02/rubrics.json',ROOT/'outputs/llm_judge_pilot_v02/model_comparison/GPT_Sol_vs_Claude_Sonnet_neutral01.json',ROOT/'outputs/llm_judge_extension_v03/judge_inputs.jsonl',ROOT/'outputs/llm_judge_extension_v03/runs/sol_medium_C_extension01/extension_comparison.md',ROOT/'outputs/llm_judge_extension_v03/runs/sonnet55_medium_C_extension01/extension_comparison.md',ROOT/'outputs/C_judge_paragraph_review/C_Judge_Paragraph_Review_ZH.md',ROOT/'outputs/C_judge_paragraph_review/C_Judge_Full_Rationales.md',ROOT/'outputs/llm_judge_integrated_C_v04/judge_inputs.jsonl',ROOT/'outputs/llm_judge_integrated_C_v04/CHANGES_ZH.md',ROOT/'outputs/llm_judge_integrated_C_v04/PROTOCOL.md',ROOT/'outputs/llm_judge_integrated_C_v04/RUN_INSTRUCTIONS.md'],
'Corpus and manuscript':[
 ROOT/'outputs/case_report_selection_20/Schizophrenia_Case_Report_Candidates_20_2026-12-02.json',ROOT/'outputs/case_report_selection_20/case_mapping_pilot/Schizophrenia_20_Case_Mapping_Pilot_v0.2.json',ROOT/'outputs/manuscript_draft_2026-12-13/manuscript.md',ROOT/'outputs/manuscript_draft_2026-12-13/Schizophrenia_Taxonomy_Manuscript_Draft.docx',ROOT/'outputs/manuscript_draft_2026-12-13/Schizophrenia_Taxonomy_Manuscript_with_Appendices.pdf',ROOT/'outputs/manuscript_draft_2026-12-13/repository/main.tex',ROOT/'outputs/manuscript_draft_2026-12-13/repository/combined.tex',ROOT/'outputs/jamia_template_revision_2026-12-13/Schizophrenia_JAMIA_Template_Overleaf.zip',Path('/path/to/home/Documents/BINF 4003/BINF4003Schizophrenia')]
}
external=Path('/path/to/home/Documents/Codex/2026-11-03/co-de/outputs/hpo_schizophrenia')
groups['Original HPO candidate workbooks']=sorted(external.glob('*.xlsx'))
index=['# Schizophrenia project file index\n\nCurrent canonical taxonomy: v0.5. Working master: the full copy in outputs/project_notes, with sections 24 onward appended. The older short file at outputs/Schizophrenia_Project_Working_Plan.md is not the current master.\n\nDo not conflate taxonomy v0.5 with integrated C protocol v0.4: that C packet still uses frozen taxonomy v0.4 definitions. Existing manuscript/appendix/PPT artifacts remain historical drafts and were not silently updated to v0.5.\n']
rows=[]
for category,paths in groups.items():
 index.append('\n## '+category+'\n')
 for p in paths:
  if p==newmaster or p.exists():
   rows.append([category,str(p),'file' if p.suffix else 'directory']);index.append(f'\n- [{p.name}](<{p}>): `{p}`\n')
  else:index.append(f'\n- Expected path not found: `{p}`\n')
index.append('''\n## Result folders and retained source caches\n
- `outputs/hierarchy_definition_review_v04/sources/`: WHO 2024/1992 PDFs, EPA XML, APA/Robert HTML and DI-PAD PDF.
- `outputs/llm_judge_pilot_v02/runs/sol_medium_10A10B10C_neutral01/` and `sonnet55_medium_10A10B10C_neutral01/`: original A/B and old local-only C results; the old C is not the HPO-plus-extension comparison.
- `outputs/llm_judge_extension_v03/runs/`: completed additive C runs, with original requests/results and reasons.
- `outputs/llm_judge_integrated_C_v04/runs/`: expected new integrated C output location. No result files found when this index was prepared.
- `outputs/taxonomy_source_review_v05/search_batch_00.json` through `search_batch_19.json`: 78 individual term queries, batched four at a time (last batch two). Raw search discovery is not evidence adjudication.

Private construction keys and review reasons are for human analysis; API adapters send only masked packets and task instructions. A complete machine-readable file inventory is in `Project_File_Inventory.csv`.
''')
(OUT/'Project_File_Index.md').write_text(''.join(index))
# Detailed inventory of related artifact folders, excluding generated render images and API transport logs.
folders=['project_notes','crosswalk_v02','mapping_review_list','source_checked_review','hierarchy_pilot','hierarchy_201_review','screen_match_hierarchy_v03','hierarchy_definition_review_v04','taxonomy_source_review_v05']
known={r[1] for r in rows}
for folder in folders:
 for p in (ROOT/'outputs'/folder).rglob('*'):
  if p.is_file() and p.suffix in ['.md','.json','.xlsx','.csv','.jsonl','.xml','.pdf','.html'] and str(p) not in known:rows.append(['Detailed taxonomy/source artifact',str(p),'file']);known.add(str(p))
with (OUT/'Project_File_Inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Category','Absolute_path','Type']);w.writerows(rows)
# Append the completed chronology to the full source, not to the older short namesake.
append='''

## 24 Consolidated update through 2026-12-13 — current workspace master

Sections 1–23 above are preserved historical notes from the full prior working document. This update supersedes their earlier “not yet implemented” statements where completion is documented below. The full historical source remains unchanged at `/path/to/home/Documents/Codex/2026-11-03/co-de/outputs/project_notes/Schizophrenia_Project_Working_Plan.md`. This workspace copy is `/path/to/project/code/outputs/project_notes/Schizophrenia_Project_Working_Plan.md`. The shorter `outputs/Schizophrenia_Project_Working_Plan.md` was not overwritten.

### 24.1 Clinical extraction and the 201-entry review

- Frozen HPO release: 2026-09-01, 19,894 active terms. The 139 initial candidates were a discovery list, not the whole HPO baseline and not 139 confirmed schizophrenia symptoms.
- Canadian 2017, EPA 2021 and WHO ICD-10 CDDG 1992 produced 242 source-concept occurrences integrated into 201 heterogeneous review entries. WHO ICD-11 2024 was later used for definition review; DSM was not a fourth completed original extraction source.
- Positive symptom definition cards and subsequent source-checked 201-entry review workbooks were produced. Working definitions, named examples, scale-derived observations, context and actual clinical constructs remain distinguished.
- Original crosswalk relation counts: Direct35/Close25/Broader35/Narrower4/Related33/Insufficient12/Unresolved50/Not-applicable7. Direct+Close = 60/201 (29.9%).
- The saved 201-entry LLM review counts are Direct28/Close38/Broader25/Narrower5/Related34/Insufficient14/Unresolved42/Not-applicable15. Direct+Close = 66/201 (32.8%). Relation-category agreement147/201=73.1%, 54 disagreements, Cohen’s kappa0.682. These are one review process’s candidate decisions, not independent expert validation. See `outputs/judge_v02_data.json` and crosswalk_v02.

### 24.2 Clinical screening before matching and hierarchy

The ordered v0.3 pipeline screened all201 first: retain61, outside scope45, context/qualifier35, defer60. Assessment origin alone did not exclude a clear phenomenon; vague evaluative labels such as poor rapport did not automatically become symptom classes. Retained61 alignments: Direct12, Close13, HPO-broader16, HPO-narrower1, Related13, Insufficient5, Unresolved1. Historical accepted-candidate rate25/61=41.0%; 33 distinct selected HPO IDs are not the complete HPO search space.

The selected approach combined a phenomenon hierarchy, separate clinical grouping views and typed indicator links. It did not make social withdrawal a subtype of asociality or use positive/negative labels as universal subtype roots. DISTILL inspired category proposal, assignment, source-guided refinement and stopping. No RWE drug vectors, computed information gain, epsilon threshold or full DISTILL reproduction was implemented.

## 25 Hierarchy and definition versions

- v0.3: 61 clinical targets organized into78 nodes (61 target concepts +15 intermediate categories including root +2 clinical groupings), with75 is_a,11 has_indicator and10 member_of candidate links; nine rejected proposals recorded. Maximum5 levels including root,4 edges.
- v0.4: all78 nodes received individually stored definitions and source/provenance records. Definition provenance was37 source-grounded,13 source components,13 composed subtypes,1 ontology-assisted operationalization,12 local organizational and2 local grouping definitions. Original HPO alignments and edges were not comprehensively re-adjudicated against the new definitions.
- These artifacts are local candidate representations, not official edits to HPO. A defined node is not necessarily a novel symptom or independently validated ontology class.

## 26 Twenty-report case corpus and mapping analysis

A purposive20-report corpus produced326 evidence records:221 reported,59 historical,34 absent and12 uncertain. The affirmed/historical denominator was280, of which144 were positive/negative-related. Descriptive full mapping in that stratum was97/144=67.4% for HPO candidates versus123/144=85.4% for the better-existing-grade union; gain26 records or18.1 percentage points. Across280 eligible records:181/280=64.6% versus207/280=73.9%, gain9.3 points.

The union keeps the better recorded HPO/local grade by construction. It is not automatically generated annotation accuracy, not judge-validated performance and not a measured hierarchy-only effect. The case sample is exposed development material, including Molnar; no held-out generalization or independent clinical gold standard is claimed.

## 27 LLM-as-judge A/B/C and model comparisons

The project added source-linked five-point rubrics: A1 source fidelity/A2 boundary clarity/A3 operational clarity; B1 subsumption/B2 relation type/B3 placement; C1 evidence support/C2 specificity/C3 context/C4 information preservation. A/B use fixed selected samples, not fresh random draws per API call. B includes seven retained links and three rejected challenge proposals. B1/B3 are not applicable to non-is_a links. Not-assessable/null is not zero.

Neutral-prompt revisions removed prior verdicts/hypotheses and private condition keys from judge inputs. Existing GPT and Claude adapters were repaired for request/schema/criterion validation, safe error recording and resumption. Authentication issues were traced to a deactivated key; original errors were not imputed scores. API credentials are not stored in these notes or input packets.

Each model completed10A+10B for the frozen neutral sample. Original C compared HPO candidates with local-only candidates and must not be relabeled HPO+extension. A exact agreement7/29, within-one27/29, weighted kappa−0.015; B exact3/24, within-one16/24, weighted kappa0.219. They are inter-model score agreement, not clinical reliability or the 201-entry mapping kappa.

## 28 Revised additive C, error analysis, and integrated C v0.4

### 28.1 Completed additive C v0.3

Both models completed20/20 new requests:10 paragraphs ×2 arms, same passages/common comparison catalog. HPO-only retained old candidates; HPO+extension added12 local candidate rows in6 pairs;4 pairs were identical inputs. GPT means C1–C4:3.2/2.5/3.1/2.8→2.6/2.0/3.4/3.0. Claude:2.8/2.8/3.5/2.9→2.9/3.0/3.4/2.7. Neither judge consistently favored extension across all criteria, and no criterion improved in both models’ mean direction.

Paragraph-level audit found a wrong-direction thought-broadcasting mapping (001), eye-contact mapped to social interaction (010), duplicates and retained old mismatches. Some score differences occurred on identical inputs (004/008); some model reasons misread source evidence. GPT C1’s0.6 mean decrease came entirely from001(−4) and010(−2). Scores alone do not adjudicate the errors. Full rationales and a chart were saved in C_judge_paragraph_review and figures_C_judge.

### 28.2 Integrated C v0.4 prepared, not yet scored

New packets in `outputs/llm_judge_integrated_C_v04/` use the same10 paragraphs,54 shared source observations per arm, one primary code per observation, accurate patient denial/time fields, and explicit uncoded source-preserving rows when no justified candidate was selected. Local concepts can replace a broad representation instead of accumulating redundant rows. HPO-only and extended inputs differ in selected codes in3 pairs/6 observations. Preparation selected40 versus43 coded observations; these are not judged matching rates or directly comparable to the old144-record coverage denominator.

C2 now evaluates within the current submission’s permitted candidate IDs. The candidate catalog is shared; the permission sets differ. Seven pairs have the same annotations but are not identical full-input repeatability controls. Both providers’ offline request adapters and result summaries passed focused checks, including missing-result handling. No API result directory was found when this update was written. Use `llm_judge_pilot/run_integrated_c_v04.sh gpt --execute` or `claude --execute`; each makes20requests and writes integrated_comparison.md. A/B do not need rerunning for that C experiment.

V0.4 is a feedback-informed development re-evaluation with a changed integrated annotation policy, not an independent validation or a pure rerun of the additive design. Frozen packets still use taxonomy v0.4 definitions; they were not silently changed by the subsequent taxonomy v0.5 revision.

## 29 Manuscript, Overleaf and template work

An English JAMIA-structured draft was produced:3901 main-prose words,215-word structured abstract,4main tables and appendices listing all78nodes and96typed links, rubrics and20reports. Word/PDF/Markdown/LaTeX files are under manuscript_draft_2026-12-13. Author details/declarations require confirmation. No independent expert validation, automatic annotation accuracy or positive extension result is claimed.

The initial single-column double-spaced submission layout was then retained as submission_* sources, while main.tex/combined.tex were adapted to JinqianPan/JAMIA-paper-template with full-width title/abstract, two-column text, full-width tables and Vancouver bibliography. Overleaf compiler must be XeLaTeX. Local TeX compilation was blocked by an uncached bundle/network access, so the new two-column PDF was not visually verified here. Prior Word/PDF previews show the submission layout.

Git changes were committed in the writable repository copy. Push attempts failed because github.com could not be resolved. The user was given local fast-forward/push commands. The separately cloned repository appeared updated to the prior prepared commit on subsequent read, but remote push status was not independently verified. Existing manuscript and appendix files were not silently regenerated after the v0.5 taxonomy revision.

## 30 Full node/source review and revised taxonomy v0.5

All78nodes received individual targeted online queries, logged in20batches, and source/provenance review against retained WHO/EPA/manual/glossary/consensus materials. New journal checks supplemented delusional perception, language findings, sexual hallucination modalities and perceptual classification. An indexed thought-echo journal passage was corroborative; the cached interview manual supplies its explicit auditory definition. This is targeted searching, not a systematic review or proof of absence.

V0.5 retains all78IDs with no new node. It revises16definition wordings, adds explicit coding/boundary guidance and source-support profiles for every node, and changes3direct placements: delusional perception→Delusion; thought echo→Auditory hallucination; apathy→Clinical finding while deferring the narrower motivational placement. It retains75is_a+11has_indicator+10member_of=96active candidate links, with5maximumlevels includingroot/4edges. Nine prior rejected proposals remain rejected; two direct edges are superseded and one is deferred. Source agreement is not a formal proof of subsumption.

Adopted/qualified recommendations include WHO-faithful delusion wording, asociality’s reduced-drive attribution, religious parent/child boundary alignment, removal of an unsupported special-mission assignment requirement, separate quantity/elaboration evidence and explicit unknown handling. The chosen blunted-affect node remains EPA-domain based; the WHO severe-versus-flat convention is documented separately, not blended. ROB18 apathy and WHO indifference are also not treated as identical definitions.

Do not accept every favorable LLM suggestion: the rejected quantity→Alogia and withdrawal→Asociality edges remain rejected; no unsupported and/or sufficiency rule or component-as-is_a parent is introduced to improve scores. C’s thought-broadcasting/eye-contact errors motivate coding safeguards rather than redefining correct clinical meanings to fit wrong mappings.

The new current candidate is `outputs/taxonomy_source_review_v05/Schizophrenia_Taxonomy_v0.5.json`, with full Markdown and node/edge CSVs. HPO alignments remain inherited candidates, and old25/61counts are historical, not a refreshed v0.5 matching rate. Existing LLM scores evaluate old snapshots, not this revision.

## 31 Current file map and outstanding work

See `outputs/taxonomy_source_review_v05/Project_File_Index.md` for categorized absolute links and `Project_File_Inventory.csv` for detailed taxonomy/source/code locations.

- Completed: data/version inventory; full-master continuation;78-node targeted search and source-profile audit;v0.5candidate revision;LLM-feedback adoption/rejection log;current C v0.4 input preparation and offline checks.
- Pending: independent clinical adjudication; refreshed HPO alignments where definitions changed; actual integrated C v0.4 API runs; new version-specific A/B review for changed definitions/edges; independent new cases and fixed retrieval tests; final manuscript/appendix synchronization and Overleaf compilation; instructor confirmation about de novo taxonomy and reused concepts.
- Do not overwrite frozen evaluation inputs/results or silently transfer scores/coverage percentages to the new taxonomy. Do not infer absent information from nonmention, primary etiology from an observed behavior, or novelty from an unsuccessful targeted search.
'''
# Source remains unchanged; a full continuation copy is made in the authorized workspace.
if newmaster.exists():raise ValueError('New workspace master exists; inspect before appending twice')
newmaster.write_text(oldmaster.read_text()+append)
print('Updated full working master:',newmaster)
print('Indexed paths:',len(rows))

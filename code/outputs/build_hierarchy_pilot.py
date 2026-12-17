from pathlib import Path
import json, hashlib
import openpyxl

base=Path(__file__).resolve().parent
source=base/'source_checked_review/Schizophrenia_All_201_Mappings_Source_Checked.xlsx'
w=openpyxl.load_workbook(source,data_only=True)
rows={int(r[1].split(':')[1]):r for r in w['All mappings'].iter_rows(min_row=7,max_row=207,values_only=True)}
audit={r[1]:r for r in w['Evidence audit'].iter_rows(min_row=7,values_only=True)}
selected=[1,2,3,4,7,8,9,10,12,14,15,17,18,19,26,53,54,55,56,57,58,59,60,61,62,63,64,82,121,156,157,161,164,165,166]
nodes=[]
def sid(n): return f'SCZC:{n:04d}'
boundaries={17:'Motivational evidence and goal-directed initiation/persistence must be retained.',18:'Local Alogia target; undefined Poor speech is not equated or assigned as parent.',19:'Retain pleasure aspect only if supported; activity cessation alone is insufficient.',26:'Expression is distinct from felt emotion; retain observed channel.',57:'Reduced social contact alone does not establish reduced relationship drive.',9:'External removal attribution distinguishes this target from sudden thought blocking.',2:'Review HPO external localization and waking-state restrictions.',1:'Review HPO impossible-content wording; do not infer falsehood from unusual beliefs.',121:'Control belief is distinct from subjective passivity without explanation.'}
for n in selected:
    r=rows[n];a=audit[r[1]]
    nodes.append({'id':r[1],'label':r[2],'kind':'clinical_target','clinical_definition':r[3],
        'source_verification':a[3],'definition_locator':a[6],'definition_source':a[5],
        'definition_url':a[7],'hpo_id':r[4],'hpo_label':r[5],'hpo_original_definition':r[6],
        'mapping_original':r[7],'mapping_v02':r[8],'mapping_current':r[9],'binary_score':r[14],
        'local_enrichment_note':boundaries.get(n,'Keep the clinical target scope and source provenance distinct from the supplied HPO candidate.'),
        'hpo_use':'Provisional alignment; no owl:sameAs/equivalentClass' if r[14]=='Matching' else 'Candidate only; no identity or superclass inferred',
        'review_state':'LLM proposal; independent review pending'})
roots=[('SCZP:ROOT','Clinical finding','A finding about a person described in clinical assessment; project administrative root.'),
 ('SCZP:PERCEPT','Perceptual finding','A finding concerning sensory perception.'),
 ('SCZP:BELIEF','Belief finding','A finding concerning the content or holding of a belief.'),
 ('SCZP:AGENCY','Altered agency or thought-ownership experience','Subjective external influence or altered ownership/control experience; explanatory belief is not required.'),
 ('SCZP:POS','Positive symptom grouping','Clinical grouping using WHO CDDR 6A25.0; not asserted as a superclass.'),
 ('SCZP:NEG','Negative symptom grouping','Five-domain clinical grouping using EPA Box 1; not asserted as a superclass.')]
for i,l,d in roots:nodes.append({'id':i,'label':l,'clinical_definition':d,'kind':'clinical_group' if i in ['SCZP:POS','SCZP:NEG'] else 'project_category','review_state':'Proposed local organization; no official HPO ID','definition_source':'WHO CDDR MB26.1, p.695' if i=='SCZP:AGENCY' else 'Project organizational definition'})
edges=[]
def edge(child,parent,relation,round,reason,counterexample,source,status='provisionally_retained'):
    edges.append({'subject':sid(child) if isinstance(child,int) else child,'relation':relation,'object':sid(parent) if isinstance(parent,int) else parent,'round':round,'decision':status,'reason':reason,'counterexample_test':counterexample,'basis':source,'reviewer':'Current conversational LLM; not independent'})
# Round 1: high-level candidate generation and source-defined term placement.
for child in ['SCZP:PERCEPT','SCZP:BELIEF','SCZP:AGENCY']:edge(child,'SCZP:ROOT','is_a',1,'Category definition is a kind of clinical finding.','A nonclinical everyday event is excluded by project scope.','Project category definition')
edge(2,'SCZP:PERCEPT','is_a',1,'A hallucination is a sensory-perceptual finding.','A delusional interpretation of a real perception is not a hallucination.','WHO MB27.2 p.697')
edge(1,'SCZP:BELIEF','is_a',1,'Delusion is a belief-content finding.','A purely sensory hallucination need not include a belief.','WHO MB26.0 p.693')
for n in [3,4,17,18,19,26,57,53,54,58,59,60,61,62,63,64,82]:edge(n,'SCZP:ROOT','is_a',1,'Clinical finding under the broad project root; no more specific parent is forced.','A more specific motivating mechanism is not inferred.','Existing clinical target definition')
for n in [1,2,3,4]:edge(n,'SCZP:POS','member_of',1,'WHO groups this domain under positive symptoms.','Membership does not create equivalence or a subtype between domains.','WHO 6A25.0 pp.193–194')
edge('SCZP:AGENCY','SCZP:POS','member_of',1,'WHO includes control/passivity experiences in the positive dimension.','An explanatory delusion is not mandatory.','WHO 6A25.0 p.193; MB26.1 p.695')
for n in [17,18,19,26,57]:edge(n,'SCZP:NEG','member_of',1,'EPA identifies this as one of five domains.','A grouping does not establish subtype relations among the domains.','EPA Conceptualization, Box 1')
# Round 2: generate specific descendants only for branches with supported distinctions.
for n in [7,8,164,165,166]:edge(n,2,'is_a',2,'Modality/body-specific hallucination retains the parent perceptual construct.','A bodily symptom with real physical stimulation is not sufficient.','WHO MB27.20–MB27.27 p.698')
for n in [121,156,157,161]:edge(n,1,'is_a',2,'The clinically defined delusional theme retains the delusion construct.','Suspicion or culturally shared belief without delusional status does not qualify.','WHO MB26.01/03 pp.693; MB26.06/07 p.694')
for n in [9,10,12,14,15]:edge(n,'SCZP:AGENCY','is_a',2,'Specific thought/feeling/action experience fits the local agency umbrella.','Ordinary intrusive thoughts or involuntary movement alone do not establish external agency.','WHO MB26.1, MB26.10–12 p.695')
for n in [55,56]:edge(n,19,'is_a',2,'A pleasure-deficit aspect can be modeled as a subtype defined by the relevant pleasure time perspective. This is a project choice.','Stopping an activity without reduced pleasure does not qualify.','EPA Box 1; local subtype-vs-facet modeling choice')
for parent,child in [(17,53),(17,54),(57,58),(57,59),(26,60),(26,61),(26,62),(18,63),(18,64)]:edge(parent,child,'has_indicator',2,'This finding can provide evidence about the construct; it does not independently prove it.','An isolated indicator may occur without the complete construct.','EPA Box 1; project evidence relation')
# Explicit rejection log: candidate generation is not automatic acceptance.
for child,parent,why,counter in [
 (59,57,'Behavioral contact reduction does not entail diminished relationship drive.','A person wants contact but lacks transport.'),
 (53,17,'Difficulty starting an activity does not establish motivational loss.','Pain prevents initiation despite strong motivation.'),
 (63,18,'Speech quantity alone does not establish the broader Alogia construct.','Brief replies occur without reduced spontaneous elaboration being established.'),
 (82,9,'Sudden thought cessation does not entail external thought removal.','The person reports blankness without an outside agent.'),
 (9,82,'External removal experience does not require the complete HPO blocking description.','A person reports removed thoughts without documented speech interruption.'),
 ('SCZP:AGENCY',121,'The agency umbrella permits experience without an explanatory delusion.','A subjective control experience is described without a fixed control belief.'),
 (61,26,'An isolated vocal finding does not automatically establish the full clinical domain.','A source describes a voice finding but does not assess broader affect.')]:
 edge(child,parent,'is_a',2,why,counter,'Clinical definitions and counterexample review','rejected')
stops=[{'node':sid(n),'decision':'stop_recursion','reason':'No further source-verified child distinctions selected for this pilot; do not generate empty classes.'} for n in [7,8,164,165,166,121,156,157,161,9,10,12,14,15,55,56]]
stops += [{'node':sid(n),'decision':'stop_recursion','reason':'Use indicator links; a supported subtype hierarchy has not been established.'} for n in [17,18,26,57]]
# Structural and semantic checks over retained is_a edges only.
ids={n['id'] for n in nodes}; retained=[e for e in edges if e['decision']=='provisionally_retained']; subs=[e for e in retained if e['relation']=='is_a']
assert all(e['subject'] in ids and e['object'] in ids for e in edges)
parents={i:[] for i in ids}
for e in subs:parents[e['subject']].append(e['object'])
def ancestors(i,path=()):
    assert i not in path, 'Cycle'
    return set(parents[i]).union(*(ancestors(p,path+(i,)) for p in parents[i]))
closure={i:sorted(ancestors(i)) for i in ids}
assert sid(57) not in closure[sid(59)] and sid(17) not in closure[sid(53)] and sid(18) not in closure[sid(63)]
tests=[{'query':'Hallucinations with subtype expansion','input_concept':sid(7),'expected_parent':sid(2),'result':sid(2) in closure[sid(7)]},
 {'query':'Reduced social interaction must not infer Asociality','input_concept':sid(59),'forbidden_parent':sid(57),'result':sid(57) not in closure[sid(59)]},
 {'query':'Reduced speech quantity must not infer Alogia','input_concept':sid(63),'forbidden_parent':sid(18),'result':sid(18) not in closure[sid(63)]}]
package={'version':'0.1-development','date':'2026-12-01','method':'DISTILL-inspired conversational LLM construction; two proposal rounds, explicit subsumption/counterexample review; no RWE information gain or independent review',
 'method_reference':'Fang, Ryan, Weng (2024), https://doi.org/10.1093/jamia/ocae105','input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'scope':'Purposive pilot of 35 original targets, not all 201 or all 57 matched targets','nodes':nodes,'edge_reviews':edges,'stopping_decisions':stops,'structural_test_results':tests,'is_a_ancestor_closure':closure}
out=base/'hierarchy_pilot';out.mkdir(exist_ok=True)
(out/'Schizophrenia_Hierarchy_Pilot_v0.1.json').write_text(json.dumps(package,ensure_ascii=False,indent=2))
name={n['id']:n['label'] for n in nodes};cnt={k:sum(e['relation']==k for e in retained) for k in ['is_a','member_of','has_indicator']}
lines=['Schizophrenia hierarchy pilot v0.1','Development proposal — 1 December 2026','',f"35 clinical targets; {sum(rows[n][14]=='Matching' for n in selected)} currently Matching and {sum(rows[n][14]=='Unmatched' for n in selected)} currently Unmatched.",f'{len(nodes)} total nodes including project categories/groupings. Retained candidate edges: {cnt}. Rejected subtype proposals: 7.','',
 'Representation policy','Each original HPO definition is preserved separately. Clinical definitions and boundary instructions are local annotations. Matched is an alignment candidate, not automatic identity; Close must never silently become equivalentClass. Unmatched concepts can be organized using clinical evidence without declaring an official HPO gap.','',
 'Adaptation from DISTILL','The original process uses LLM candidate generation, term assignment, recursive expansion and RWE-guided subdivision; our small pilot substitutes source definitions and counterexample review for the subdivision decision. It does not reproduce the RWE information-gain calculation. All decisions here are made by the current conversational model, not a blinded external API experiment or expert panel.','',
 'Round 1 — high-level candidate selection','Option A: place all targets under Positive/Negative as subtype roots. Rejected as the initial formal tree: five-domain membership and indicators do not establish every subtype.','Option B: represent HPO branches as mandatory clinical parents. Rejected: Close/Related alignments cannot transfer all ancestry.','Option C: shallow local clinical-finding tree with separate domain groupings. Selected provisionally; add only definition-supported subtype edges.','',
 'Round 2 — recursive branch expansion','Expand Hallucinations by sensory modality, Delusion by documented theme, Agency experience by specific experience, and Anhedonia by pleasure perspective. Keep negative-domain indicators separate. All accepted proposals require later human review.','',
 'Retained local subtype edges (child -> parent)']
for e in subs:lines.append(f"{name[e['subject']]} -> {name[e['object']]} | {e['basis']}")
lines+=['','Rejected subtype proposals and counterexamples']
for e in edges:
 if e['decision']=='rejected':lines.append(f"{name[e['subject']]} -> {name[e['object']]}: {e['reason']} Counterexample: {e['counterexample_test']}")
lines+=['','Indicator edges (construct -> finding)']
for e in retained:
 if e['relation']=='has_indicator':lines.append(f"{name[e['subject']]} -> {name[e['object']]}")
lines+=['','Local enrichment examples','Anhedonia: retain HPO text; add locally sourced pleasure-aspect annotation and behavior-only counterexample.','Asociality: retain HPO relationship-seeking definition; add local evidence rules distinguishing desire from contact; no identity claim.','Alogia: retain EPA-based local clinical target; Poor speech remains an unresolved candidate, not a new definition assigned to HP:0002465.','Thought withdrawal: keep the clinically sourced external-removal definition; do not copy the HPO EXACT synonym as proof of identity.','',
 'Checks and limits','Identifiers and references valid; retained is_a graph is cycle-free. Three synthetic ancestor-query checks pass. These are logical sanity checks, not patient retrieval precision/recall or clinical validation.','Definition source quality and mapping scores remain provisional; no official HPO edit, external submission, or clinical validation performed. The hierarchy is not frozen.','Next review: assess each proposed edge and counterexample, especially Anhedonia aspect-as-subtype and the local agency umbrella. Keep original Excel review scores unchanged.']
(out/'Schizophrenia_Hierarchy_Pilot_Readme.txt').write_text('\n'.join(lines))
print(json.dumps({'clinical_targets':len(selected),'total_nodes':len(nodes),'retained_edge_counts':cnt,'rejected_edges':7,'checks_passed':all(t['result'] for t in tests)}))

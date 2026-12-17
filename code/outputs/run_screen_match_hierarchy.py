from pathlib import Path
from collections import Counter
import json, re, hashlib
import openpyxl

base=Path(__file__).resolve().parent;out=base/'screen_match_hierarchy_v03';out.mkdir(exist_ok=True)
input_path=base/'source_checked_review/Schizophrenia_All_201_Mappings_Source_Checked.xlsx'
prior=json.loads((base/'hierarchy_201_review/Schizophrenia_Hierarchy_201_Screened.json').read_text())
w=openpyxl.load_workbook(input_path,data_only=True)
current={int(r[1].split(':')[1]):r for r in w['All mappings'].iter_rows(min_row=7,max_row=207,values_only=True)}
support={16,22,25,65,66,67,68,82,112,133,135,137,144}
screen=[]
# Stage 1. Only clinical meaning, scope and source evidence determine eligibility.
# Old HPO IDs/scores are not used in the decision function.
for row in prior['screening_rows']:
 n=int(row[0].split(':')[1]);old=row[2]
 if old=='Core' or n in support:
  decision='Retain';role='Domain/subtype/necessary indicator' if old=='Core' else 'Adjacent contrast or thought/speech finding'
  why=row[4]+' Retained for positive/negative symptom representation, subject to its evidence limitations.'
 elif old=='Metadata':
  decision='Context or qualifier';role='Outside symptom-class taxonomy';why=row[4]
 elif old=='Boundary':
  decision='Outside current scope';role='Valid associated finding, not a selected taxonomy class';why=row[4]+' Preserve in the inventory or context layer; broader clinical validity is not rejected.'
 else:
  decision='Defer';role='Definition/normalization unresolved';why=row[4]
  if old=='Merge':why+=' Previous proposed normalization is not accepted as a synonym in this rerun.'
 if n in [27,28,30,69,70,75,76,78,83,181,187]:why+=' Scale-item origin alone does not justify a class; its operational meaning must first be checked.'
 screen.append({'term_id':row[0],'term':row[1],'old_disposition':old,'new_disposition':decision,'role':role,'rationale':why,'clinical_definition':row[15],'clinical_evidence_strength':row[5],'source_families':row[6],'source_family_count':row[7],'cross_evidence_note':row[8],'source_locators':row[9],'additional_source_check':row[10],'your_screening_decision':None})
assert len(screen)==201 and len({r['term_id'] for r in screen})==201
stage1={'stage':1,'scope':'Positive and negative symptom constructs, source-supported subtypes and necessary indicators/contrasts; contextual, functional, motor, risk and cognitive material retained outside the class hierarchy unless directly needed.','rule':'Screen clinical meaning and scope before HPO alignment. A rating-scale item can be retained if it denotes a clear relevant finding. HPO match status is not an inclusion criterion.','records':screen}
(out/'01_clinical_screening.json').write_text(json.dumps(stage1,ensure_ascii=False,indent=2))
eligible={int(r['term_id'].split(':')[1]) for r in screen if r['new_disposition']=='Retain'}

# Stage 2. Candidate retrieval from the complete fixed active HPO release.
obo=Path('/path/to/home/Downloads/hp.obo');obo_text=obo.read_text();terms={}
for block in obo_text.split('\n[Term]\n')[1:]:
 fields={}
 for l in block.splitlines():
  if ': ' in l:
   k,v=l.split(': ',1);fields.setdefault(k,[]).append(v)
 if fields.get('is_obsolete')==['true']:continue
 if not fields.get('id',[''])[0].startswith('HP:'):continue
 terms[fields['id'][0]]={'id':fields['id'][0],'label':fields.get('name',[''])[0],'definition':fields.get('def',[None])[0],'synonyms':fields.get('synonym',[]),'parents':fields.get('is_a',[])}
assert len(terms)>19000
judgments={int(p[0]):p[1:] for l in (base/'review_pipeline_hpo_judgments.tsv').read_text().splitlines() if (p:=l.split('\t'))}
assert set(judgments)==eligible
def tokens(text):return set(re.findall(r'[a-z]+',text.lower()))-{'a','an','of','in','and','the','with','or','reduced','abnormal','clinical','finding'}
searchtext={i:' '.join([t['label'],*t['synonyms'],t['definition'] or '']) for i,t in terms.items()}
preferred={112:'HP:5200424'}
alts={4:[('HP:0000734','Related'),('HP:5200029','Related')],62:[('HP:4000081','Related')],135:[('HP:0025784','Narrower')],157:[('HP:5200424','Related')],159:[('HP:0000746','Broader')],160:[('HP:5200425','Related')]}
matches=[]
for n in sorted(eligible):
 r=current[n];s=screen[n-1];rel,reason=judgments[n];chosen=preferred.get(n,r[4]);native=terms.get(chosen)
 query=tokens(s['term']+' '+s['clinical_definition']);rank=[]
 for hp,text in searchtext.items():
  hits=query & tokens(text)
  if hits:
   namehits=tokens(terms[hp]['label']) & query
   rank.append((len(hits)+2*len(namehits),hp))
 rank.sort(key=lambda x:(-x[0],x[1]))
 candidate_ids=list(dict.fromkeys(([chosen] if chosen else [])+[x[0] for x in alts.get(n,[])]+[hp for _,hp in rank[:6]]))
 retrieval=[terms[hp] for hp in candidate_ids]
 matches.append({'term_id':s['term_id'],'clinical_concept':s['term'],'clinical_definition':s['clinical_definition'],'clinical_source_locators':s['source_locators'],'additional_source_check':s['additional_source_check'],'clinical_evidence_strength':s['clinical_evidence_strength'],'original_hpo_id':r[4],'previous_relation':r[9],'hpo_id':chosen,'hpo_label':native['label'] if native else None,'hpo_definition':native['definition'] if native else None,'hpo_synonyms':native['synonyms'] if native else [],'hpo_direct_parents':native['parents'] if native else [],'relation':rel,'binary_score':'Matching' if rel in ['Direct','Close'] else 'Unmatched','rationale':reason,'additional_candidates':[{'hpo_id':hp,'label':terms[hp]['label'],'relation':kind} for hp,kind in alts.get(n,[])],'retrieved_candidates':retrieval,'original_user_score':r[15],'your_mapping_decision':None})
stage2={'stage':2,'hpo_release':'2026-09-01','hpo_sha256':hashlib.sha256(obo.read_bytes()).hexdigest(),'active_term_count':len(terms),'retrieval_method':'Deterministic token-overlap candidate retrieval against active labels, synonyms and definitions, supplemented by original and targeted candidates. This is not embedding retrieval and is not an exhaustive semantic search. Scores are candidate ordering only, not acceptance thresholds.','judgment_method':'Current conversational LLM semantic review of the selected original/targeted candidates; no blinded independent model or expert adjudication. Automatically retrieved alternatives have not all been semantically adjudicated.','records':matches}
(out/'02_hpo_matching.json').write_text(json.dumps(stage2,ensure_ascii=False,indent=2))

# Stage 3. DISTILL-inspired candidate categories, term assignment and recursive splits.
def cid(n):return f'SCZTX:{n:04d}'
roots={
 'ROOT':('Clinical finding','Project root for clinical findings.'),
 'PERCEPT':('Perceptual finding','A finding concerning sensory perception.'),
 'CONTENT':('Thought-content finding','A finding concerning beliefs or ideas.'),
 'AGENCY':('Altered agency experience','Subjective external influence or altered thought ownership; explanatory belief optional.'),
 'MOTIVE':('Motivational or interest finding','A finding concerning drive, goals or interest.'),
 'PLEASURE':('Pleasure finding','A finding concerning experienced or anticipated enjoyment.'),
 'EXPRESSION':('Emotional expression finding','A finding concerning observable emotional expression.'),
 'EXPERIENCE':('Subjective emotional experience finding','A finding concerning felt emotion.'),
 'SPEECH':('Speech or language finding','A finding concerning speech production or language use.'),
 'THOUGHT_FORM':('Thought-form finding','A finding concerning the organization or continuity of thought.'),
 'BEHAVIOR':('Behavioral finding','A finding concerning observable activity or action.'),
 'SOCIAL':('Social interaction finding','A finding concerning engagement with others.'),
 'GRANDIOSE':('Grandiose delusion','A delusion involving inflated abilities, status, identity or power.'),
 'RELIGIOUS':('Religious delusion','A delusion with religious or spiritual content, assessed in cultural context.'),
 'SOMATIC':('Somatic delusion','A delusion concerning bodily appearance or functioning.'),
 'POS':('Positive symptom grouping','WHO clinical grouping; not an is_a superclass.'),
 'NEG':('Five negative domains grouping','EPA grouping; not an is_a superclass.')}
nodes=[]
for m in matches:
 n=int(m['term_id'].split(':')[1]);nodes.append({'concept_id':cid(n),'label':m['clinical_concept'],'kind':'Clinical concept','origin_term_ids':[m['term_id']],'clinical_definition':m['clinical_definition'],'definition_evidence':m['clinical_evidence_strength'],'hpo_alignment':{'id':m['hpo_id'],'relation':m['relation'],'original_hpo_definition':m['hpo_definition']},'local_usage_note':m['rationale'],'state':'Proposed; clinical validation pending'})
for k,(l,d) in roots.items():nodes.append({'concept_id':'SCZTX:'+k,'label':l,'kind':'Clinical grouping' if k in ['POS','NEG'] else 'Proposed intermediate category','clinical_definition':d,'state':'Local organization; not an official HPO edit'})
edges=[]
def edge(child,parent,relation='is_a',decision='Retain candidate',basis='',why=''):
 child=cid(child) if isinstance(child,int) else 'SCZTX:'+child;parent=cid(parent) if isinstance(parent,int) else 'SCZTX:'+parent
 edges.append({'subject':child,'relation':relation,'object':parent,'decision':decision,'basis':basis,'rationale':why,'your_decision':None})
for k in roots:
 if k not in ['ROOT','GRANDIOSE','RELIGIOUS','SOMATIC','POS','NEG']:edge(k,'ROOT',basis='Project category definition',why='The category describes a clinical finding.')
for k in ['GRANDIOSE','RELIGIOUS','SOMATIC']:edge(k,1,basis='WHO CDDR delusional themes, printed p.694',why='The theme-specific belief remains a delusion.')
primary={}
groups={'CONTENT':[1,13,25,112,133],'PERCEPT':[2,120],'AGENCY':[9,10,12,14,15],'MOTIVE':[17,58,67,68,144],'PLEASURE':[19],'EXPRESSION':[16,26,60,61,62,65],'EXPERIENCE':[66],'SPEECH':[18,22,63,64,135,137],'THOUGHT_FORM':[3,82],'BEHAVIOR':[4,53,54],'SOCIAL':[57,59]}
for k,nums in groups.items():
 for n in nums:primary[n]=k
sub={7:2,8:2,164:2,165:2,166:2,39:7,124:7,125:7,162:7,163:7,167:8,121:1,156:1,157:1,161:1,128:'RELIGIOUS',129:1,130:'GRANDIOSE',158:'GRANDIOSE',159:1,160:'SOMATIC',55:19,56:19}
for n in sorted(eligible):
 parent=sub.get(n,primary.get(n));assert parent is not None,n
 s=screen[n-1];basis=s['additional_source_check'] or s['source_locators'] or 'Source-grounded clinical target definition'
 if n in [39,124,125,128,129,130,158,159,160,162,163,167]:basis='WHO ICD-10 F20(c)/(d), p.87; F20.0 p.89; parent concept definition. Composed specialization, not a separate verbatim glossary definition.'
 why='Child meaning satisfies the proposed broader clinical definition; HPO mapping alone is not the proof.'
 if n in [55,56]:why='Project choice to represent a sourced pleasure aspect as a subtype; facet alternative remains reviewable.'
 if n==120:why='Hearing thoughts echo is perceptual; external control or altered ownership is not required.'
 edge(n,parent,basis=basis,why=why)
for par,ch in [(17,53),(17,54),(57,58),(57,59),(26,60),(26,61),(26,62),(18,63),(18,64),(3,135),(3,137)]:edge(par,ch,'has_indicator',basis='EPA Box 1 or WHO thought-form description; local evidence model',why='An isolated indicator does not establish the full construct.')
for n in [1,2,3,4]:edge(n,'POS','member_of',basis='WHO 6A25.0 p.193',why='Clinical grouping, not subtype inference.')
edge('AGENCY','POS','member_of',basis='WHO 6A25.0 p.193; MB26.1 p.695',why='Agency experiences form a positive-domain grouping.')
for n in [17,18,19,26,57]:edge(n,'NEG','member_of',basis='EPA Conceptualization, Box 1',why='Five-domain grouping, not equivalence among domains.')
for c,p,why in [(59,57,'Reduced contact can coexist with a desire for relationships.'),(53,17,'Pain can prevent initiation without motivational loss.'),(63,18,'Reduced amount alone does not establish complete Alogia.'),(82,9,'Sudden cessation does not establish external thought removal.'),(9,82,'External removal does not establish all blocking features.'),(120,'AGENCY','Thought echo does not necessarily involve external agency; previous placement corrected.'),(66,26,'Felt emotion and observable expression are different dimensions.'),(16,26,'Do not force WHO flat-versus-blunted degree distinctions into a universal nested relation.'),(159,'GRANDIOSE','A special mission does not necessarily imply inflated powers or status.')]:edge(c,p,decision='Reject',basis='Definition/counterexample review',why=why)
ids={n['concept_id'] for n in nodes};ret=[e for e in edges if e['decision']=='Retain candidate'];assert all(e['subject'] in ids and e['object'] in ids for e in ret)
parents={i:[] for i in ids}
for e in ret:
 if e['relation']=='is_a':parents[e['subject']].append(e['object'])
def path(i,seen=()):
 assert i not in seen,'Cycle'
 return [i]+max((path(p,seen+(i,)) for p in parents[i]),key=len,default=[])
paths={i:path(i) for i in sorted(ids)};deep=max(paths.values(),key=len);labels={n['concept_id']:n['label'] for n in nodes}
assert cid(57) not in paths[cid(59)] and cid(18) not in paths[cid(63)] and 'SCZTX:AGENCY' not in paths[cid(120)]
term_assignments=[{'term_id':s['term_id'],'concept_id':cid(int(s['term_id'].split(':')[1])) if s['new_disposition']=='Retain' else None,'status':'Assigned candidate' if s['new_disposition']=='Retain' else s['new_disposition'],'rationale':s['rationale']} for s in screen]
rounds=[{'round':1,'task':'Propose high-level categories','candidates':['Positive/negative as universal subtype roots','Copy supplied HPO ancestry','Local phenomenon-type hierarchy plus separate domain grouping'],'selected':'Local phenomenon-type hierarchy plus separate domain grouping','reason':'Keeps source-defined phenomena apart from indicator and contextual relationships.'},
 {'round':2,'task':'Assign screened clinical terms to concepts','input_count':len(eligible),'output_assignment_count':len(eligible),'reason':'One candidate concept per retained target in this rerun; no unverified synonym collapse.'},
 {'round':3,'task':'Recursively refine clinically defined branches','branches':['Hallucination modality then auditory content','Delusion themes then specific content','Agency experiences','Pleasure time perspective'],'reason':'Only source-supported distinctions retained; unsupported candidate subsumptions rejected.'},
 {'round':4,'task':'Stop and audit','reason':'No new source-supported child distinctions selected. No numeric information gain or epsilon was computed.'}]
metrics={'original_terms_screened':201,'screening':dict(Counter(s['new_disposition'] for s in screen)),'retained_clinical_terms':len(eligible),'hpo_relation_counts':dict(Counter(m['relation'] for m in matches)),'binary_counts':dict(Counter(m['binary_score'] for m in matches)),'direct_close_rate':sum(m['binary_score']=='Matching' for m in matches)/len(matches),'unique_selected_hpo_ids':len({m['hpo_id'] for m in matches if m['hpo_id']}),'hierarchy_nodes':len(nodes),'original_term_concepts':len(eligible),'additional_categories':len(nodes)-len(eligible),'edge_counts':dict(Counter(e['relation'] for e in ret)),'rejected_edges':sum(e['decision']=='Reject' for e in edges),'max_levels':len(deep),'max_edge_depth':len(deep)-1,'longest_example':[labels[i] for i in reversed(deep)]}
stage3={'stage':3,'method':'DISTILL-inspired source-guided construction by the current conversational LLM; not a full replication or independent expert review','information_gain':None,'epsilon':None,'nodes':nodes,'term_assignments':term_assignments,'edge_reviews':edges,'round_log':rounds,'longest_paths':{i:list(reversed(p)) for i,p in paths.items()}}
(out/'03_hierarchy.json').write_text(json.dumps(stage3,ensure_ascii=False,indent=2))
bundle={'version':'v0.3-screen-first-development','date':'2026-12-01','input_sha256':hashlib.sha256(input_path.read_bytes()).hexdigest(),'scope_status':'Development rerun under a positive/negative-focused scope; instructor confirmation and independent clinical review pending','pipeline_order':['Clinical term screening','HPO candidate retrieval and semantic review for retained terms only','Concept assignment and hierarchy construction'],'metrics':metrics,'stage1':stage1,'stage2':stage2,'stage3':stage3}
(out/'Schizophrenia_Screen_Match_Hierarchy_v0.3.json').write_text(json.dumps(bundle,ensure_ascii=False,indent=2))
print(json.dumps(metrics,indent=2))

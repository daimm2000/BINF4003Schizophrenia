from input import *
from collections import Counter,defaultdict
def lines(p):return [x.strip().split('|') for x in open(p) if x.strip()]
def ident(i):return 'N%03d'%int(i) if str(i).isdigit() else i
def row(**kw):return {k.replace('_',' '):v for k,v in kw.items()}
def join(it):return ', '.join(dict.fromkeys(it)) or '—'
def digest(p):return hashlib.sha256(open(p,'rb').read()).hexdigest()
prep='../../taxonomy_v08_preparation/Review_before_hierarchy.md'
assert '4/126' in open(prep).read()
sources=d['Source References']+[dict(zip(d['Source References'][0],['TB','Supplementary','Pawar and Spence 2003','https://doi.org/10.1192/bjp.183.4.287','pp.287–291, Definitions 1–3. Variant definitions, no implication of universal agreement.','Defining thought broadcast: Semi-structured literature review','Pawar and Spence','2003']))]
disp=Counter(x['Primary Disposition'] for x in d['All 126 Concept Reviews'])
assert sum(disp.values())==126 and disp['REVISE_TERM']==4 and len(c)==92
rev={int(x[0]):x[1:] for x in lines('review')}
old={x['Original Concept ID']:x for x in d['All 126 Concept Reviews']}
cond={int(i):(int(t.rstrip('?-')),'Deferred' if '?' in t else 'Rejected' if '-' in t else 'Accepted',rule,alt,more) for i,t,rule,alt,more in lines('conditions')}
flag={i for i,x in c.items() if x['Definition Evidence Status'] in ['D4','D5']}
assert flag<=rev.keys() and len(flag)==14 and set(cond)=={i for i,x in c.items() if x['Category code'] in 'CD'}
issues=[];changes=[];nodes={};groups=['C002','C003'];root='O00'
for i,(other,why,new) in rev.items():
 z=old[ident(i)];x=c.get(i,{});before=x.get('Harmonized Clinical Definition',z['Interpretation or preserved detail'])
 issues.append(row(ID=ident(i),Term=z['Original Term'],Comparison=ident(other),Evidence_grade=z['Definition Evidence Status'],D4_D5_review='Yes' if i in flag else 'No',Resolution='Attribute on '+z['Final ID or host'] if not x else 'Retain indicator' if i in cond else 'Retain phenomenon',Reason=why,Original=before,Adopted=new or before,Evidence=z['Evidence IDs'],Locations=z['Original locations']))
 if new:changes.append(row(ID=ident(i),Term=x['Preferred Clinical Term'],Prior_definition=before,Revised_definition=new,Reason=why,Authorship='Local clarification based on cited evidence',Prior_grade=z['Definition Evidence Status'],Evidence=z['Evidence IDs'],Locations=x['Source Locations']))
for i,x in c.items():
 k=ident(i);r=rev.get(i,['','','']);definition=r[2] or x['Harmonized Clinical Definition']
 feature={6:'Heard voice directing action',44:'Direct outward access to private thought',67:'Reduced spontaneous starts with opportunity',72:'Marked situational mismatch in appearance',82:'Marked interpersonal incongruity',85:'Unpredictable motor agitation',88:'Specifically attenuated sensory experience',92:'Apparent lack of goal direction'}.get(i,x['Defining Characteristics'].split(' within a negative')[0])
 if i in cond:feature=definition.split('.')[0] if i not in [67,72,82,85,88,92] else feature
 nodes[k]=row(Node_ID=k,Preferred_Clinical_Term=x['Preferred Clinical Term'],Accepted_Synonyms=x['Accepted Synonyms'],Node_Type='Indicator' if i in cond else 'Phenomenon',Clinical_Category=x['Clinical Category'],Harmonized_Definition=definition,Defining_Characteristics=feature,Clinical_Boundary_Notes=x['Exclusion Criteria'],Direct_Parent_IDs='',Associated_Clinical_Groupings='C002' if x['Category code'] in 'AC' else 'C003',Definition_Evidence_Level=x['Definition Evidence Status'],Source_References=x['Original Source References']+' / '+x['Supplementary References']+(' / TB' if i==44 else ''),Source_Locations=x['Source Locations']+(' TB pp.287–291' if i==44 else ''),Original_Concept_IDs=x['Original Concept IDs'],Modeling_Rationale=r[1] or x['Semantic Boundary Notes'],Human_Reviewer_Decision=None,Evidence_IDs=x['Evidence IDs'],Authorship='Local clarification of prior definition' if r[2] else x['Definition Authorship'],Prior_disposition=x['Final Eligibility Decision'],Clinical_role=x['Clinical Concept Type'] if i not in cond else 'Annotatable finding, conditional interpretation',Original_entry_IDs=x['Original Entry IDs'])
orgreview=[]
for x in d['Organizational references']:
 k=x['Entry ID'];n=int(k[1:])
 role='Symptom grouping'
 if n in [1,87]:role='Diagnostic entity'
 elif 145<=n<=154:role='Historical diagnostic classification'
 elif n in [32,139,163,242,247,277]:role='Assessment metadata'
 elif n in [276,294,297,298,321]:role='Clinical qualifier'
 elif n in [4,287]:role='Outside the intended taxonomy structure'
 action='Reuse heading for retrieval only' if k in groups else 'Supporting evidence for C003' if 247<=n<=251 else 'Supporting evidence for C002' if n==288 else 'Preserve outside graph'
 why={1:'A diagnosis is not the type of a finding.',4:'Psychomotor findings require separate assessment.',87:'A syndrome adds selection criteria beyond a single finding.',123:'Combines thought and perception without a single shared form.',157:'Historical salience crosses modality and belief categories.',181:'Combines organized motor syndromes with disorganization.',182:'Diagnostic alternatives do not supply a common finding type.',287:'A joint heading provides no extra retrieval distinction.'}.get(n,{'Assessment metadata':'Scale factors and selection rules describe measurement.','Clinical qualifier':'Course, prominence or attribution modifies a finding.','Historical diagnostic classification':'Historical subtype labels classify disorders rather than findings.'}.get(role,'A symptom heading supports dimensional retrieval. Avoid duplicate source-specific grouping nodes.'))
 orgreview.append(row(ID=k,Term=x['Previous name'],Role=role,Decision=action,Reason=why,Original=x['Original wording'],Records=x['Record IDs'],Location=x['Locations'],Evidence=x['Prior excerpt']))
for k,t,df,bound,src,why in lines('org'):
 typ='Grouping' if k in groups else 'Root' if k==root else 'Intermediate'
 nodes[k]=dict(zip(next(iter(nodes.values())),[k,t,'—',typ,'Organizational',df,df,bound,'','—','Source heading with local grouping rule' if k in groups else 'Local organizational definition',src,src,k if k in groups else '—',why,None,{'C002':'W-002','C003':next(x['Records'] for x in orgreview if x['ID']=='C003')}.get(k,'See member definitions'),'Source-derived heading' if k in groups else 'Local synthesis','—','Retrieval only' if k in groups else 'Class organization',k if k in groups else '—']))
def name(k):return nodes[k]['Preferred Clinical Term']
def definition(k):return nodes[k]['Harmonized Definition']
parents=defaultdict(list)
for l in open('parents'):
 p,*kids=map(ident,l.split())
 for kid in kids:parents[kid].append(p)
for k in nodes:nodes[k]['Direct Parent IDs']=join(parents[k])
reasons={'N001':'The sound takes verbal or nonverbal form without a matching source.','N028':'The specified modality retains the stimulus-free perceptual character.','N049':'The experience includes a hallucinated speaking voice.','N010':'The narrower presentation includes delusional conviction with a specified theme or interpretation.','N024':'The event is experienced as imposed or removed through external agency.','N020':'Severe breakdown of verbal connections necessarily disrupts coherence.','N054':'The adopted disjunction allows either low output or limited spontaneous expansion. Etiology is independent.','N055':'The pleasure deficit is restricted to one phase of reward experience.','N064':'The stated degree restricts the general reduction in emotional display under the WHO convention.','N120':'The decline in contact is further characterized by low initiative.'}
edges=[];candidates=[];rules=[]
def edge(a,rel,b,why,status='Accepted',rule='Definition applies without an inference of cause.',alt='See endpoint boundaries.',limit='Local semantic judgment. Independent adjudication pending.',conditional=False):
 ev=' | '.join(k+' '+nodes[k]['Source References'] for k in [a,b])
 z=row(Edge_ID='R%04d'%(len(edges)+1),Subject_ID=a,Subject_Name=name(a),Relationship_Type=rel,Object_ID=b,Object_Name=name(b),Semantic_Review_Decision=status,Conditional='Yes' if conditional else 'No',Clinical_Rationale=why,Supporting_Evidence=ev,Interpretation_Conditions=rule,Alternative_Explanations=alt,Remaining_Limitations=limit,Human_Reviewer_Decision=None)
 edges.append(z)
 if rel=='is_a':candidates.append(row(Edge=z['Edge ID'],Child=a,Child_term=name(a),Candidate=b,Proposed_parent=name(b),Decision=status,Every_instance={'Accepted':'Yes','Rejected':'No','Deferred':'Unresolved'}[status],Test_or_counterexample=why,Child_definition=definition(a),Parent_definition=definition(b),Selected_parents=join(parents[a]),Multiple_inheritance='Independent defining facets' if len(parents[a])>1 else 'No second necessary immediate type selected',Evidence=ev))
 return z['Edge ID']
for k,z in nodes.items():
 for p in parents[k]:
  why=reasons.get(p,'The narrower finding satisfies the defining scope of '+name(p).lower()+'. '+nodes[p]['Modeling Rationale'])
  if k=='N008' and p=='O03':why='The claimed controller necessarily alters attributed agency, even in a belief-only account.'
  if k=='N045':why='Hearing an audible echo entails sound. A separate speaking voice is not required.'
  if k=='N009':why='The real perception is the occasion. The defining added meaning is delusional.'
  if k=='N104' and p=='O04':why='Intonation is a property of spoken delivery, independently of its expressive function.'
  if k=='N120' and p=='O06':why='Reduced contact describes overt participation independently of motive.'
  edge(k,'is_a',p,z['Defining Characteristics']+'. '+why)
for a,b,why in lines('reject'):edge(ident(a),'is_a',ident(b.rstrip('?')),why,'Deferred' if '?' in b else 'Rejected',limit='No inheritance authorized.')
for i,x in c.items():
 k=ident(i);g=nodes[k]['Associated Clinical Groupings']
 if i in cond:
  target,status,rule,alt,more=cond[i];u=ident(target)
  link=edge(u,'has_indicator',k,rev.get(i,['',x['Positive or Negative Symptom Relevance']])[1]+' '+rule,status,rule,alt,'No diagnostic entailment. '+x['Exclusion Criteria'],True)
  rules.append(row(Indicator_ID=k,Finding=name(k),Observable_or_reported=definition(k),Construct_ID=u,Compared_construct=name(u),Link_status=status,Link_ID=link,Grouping=g,Interpretation_rule=rule,Alternative_explanations=alt,Withhold_inference='Withhold if the rule is unmet or an alternative accounts for the finding. '+x['Exclusion Criteria'],Additional_evidence=more,Observation_policy='Record the finding independently. No direct inference.' if status=='Accepted' else 'Group for review only. No accepted construct link.',Previously_conditional='Yes' if x['Final Eligibility Decision']=='CONDITIONAL_INDICATOR' else 'Unspecified',Prior_action=x['Final Eligibility Decision'],Sources=x['Source Locations'],Clinical_basis=x['Positive or Negative Symptom Relevance'],Evidence=x['Evidence IDs']))
  edge(k,'member_of',g,x['Positive or Negative Symptom Relevance'],'Accepted','Retrieve only in a compatible '+('positive' if g=='C002' else 'negative')+' assessment context. Check '+more.lower()+'. '+x['Exclusion Criteria'],alt,'Conditional retrieval only. No individual symptom implied.',True)
 else:edge(k,'member_of',g,x['Positive or Negative Symptom Relevance'],rule='Index the documented phenomenon under the clinical dimension. No disorder is inferred.')
attrs=[]
for i,field,vals in lines('attr'):
 k=ident(i);x=next(x for x in d['Attributes and Metadata'] if x['ID']==k)
 attrs.append(row(ID=k,Attribute_name=field,Kind='Metadata' if x['Disposition']=='ASSESSMENT_METADATA' else 'Attribute',Hosts=x['Host'],Meaning=x['Preserved meaning'],Permitted_values=vals,Applicability=x['Restriction']+' '+x['Application'],Example=x['Host'].split(',')[0]+' • '+field+' = '+vals.split(',')[0],Evidence=x['Sources'],Provenance='Retained v0.7.4 field'))
for k,t,h,v,m,s in [
('A01','Broadcast framing','N044','Experience, belief, both, unspecified','Require direct outward accessibility. Record framing only if supported.','W p.695, AS11 V.17, TB definitions 1–3'),
('A02','Sensory channel','N028, N070','Auditory, visual, olfactory, gustatory, internal bodily, tactile, unspecified','For N070 use color or sound only. Do not separately count an entailed modality subtype.','W glossary hallucinations, H-012'),
('A03','Alteration type','N070','Increased intensity, changed quality, both','Record only the documented change to existing stimuli.','H-012'),
('A04','Expressive degree','N064','Constricted, blunted, flat, unspecified','Use the WHO grade only when supported. Do not count grade and subtype twice.','W p.194 and glossary'),
('A05','Documentation state','All clinical nodes','Present, explicitly absent, uncertain, undocumented','A missing statement is undocumented. Only explicit negation supports absence.','Local annotation policy'),
('A06','Evidence basis','All clinical nodes','Observed, self-reported, collateral, mixed, unspecified','Distinguish observation from report. Preserve provenance and avoid inferring motive.','AS30 Table 1, E BNSS discussion, local extension')]:
 attrs.append(row(ID=k,Attribute_name=t,Kind='Annotation metadata' if k in ['A05','A06'] else 'Attribute',Hosts=h,Meaning=m,Permitted_values=v,Applicability=m,Example=('N120' if h.startswith('All') else h.split(',')[0])+' • '+t+' = '+v.split(',')[0],Evidence=s,Provenance='Local v0.8 field'))
print(len(nodes),len(edges),len(changes),Counter(x['Semantic Review Decision'] for x in edges))
# Distinguish observation from interpretation even in previously qualified wording.
for i in (72,82,85,92):
 k=ident(i)
 nodes[k]['Clinical Boundary Notes']=cond[i][2]+' Consider '+cond[i][3].lower()+'.'
for r in rules:
 if r['Indicator ID'] in ('N072','N082','N085','N092'):r['Withhold inference']='No construct inference without the stated context. Consider '+r['Alternative explanations'].lower()+'.'
for x in issues:
 k=x['ID'];x['Structural result']=('Direct parents '+join(parents[k]) if k in nodes else 'No independent node')
 x['Relationship review']=next((z['Link status']+' • '+z['Compared construct'] for z in rules if z['Indicator ID']==k),'See class or attribute review')
for x in edges:
 if x['Relationship Type']=='has_indicator':
  x['Clinical Rationale']=nodes[x['Object ID']]['Modeling Rationale']+' '+x['Interpretation Conditions']
  if x['Object ID']=='N121':x['Clinical Rationale']='E Box 1 includes spontaneous expansion under alogia. The clinical interpretation requires adequate opportunity even though the descriptive class includes this form.'
 if x['Subject ID']=='N074' and x['Relationship Type']=='member_of':x['Clinical Rationale']='P P5 covers exaggerated or fixed grandiose content. Check mood context separately.'
accepted,rejected,deferred=([x for x in edges if x['Semantic Review Decision']==z] for z in ['Accepted','Rejected','Deferred'])
isa,hi,mem=([x for x in accepted if x['Relationship Type']==z] for z in ['is_a','has_indicator','member_of'])
clinical=[x for k,x in nodes.items() if k.startswith('N')]
inter=[x for k,x in nodes.items() if k.startswith('O')]
classes=set(nodes)-set(groups);branches=set(t['Object ID'] for t in isa)
multi=sorted(k for k in classes if len(parents[k])>1)
def paths(k,seen=()):
 if k in seen:raise ValueError('Cycle '+k)
 if not parents[k]:return [(k,)]
 return [(k,)+p for a in parents[k] for p in paths(a,seen+(k,))]
routes={k:paths(k) for k in sorted(classes)}
depths={k:max(map(len,v))-1 for k,v in routes.items()}
def avg(s):return round(sum(depths[k] for k in s)/len(s),4)
checks=[]
def check(title,test,detail):
 checks.append(row(Check=title,Result='PASS' if test else 'FAIL',Detail=detail))
 assert test,title
def triple(e):return tuple(e[h] for h in ['Subject ID','Relationship Type','Object ID'])
check('Stable unique IDs',len(nodes)==len(c)+len(lines('org')) and len(set(x['Edge ID'] for x in edges))==len(edges),'All reviewed nodes and edge decisions have unique IDs.')
check('Unique relationship triples',len(set(map(triple,edges)))==len(edges),'No duplicates across accepted, rejected and deferred sets.')
check('Valid endpoints and no self links',all(a in nodes and b in nodes and a!=b for a,r,b in map(triple,edges)),'Tested all decisions, including alternatives.')
check('Acyclic hierarchy',all(len(p)==len(set(p)) for v in routes.values() for p in v),'Exhaustive upward traversal of all paths with cycle detection.')
check('Reachability and orphans',all(p[-1]==root for v in routes.values() for p in v) and all(k in branches for k in classes if k.startswith('O')),'Every class reaches O00. Each organizational class has children.')
check('Grouping isolation',not any(k in groups for t in isa for k in triple(t)[::2]) and {x['Object ID'] for x in mem}==set(groups),'Both retrieved headings are outside class inheritance.')
redundant=[(k,p) for k in sorted(classes) for p in parents[k] if any(p in path[2:] for path in routes[k])]
check('Transitive reduction',not redundant,'No direct parent also reached by a longer route.')
check('Multiple inheritance',all(len(parents[k])==2 for k in multi),'Distinct necessary facets reviewed for '+join(multi))
check('Organizational support',all(x['Source References'] and x['Modeling Rationale'] and x['Harmonized Definition'] for x in nodes.values()),'Every class has a definition, rationale and provenance.')
check('Member coverage',Counter(x['Subject ID'] for x in mem)==Counter([ident(i) for i in c]),'Exactly one dimension per concept in this release. No exclusivity axiom.')
check('Indicator direction',all(nodes[x['Subject ID']]['Node Type']=='Phenomenon' and nodes[x['Object ID']]['Node Type']=='Indicator' and x['Conditional']=='Yes' for x in hi),'All accepted evidence links run from a phenomenon to an indicator.')
check('Indicator review coverage',len(rules)==38 and all(x['Additional evidence'] and x['Withhold inference'] for x in rules),'All 38 findings have independent annotation and inference rules.')
check('Field isolation',len({x['ID'] for x in attrs})==len(attrs) and all(x['ID'] not in nodes and (x['Hosts']=='All clinical nodes' or set(x['Hosts'].split(', '))<=classes) for x in attrs),'Field identifiers are disjoint from nodes. Every host exists.')
check('Evidence links',all(set(x['Evidence IDs'].split(', '))<={y['Evidence ID'] for y in d['Definition Evidence']} for x in clinical),'Prior evidence IDs resolve in the evidence ledger.')
check('Definition review',flag<={int(x['ID'][1:]) for x in issues} and len(orgreview)==36,'All 14 constructed definitions and 36 organizational records reviewed.')
check('Disposition reconciliation',sum(disp[k] for k in ['RETAIN_PHENOMENON','RETAIN_INDICATOR','CONDITIONAL_INDICATOR','REVISE_TERM'])==len(clinical)==92,'54 + 1 + 33 + 4. No double counting of terminology changes.')
for t in candidates:
 child=t['Child'];upper=sorted({u for path in routes[child] for u in path[2:]})
 t['Broader alternatives']=join(upper)
 t['Specificity decision']='An ancestor would lose the more specific defining restriction. Keep it implicit by transitivity.' if upper else 'No narrower common type established among tested branches.'
 if child=='N054':t['Specificity decision']='EPA pairs both components. The local descriptive umbrella also admits isolated low output or expansion. The broader speech branch is necessary.'
for k,x in nodes.items():
 x['Depth']=depths.get(k)
 x['Paths to root']='\n'.join(' → '.join(z) for z in routes.get(k,[])) or 'Outside is_a'
 x['Structural role']='Grouping' if k in groups else 'Internal' if k in branches else 'Leaf'
for r in candidates:
 if r['Child'] in multi:r['Multiple inheritance']={'N008':'Fixed belief and attributed control','N015':'Fixed belief and direct thought access','N067':'Overt initiation and goal pursuit','N092':'Overt activity and goal direction','N101':'Task behavior and persistence','N104':'Speech delivery and vocal signaling','N120':'Contact behavior and social participation'}[r['Child']]
sem=[]
for issue,resolution,evidence in [
('Stale disposition count','Correct the new summary only. Eligibility is calculated from records.','v0.7.4 Summary D64 and F64, All 126 Concept Reviews'),
('Conditionality obscured by naming','N104, N109, N121, N123 and N091 require explicit context for interpretation.','Indicator Conditions'),
('Content versus structure','Require a reproducibly described clinical form or pattern with independent retrieval value. Encode freely varying topics as fields.','AS11 V.2–3, H F20.0, J p.353'),
('Delusional themes','Keep characterized fixed belief patterns with their own operational descriptions. A special mission need not imply superiority. Reject automatic N017 to N026 subsumption because N017 is only a qualifier.','D PDF 208–209, H F20.0, AS12 V.8–19'),
('Broadcasting conventions','Preserve outward accessibility. Silent escape without access remains unresolved under this definition.','W p.695, AS11 V.17, TB definitions 1–3'),
('Residual passivity','Map only the self-initiation component. Leave passive demeanor unresolved.','C266 H-096'),
('Circular indicator definitions','Move context out of N072, N082, N085 and N092 and require it on interpretation.','Definition Revisions'),
('Speech output versus alogia','N068 and N121 satisfy the descriptive disjunction in N054. No inference of a negative cause. N103 alone fails.','E Box 1, C item 13, P N6'),
('Grade versus channel','Keep three nonnested WHO grades under N064. A single channel need not establish overall affect grade.','W glossary, E Box 1 and D PDF 210'),
('Pleasure versus frequency','Defer the link from N055 to N117. Preserved enjoyment is documented.','D PDF 210'),
('Social withdrawal versus asociality','Reject class implication. Use a conditional evidence link requiring independent social drive information.','E Box 1, W p.194'),
('Motivation versus action','Keep drive, goal formation and overt activity separate. The self-report requirement for N069 makes N059 inheritance uncertain.','E Boxes 1–3, GL10 diagnosis'),
('Shared facets','Allow two immediate parents only if both restrictions always hold. No multiple-parent inference from factor membership.','Candidate Parent Review, '+join(multi)),
('Clinical groupings','Positive and negative membership describes relevance for retrieval. Do not inherit a diagnosis or an individual symptom.','C002 and C003'),
('Incomplete scale evidence','Do not equate item thresholds or treat failure to elicit as absence. BNSS individual anchors remain unverified.','AS30 methods, E Box 1'),
('Course and certainty','Do not impose persistence thresholds. Preserve duration as source text and distinguish absent from undocumented.','C276 and C277, field A05')]:
 sem.append(row(Issue=issue,Resolution_and_decision=resolution,Basis=evidence,Status='Reviewed, residual limits retained'))
iterations=[]
def stage(i,what,ids,change,why):iterations.append(row(Pass=i,Action=what,IDs=ids,Change=change,Reason=why))
stage(1,'Compare existing forms before adding categories','92 clinical IDs','Start from the 92 individual descriptions. Propose direct links to existing domain definitions first.','Broad diagnoses, scales and polarity do not type individual observations.')
for e in isa:
 if e['Object ID'].startswith('N'):stage(1,'Retain existing clinical parent',e['Subject ID'],e['Object ID'],e['Clinical Rationale'])
for x in inter:
 k=x['Node ID'];stage(2,'Introduce '+name(k),join(e['Subject ID'] for e in isa if e['Object ID']==k),k,x['Modeling Rationale'])
for x in candidates:
 if x['Decision']!='Accepted':stage(3,'Test alternative • '+x['Decision'],x['Child'],x['Candidate']+' considered → '+x['Selected parents'],x['Test or counterexample'])
for k in multi:stage(4,'Preserve two defining facets',k,join(parents[k]),next(t['Multiple inheritance'] for t in candidates if t['Child']==k))
stage(5,'Separate clinical and evidence relations','C002, C003 and 38 indicators','Groupings outside the class graph. Unsupported links held out.','Observations remain available even with an unresolved interpretation.')
stage(6,'Freeze after path and boundary checks','All IDs','Retain the direct edges. No further supported reassignments identified in this review.','No redundant edge or unsupported class was needed for reachability. Open questions are retained for adjudication.')
metrics=[]
def stat(section,label,count,base=None,note=''):
 metrics.append(row(Section=section,Measure=label,Value=count,Base=base,Share=count/base if base else None,Interpretation=note))
stat('Inventory','Eligible baseline',len(c),126,'Proposed evidence-informed taxonomy. Independent clinical adjudication required.')
stat('Inventory','Retained IDs',len(clinical),92,'No new clinical IDs. Definition edits do not add concepts.')
for k,v in Counter(x['Clinical Category'] for x in clinical).items():stat('Clinical roles',k,v,92)
stat('Graph','All nodes',len(nodes),None,'92 clinical + 1 root + 11 intermediate + 2 groupings.')
for k,v in Counter(x['Node Type'] for x in nodes.values()).items():stat('Nodes',k,v,len(nodes))
for k,v in Counter(x['Relationship Type'] for x in accepted).items():stat('Accepted edges',k,v,len(accepted))
stat('Accepted edges','Other types',0,len(accepted))
stat('Accepted edges','Total accepted',len(accepted))
stat('Accepted edges','Conditional subset',sum(x['Conditional']=='Yes' for x in accepted),len(accepted),'All accepted indicator links and 38 contextual grouping memberships.')
stat('Review','Rejected',len(rejected),len(edges))
stat('Review','Deferred',len(deferred),len(edges))
for k,v in Counter(t['Link status'] for t in rules).items():stat('Indicator links',k,v,38)
for k,v in [('Revised definitions',len(changes)),('Merged',0),('Deferred concepts',0),('Excluded',0),('New clinical concepts',0)]:stat('v0.8',k,v,92)
stat('Organization','Reused headings',2,36,'C002 and C003. Grouping nodes only.')
stat('Organization','New organizational classes',len(inter),None,'Includes O00.')
for label,s in [('All classes',classes),('Clinical only',{ident(i) for i in c}),('Organization only',set(x['Node ID'] for x in inter))]:
 for k,v in [('Leaves',len(s-branches)),('Internal',len(s&branches)),('Maximum depth',max(depths[a] for a in s)),('Mean depth',avg(s)),('Multiple immediate parents',len(s.intersection(multi)))]:stat(label,k,v,None,'Longest path in edges. Root depth 0. Groupings excluded.')
for k,v in Counter(x['Kind'] for x in attrs).items():stat('Fields',k,v,len(attrs))
for k,v in disp.items():stat('v0.7.4 corrected',k,v,126,'Recalculated from primary records. Four renamed indicators are included once.' if k=='REVISE_TERM' else '')
stat('v0.7.4 corrected','SPLIT',0,126)
stat('v0.7.4 naming','All naming changes',len(d['Naming Corrections']),126,'Includes seven conditional decisions.')
stat('Validation','Structural checks passed',len(checks),len(checks),'Graph checks do not establish clinical validity.')
summary={s['Section']+' / '+s['Measure']:s['Value'] for s in metrics}
print('Graph summary verified')
# The review ledger preserves source-specific exclusions and context-only records.
tr=[]
for x in d['Concept Traceability']:
 ks=[t for t in re.findall(r'N\d{3}',x['Final or associated IDs']) if t in nodes]
 tr.append({**row(Record=x['Record'],Entry=x['Entry'],Prior_candidates=x['Candidates'],Nodes_or_hosts=join(ks),Field_IDs=join(z['ID'] for z in attrs if z['ID'] in x['Candidates']),Restriction=x['Restriction'],Original_term=x['v0.7 term'],Verified_term=x['Verified term'],Citation=x['Citation'],Verified_excerpt=x['Verified excerpt'],Source_interpretation=x['Source interpretation'],Prior_reason=x['Previous normalization reason']),**{'Original excerpt':x['Original v0.7 excerpt']}})
assert set(t for x in tr for t in re.findall('N[0-9]{3}',x['Nodes or hosts']))==set(ident(i) for i in c)
# Additional review notes for decisions that cross individual concepts
for title,solution,src in [(x['Issue'],x['Resolution and decision'],x['Basis']) for x in sem]:
 issues.append(dict(zip(issues[0],['Policy',title,'—','—','—','Review rule',solution,'See source review','See decision',src,src,'See semantic validation','—'])))
for x in issues:
 if x['ID']=='N067':x['Original']+=' Original combined wording: passivity and lack of initiative (C266, H-096).'
# Group by conditional evidence policy, retaining the original role
indicators=[]
for r in rules:
 k=r['Indicator ID'];z=nodes[k]
 indicators.append(row(ID=k,Indicator=name(k),Definition=definition(k),Parent=z['Direct Parent IDs'],Grouping=r['Grouping'],Candidate_construct=r['Compared construct'],Status=r['Link status'],Condition=r['Interpretation rule'],Prior_disposition=z['Prior disposition'],Evidence=z['Evidence IDs'],Human_Reviewer_Decision=None))
for k in nodes:
 if k.startswith('N'):
  nodes[k]['Evidence scope']='Inherited v0.7.4 definition evidence grade. The grade does not validate revisions or relationships.'
 else:nodes[k]['Evidence scope']='Local modeling with the referenced clinical scope.'
nodes['N054']['Authorship']='Local descriptive convention informed by E Box 1 and D PDF 210. EPA lists both components. Independent sufficiency is a project choice.'
for x in edges:
 x['Clinical Rationale']=x['Clinical Rationale'].replace('.. ','. ')
 if x['Relationship Type']=='has_indicator':
  x['Supporting Evidence']+=' | '+nodes[x['Object ID']]['Evidence IDs']
for x in candidates:x['Test or counterexample']=x['Test or counterexample'].replace('.. ','. ')
for x in changes:
 if x['ID']=='N044':x['Locations']+=' TB pp.287–291, Definitions 1–3.'
sheets={'Summary':metrics,'Outstanding Issue Resolution':issues,'Final Clinical Concepts':clinical,'Organizational Concept Review':orgreview,'Intermediate Concepts':inter,'All Taxonomy Nodes':list(nodes.values()),'All Semantic Relationships':edges,'Is A Hierarchy':isa,'Clinical Indicators':indicators,'Indicator Conditions':rules,'Symptom Groupings':mem,'Attributes and Metadata':attrs,'Candidate Parent Review':candidates,'Rejected Relationships':rejected,'Definition Revisions':changes,'Structural Validation':checks,'Semantic Validation':sem,'Construction Iterations':iterations,'Source References':sources,'Concept Traceability':tr,'Deferred Relationships':deferred,'Accepted Relationships':accepted,'Evidence Ledger':d['Definition Evidence'],'Prior Dispositions':d['All 126 Concept Reviews'],'Prior Naming Changes':d['Naming Corrections']}
struct=dict(version='0.8',root=root,depth_rule='Longest upward path in edges. O00 is depth zero. Exclude C002 and C003.',checks=checks,statistics=summary,multiple_parents=multi,depths=depths,all_paths=routes,transitive_redundancies=redundant,cycles=[],orphans=[],groupings=groups,semantic_review=sem)
def save(n,z):json.dump(z,open('../'+n+'.json','w'),indent=2,ensure_ascii=False,allow_nan=False)
base='Schizophrenia_Taxonomy_v08'
save('Structural_Validation',struct)
canonical=dict(version='0.8',stage='Frozen proposed baseline pending independent clinical adjudication',inputs={os.path.basename(x):digest(x) for x in [f,prep]},root=root,relations={'is_a':'Necessary inclusion, child to direct parent. Transitive.','has_indicator':'Conditional evidence, construct to indicator. Neither sufficient nor transitive.','member_of':'Retrieval relevance, finding to grouping. No inheritance or diagnostic entailment.'},nodes=list(nodes.values()),edges=accepted,rejected_relationships=rejected,deferred_relationships=deferred,attributes=attrs,indicator_conditions=rules,validation=struct,review_tables={k:v for k,v in sheets.items() if k not in ['All Taxonomy Nodes','All Semantic Relationships','Accepted Relationships','Rejected Relationships','Deferred Relationships','Is A Hierarchy','Indicator Conditions','Attributes and Metadata','Symptom Groupings','Final Clinical Concepts']})
save(base,canonical)
for n,rs in [('Taxonomy_Nodes',list(nodes.values())),('Taxonomy_Edges',accepted),('Taxonomy_Attributes',attrs),('Indicator_Conditions',rules),('Rejected_Relationships',rejected),('Deferred_Relationships',deferred)]:
 with open('../'+n+'.csv','w',encoding='utf-8-sig',newline='') as h:
  writer=csv.DictWriter(h,fieldnames=list(rs[0]));writer.writeheader();writer.writerows(rs)
book={}
for i,(n,rs) in enumerate(sheets.items()):
 assert all(list(x)==list(rs[0]) for x in rs),n
 widths=[min(58,max(15,min(len(h)+3,28),int(sorted(len(str(x[h] or '')) for x in rs)[int(len(rs)*.9)]*.76))) for h in rs[0]]
 for j,h in enumerate(rs[0]):
  if h in ('Preferred Clinical Term','Subject Name','Object Name','Indicator','Term'):widths[j]=33
  if h in ('Source Locations','Evidence IDs','Paths to root'):widths[j]=63
 if i==0:widths=[27,40,16,13,14,53]
 title='Schizophrenia   /   Clinical taxonomy     •     v0.8' if not i else '%02d    %s     •     %d records'%(i+1,n,len(rs))
 book[n]=[title,widths,[list(rs[0])]+[list(x.values()) for x in rs]]
json.dump([book],open('data.json','w'))

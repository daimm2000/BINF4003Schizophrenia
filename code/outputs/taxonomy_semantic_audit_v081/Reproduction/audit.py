from inspectbase import *
from collections import Counter,defaultdict
from copy import deepcopy
def row(**k):return {s.replace('_',' '):v for s,v in k.items()}
def data(p):return {f[0]:f[1:] for f in (l.strip().split('|') for l in open(p))}
def join(x):return ', '.join(sorted(set(x))) or '—'
def dump(fn,obj):Path('../'+fn+'.json').write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False))
def write(fn,rs):
 with open('../'+fn+'.csv','w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def triple(e):return tuple(e[k] for k in ['Subject ID','Relationship Type','Object ID'])
base='Schizophrenia_Taxonomy_v081'
pr=old['review_tables']; ledger=pr['Evidence Ledger']
N={x['Node ID']:deepcopy(x) for x in old['nodes']}
names={k:z['Preferred Clinical Term'] for k,z in N.items()}
clinical=sorted(k for k in N if k.startswith('N'))
gaps=data('gaps');facets=data('facets');org=data('organization')
ed=deepcopy(old['edges']);rej=deepcopy(old['rejected_relationships']);defer=deepcopy(old['deferred_relationships'])
attrs=deepcopy(old['attributes'])
changes=[];definitions=[];roles=[];membership=[];isaReview=[];attrReview=[]
def log(k,a,b,why,src,effect,lim='Proposed convention pending clinical review.',issue='Unqualified inference risk'):
 changes.append(row(Original_ID=k,Original_representation=a,Issue=issue,Revised_representation=b,Clinical_justification=why,Supporting_source=src,Expected_improvement=effect,Retrieval_or_inference=effect,Remaining_uncertainty=lim,Human_Reviewer_Decision=None))
speech='D PDF 210 E0433, W pp.194 and 686 E0032/E0443, E Box 1 E0027, AS30 Table 1 items 12–13, C p.29 item 13, AS12 U.9 and U.13 E0442/E0034'
speechNotes=[]
for s,t,u in [
('DSM-5-TR PDF 210 • E0433','Diminished output manifests alogia.','A manifestation does not supply a sufficient isolated observation rule.'),
('WHO CDDR pp.194, 686 • E0032, E0443','The specifier pairs alogia with paucity. The glossary includes unprompted content, elaboration and attribution to thought poverty.','This usage is broader than the narrow quantitative N068. Preserve source terminology.'),
('EPA Box 1 • E0027','Pairs word quantity with spontaneous elaboration.','Evaluate both facets. No numerical cutoff or universal conjunction is imposed.'),
('BNSS Table 1 • AS30 items 12–13','Separately scores amount and spontaneous elaboration.','A separate item does not establish a subtype. Item-specific anchors remain unverified.'),
('CAINS manual item 13 p.29','Rates word output apart from disorganization and content.','Retain a measurable quantity finding independently of a domain inference.'),
('DIGS SANS U.9 and U.13 • E0442, E0034','Brief replies and global alogia are rated separately. Global description includes poverty of content.','Keep the content convention visible without equating empty but abundant speech to reduced quantity.')]:
 speechNotes.append(row(Source=s,Finding=t,Consequence=u))
def revise(k,new,feature,bound,why,src):
 x=N[k];before=x['Harmonized Definition']
 log(k,before,new,why,src,bound)
 definitions.append(row(ID=k,Term=names[k],Before=before,After=new,Basis=why,Sources=src,Boundary=bound,Authorship='Local harmonization'))
 x.update({'Harmonized Definition':new,'Defining Characteristics':feature,'Clinical Boundary Notes':bound,'Modeling Rationale':why,'Authorship':'Local v0.8.1 clarification. Prior evidence grade is provenance only.','Source Locations':x['Source Locations']+' | '+src})
revise('N054','A clinically assessed negative symptom involving diminished verbal productivity, evaluated through speech quantity and spontaneous expansion across adequate conversational opportunities.','A clinically interpreted reduction in verbal productivity. Assess both quantity and unprompted expansion.','Do not derive the construct from one sparse or minimally elaborated response, content alone or a score. Consider language, opportunity, comprehension and guardedness.','An output finding and an elaboration finding can diverge. Neither alone entails a negative symptom. No mandatory score or two-item threshold is assumed.',speech)
revise('O08','A finding concerning drive, goal formation or the initiation, direction or persistence of activity in relation to goals, including absent goal direction.','Drive, goal formation or an aspect of pursuit including absent direction.','Amount of activity alone is insufficient.','The prior reference to purposeful action could exclude aimlessness. Clarify the goal facet without attributing motive.','E Boxes 1–3, H-083, GL10 diagnosis')
conds=deepcopy(old['indicator_conditions'])
conds.append(dict(zip(conds[0],['N068',names['N068'],N['N068']['Harmonized Definition'],'N054','Alogia','Accepted','R0317','C003','Confirm low word output across adequate open conversation. Examine unprompted expansion, comprehension, language and context before interpreting a negative symptom.','Guardedness, brief prompts, limited language proficiency, sedation','Withhold if opportunity or comprehension is inadequate or low output has a plausible situational explanation.','Repeated open conversation and contextual assessment','Annotate output independently. No automatic inference.','No','Phenomenon in v0.8',speech,'DSM describes low output and EPA also specifies elaboration.','E0433, E0442, E0027'])))
C={x['Indicator ID']:x for x in conds}
for k in clinical:
 x=N[k];role='Related finding' if k in gaps else 'Conditional indicator' if k in C else 'Phenomenon'
 prior=x['Node Type'];dim=x['Associated Clinical Groupings'];pol='Positive' if dim=='C002' else 'Negative'
 if k in C:
  t=C[k];alt,why=gaps.get(k,['—',t['Clinical basis']])
  if k in gaps or k=='N068':
   log(k,prior,role,why,t['Sources'],'Contextual retrieval only. '+('No accepted specific target.' if k in gaps else 'Review as evidence of alogia only with corroboration.'))
  roles.append(row(ID=k,Term=names[k],Prior_role=prior,Current_role=role,Independent_finding='Yes',Definition=x['Harmonized Definition'],Target=t['Construct ID'],Specific_link=t['Link status'],Alternative_target=alt,Decision_basis=why,Dimension_only='Yes' if k in gaps else 'No',Context=t['Additional evidence'],Evidence=t['Evidence'],Sources=t['Sources']))
  t['Current role']=role
  if k in gaps:t['Observation policy']='Annotate independently. No accepted specific target. '+why
  x['Node Type']='Related finding' if k in gaps else 'Indicator'
  x['Clinical role']=role
  if k in gaps or k=='N068':x['Clinical Category']=pol+' symptom-related findings' if k in gaps else pol+' clinical indicators'
  if k=='N068':x['Modeling Rationale']='Low quantity can be present with intact spontaneous elaboration and preserved drive. '+speech
  if k=='N121':x['Modeling Rationale']='Expansion can be limited despite lengthy direct answers. No class implication to N054.'
 x['Retrieval role']=role
for k in set(N)-set(clinical):N[k]['Retrieval role']='Organization'
byid={e['Edge ID']:e for e in ed}
for key,newid,reason in [('R0060','R0315','Brief, guarded but relevant replies can reduce word count without a negative speech deficit.'),('R0097','R0316','Prompt structure can curtail unsolicited elaboration despite fluent, productive responses.')]:
 e=byid[key];k=e['Subject ID'];ed.remove(e)
 e.update({'Semantic Review Decision':'Rejected','Clinical Rationale':reason,'Supporting Evidence':speech,'Interpretation Conditions':'No inheritance to N054.','Alternative Explanations':reason,'Remaining Limitations':'Older terminology can use alogia and paucity interchangeably.'})
 rej.append(e)
 log(key+' / '+newid,k+' is_a N054',k+' is_a O04',reason,speech,'Retrieve the observation under speech without automatically classifying alogia.')
 t=deepcopy(e);t.update({'Edge ID':newid,'Object ID':'O04','Object Name':names['O04'],'Semantic Review Decision':'Accepted','Clinical Rationale':N[k]['Defining Characteristics']+' This necessarily concerns verbal production.','Interpretation Conditions':'Descriptive speech class only.'})
 ed.append(t)
t=deepcopy(byid['R0309']);t.update({'Edge ID':'R0317','Object ID':'N068','Object Name':names['N068'],'Supporting Evidence':speech})
ed.append(t)
log('R0317','No direct evidence edge','N054 has_indicator N068','Quantity is an assessed facet in EPA and CAINS.',speech,'Retrieve as support only when context is adequate.')
log('R0309','Dual class and evidence paths','Conditional evidence only','The earlier disjunction allowed an inference bypassing the condition.',speech,'An observation alone cannot classify N054.')
for e in ed:
 a,r,b=triple(e)
 if r=='has_indicator' and b in ['N068','N121']:
  e.update({'Clinical Rationale':N[b]['Modeling Rationale'],'Supporting Evidence':speech,'Interpretation Conditions':C[b]['Interpretation rule'],'Alternative Explanations':C[b]['Alternative explanations'],'Remaining Limitations':C[b]['Withhold inference']})
 if r=='is_a' and (a in ['N054','O08'] or b=='O08'):
  e['Clinical Rationale']=N[a]['Defining Characteristics']+' Satisfies '+names[b]+' without attributing an unobserved cause.'
 if r=='member_of':
  role=N[a]['Retrieval role'];direct=role=='Phenomenon'
  condition='Use the complete phenomenon definition and inherited restrictions.' if direct else 'For dimensional review only. Check '+C[a]['Additional evidence'].lower()+'. '+C[a]['Withhold inference']
  policy='Retrieve as a direct phenomenon.' if direct else 'Retrieve as a conditional evidence candidate.' if role=='Conditional indicator' else 'Retrieve as a related finding only.'
  why=gaps[a][1] if a in gaps else C[a]['Clinical basis'] if a in C else e['Clinical Rationale']
  log(e['Edge ID'],a+' member_of '+b+' • conditional '+e['Conditional'],role+' • '+b,why,e['Supporting Evidence'],policy,issue='Prior flag did not distinguish supported indicators from dimensional findings.')
  e.update({'Conditional':'No' if direct else 'Yes','Interpretation Conditions':condition,'Clinical Rationale':why,'Remaining Limitations':'No diagnosis or automatic symptom attribution.'})
  membership.append(row(Edge_ID=e['Edge ID'],Concept_ID=a,Term=names[a],Grouping=b,Membership_role=role,Mode='Direct' if direct else 'Contextual',Evidence=e['Supporting Evidence'],Interpretation=condition,Permitted=policy,Prohibited='No patient-level conclusion, diagnostic certainty or inherited membership.',Basis=why))
 if r=='member_of' and a in C:e['Alternative Explanations']=C[a]['Alternative explanations']
 e['Membership role']=N[a]['Retrieval role'] if r=='member_of' else '—'
ed.sort(key=lambda e:e['Edge ID'])
isa,hi,mem=([e for e in ed if e['Relationship Type']==r] for r in ['is_a','has_indicator','member_of'])
def graph(ns,es):
 P={x['Node ID']:set() for x in ns if x['Node Type']!='Grouping'}
 for a,r,b in map(triple,es):
  if r=='is_a':P[a].add(b)
 paths={}
 while len(paths)<len(P):
  ready=[k for k in P if k not in paths and P[k]<=paths.keys()]
  assert ready,'Cycle'
  for k in ready:paths[k]=[(k,)+path for p in sorted(P[k]) for path in paths[p]] or [(k,)]
 return P,paths,{k:set().union(*[set(p[1:]) for p in v]) for k,v in paths.items()}
P,paths,A=graph(N.values(),ed);_,_,oldA=graph(old['nodes'],old['edges'])
mandatory={'N010':'Fixed conviction resistant to clear contradictory evidence and outside the shared cultural framework. Theme alone fails.','N028':'Involuntary sensory experience with perceptual reality and no corresponding external stimulus. Exclude mere imagery or distortion of a real stimulus.','N001':'Hearing sound without a matching external source. Content alone cannot establish hearing.','N049':'A heard voice or spoken language. Nonlinguistic noise alone fails.','N064':'Reduced outward emotional display. Do not infer reduced inner feeling or assign an unspecified degree to a graded child.','N055':'Reduced expected or experienced enjoyment. Reduced participation alone fails.','N024':'Altered agency or exposure is experienced. A bare explanatory belief alone fails.','N120':'Retreat or reduced social contact. Desire may be preserved.','N020':'Disruption of coherence in spoken discourse.','O00':'Psychiatric finding. Diagnostic categories, contextual fields and scores cannot instantiate the class.'}
rules=[]
for prop,flag,desc in [('Essential features',True,'Every applicable class definition is necessary. Intersect all parental restrictions.'),('Necessary restrictions',True,'Accumulate explicit scope restrictions through all class paths.'),('Definitional exclusions',True,'Only exclusions logically required by a definition or listed as hard restrictions transfer. Review differential explanations separately.'),('Grouping',False,'Use explicit qualified membership only. No ancestor, sibling or descendant propagation.'),('Indicator links',False,'Query explicit evidence edges. Neither reverse implication nor evidence composition is licensed.'),('Contextual attributes',False,'Attach values only to documented hosts. Never infer a subtype solely from a field.'),('Scale or source evidence',False,'Preserve provenance at the reviewed concept. Never propagate scores or source-specific criteria.'),('Patient conclusions',False,'Hierarchy closure returns class IDs for retrieval only. No diagnosis, presence or causal inference.'),('Severity defaults',False,'A specified grade overrides unspecified degree. No interpolation among sibling grades.')]:
 rules.append(row(Property=prop,Inherited=flag,Policy=desc))
policy=dict(relation='is_a',direction='child_to_parent',closure='transitive, all paths, distinct IDs',rules=rules,hard_restrictions=mandatory,automatic_inference_relations=['is_a'],clinical_assertions=False,attribute_values_inherited=False,grouping_field='Membership role',event_counting='Count distinct event identifiers once. A subtype, its ancestor and co-referent descriptors share an event.',effective_constraints={})
for k,z in N.items():
 if k not in P:continue
 z['Direct Parent IDs']=join(P[k]);z['Paths to root']='\n'.join(' → '.join(p) for p in paths[k]);z['Depth']=max(map(len,paths[k]))-1
 z['Structural role']='Internal' if any(k in v for v in P.values()) else 'Leaf'
 policy['effective_constraints'][k]={'all_of_definitions':sorted(A[k]|{k}),'necessary_restrictions':[mandatory[w] for w in sorted(A[k]|{k}) if w in mandatory]}
for k in N:N[k]['Required definition IDs']=join(policy['effective_constraints'].get(k,{}).get('all_of_definitions',[]))
log('All is_a paths','Implicit conditions','Conjunction of definitions across all parents','Abbreviated themes and channel labels omit essential boundaries.','W pp.193–194, D PDF 208–210, Inheritance Rules','Query class closure without inheriting role, scale evidence or assertions.')
for k in ['N068','N121','N054']:
 log(k+' structure',next(z['Paths to root'] for z in old['nodes'] if z['Node ID']==k),N[k]['Paths to root']+' • '+N[k]['Structural role'],'Recompute paths and internal status after changing speech parents.',speech,'Remove shortcut to a negative construct.',issue='Derived path or child count changed')
for k in ['N103','N121']:
 C[k]['Clinical basis']='Conversation flow is nonspecific. Verify reduced productivity.' if k=='N103' else 'EPA pairs amount and elaboration. Assess unsolicited expansion in adequate conversation.'
for x in old['edges']+[e for e in isa if e['Edge ID'] in ['R0315','R0316']]:
 a,r,b=triple(x)
 if r!='is_a':continue
 ok=b in P[a]
 test=next(e for e in ed+rej if e['Edge ID']==x['Edge ID'])
 detail=facets[a][1] if a in facets else test['Clinical Rationale']
 if b=='N010':detail='Only the fixed, evidence-resistant, culturally contextualized belief with this theme qualifies. Ordinary endorsement of the topic is insufficient.'
 if 'N028' in A[a]:detail='Require the full involuntary stimulus-free percept plus the specified form. '+detail
 isaReview.append(row(Edge_ID=x['Edge ID'],Child=a,Term=names[a],Parent=b,Parent_term=names[b],Status='Retained' if ok and x['Edge ID'] not in ['R0315','R0316'] else 'New parent' if ok else 'Removed',Every_instance='Yes under effective definition' if ok else 'No',Child_definition=N[a]['Harmonized Definition'],Parent_requirement=N[b]['Harmonized Definition'],Distinguishing_feature=N[a]['Defining Characteristics'],Boundary=mandatory.get(b,N[b]['Clinical Boundary Notes']),Inherited_requirements=' | '.join(policy['effective_constraints'][a]['necessary_restrictions']),Reason=detail,Conflict='No contradiction after scope review' if ok else 'Isolated observation does not meet construct requirement',Redundancy='No alternate route' if ok else 'Not active',Source=test['Supporting Evidence']))
multi=[]
for k,(f,why) in facets.items():
 a,b=sorted(P[k]);multi.append(row(ID=k,Term=names[k],Necessary_facet=f,Parent_1=a,Test_1=N[a]['Harmonized Definition'],Parent_2=b,Test_2=N[b]['Harmonized Definition'],Independent_value=why,Conflict='None under joint reading',Redundant=a in A[b] or b in A[a],Decision='Retain both',Evidence=N[k]['Source References']))
orgreview=[]
for k,(why,) in org.items():
 orgreview.append(row(ID=k,Class=names[k],Decision='Clarify boundary' if k=='O08' else 'Retain',Definition=N[k]['Harmonized Definition'],Children=join(t for t in P if k in P[t]),Rationale=why,Sources=N[k]['Source References']))
orgreview.append(row(ID='Proposal',Class='Pleasure-related finding',Decision='Do not add',Definition='Candidate umbrella for alterations in pleasure.',Children='N055 only',Rationale='Clinically coherent but only one immediate child. Both pleasure phases are already retrievable under N055. N117 concerns frequency. Revisit if other independent pleasure forms enter.',Sources='E Box 1, D PDF 210'))
log('O00 / N055','Anhedonia under root','Retain direct parent',orgreview[-1]['Rationale'],'EPA Box 1','No single-child detour.','Future scope may change.','Proposed pleasure grouping')
for x in attrs:
 k=x['ID'];h=x['Hosts'];f=x['Attribute name']
 xs=clinical if h=='All clinical nodes' else h.split(', ')
 x['Host IDs']=join(xs)
 why={'N007':'Directive content alone supplies no auditory modality. Use N006 for a verified heard directive.','N048':'Threat can coexist with a command and varies independently of dialogue form.','N053':'The conversational subject does not change reciprocity.','N039':'Religion is a theme. Shared practice cannot establish delusion.','N017':'A mission need not imply exceptional ability.','N011':'Transformation narrows bodily content without changing conviction criteria.','N002':'Implausibility is a cultural plausibility judgment, independent of conviction intensity.','N034':'Conceivability describes content. Do not encode both plausibility values for one claim in the same context.','A02':'Modality must be documented independently. No inference from message content.','A04':'Use the explicit grade when supported and count only one display event.'}.get(k,x['Applicability'])
 attrReview.append(row(ID=k,Feature=f,Representation=x['Kind'],Host=h,Decision='Retain field',Justification=why,Counting='Attach to the same observation. No extra concept occurrence.',Evidence=x['Evidence']))
for k,mode,why in [('N006','Heard directive','An auditory percept plus a directive speech act supports this form.'),('N051','Running commentary','Continuous narration is a structure independent of topic.'),('N052','Reciprocal exchange','Two or more voices respond to each other. The topic may vary.'),('N026','Extraordinary abilities','A fixed delusional claim of exceptional ability is represented within grandiosity. Preserve ability as source detail without a new subtype.'),('N056','Anticipatory phase','Expected enjoyment can be impaired with preserved in-the-moment pleasure.'),('N062','Consummatory phase','Current enjoyment may diverge from expectations.')]:
 attrReview.append(row(ID=k,Feature=mode,Representation='Clinical subtype' if k!='N026' else 'Content within existing subtype',Host=k,Decision='Retain existing representation',Justification=why,Counting='One event across all paths and qualifiers.',Evidence=N[k]['Source References']))
log('A05 / A06 and all attributes','Textual hosts','Explicit host ID sets','Expand the shared clinical scope without inheriting field values.','v0.8 attribute register','Validate every host ID.','Field applicability still requires documentation.','Host normalization')
clinicalnodes=[N[k] for k in clinical]
semantic=[row(Question='Alogia as a union of isolated findings',Decision='Reject',Reason='A disjunctive class bypasses contextual review. Retain the two speech findings as siblings of N054.',Source=speech),row(Question='Second relation for dimensional relevance',Decision='Reject',Reason='One mandatory role field preserves filtering without a fourth relation. Consumers must respect this field.',Source='C002, C003 and role review'),row(Question='Evidence and subclass overlap',Decision='Remove',Reason='Previously N121 inherited N054 directly. No retained indicator has a path to its construct.',Source='R0097 and R0309'),row(Question='Untargeted findings',Decision='Keep 11 as related findings',Reason='A clinically meaningful finding may have dimensional relevance without evidence of a specific construct.',Source='Indicator Role Review'),row(Question='Clinical severity versus observation',Decision='Retain parallel WHO grades',Reason='Degree of global reduction is distinct from any single channel. No grade implies an adjacent grade.',Source='WHO glossary and EPA Box 1'),row(Question='New pleasure parent',Decision='Decline',Reason=orgreview[-1]['Rationale'],Source='E Box 1'),row(Question='Ancestors and attributes',Decision='Use all defining restrictions only',Reason='Fields describe the event. Repeated paths, content and class labels must not multiply observations.',Source='Inheritance Rules')]
def payload():
 return dict(version='0.8.1',status='Frozen independent research baseline requiring clinical adjudication',input_sha256=sha(B/'Schizophrenia_Taxonomy_v08.json'),root='O00',relations={**old['relations'],'member_of':'Explicit dimensional retrieval. Require Membership role. No diagnostic implication.'},nodes=list(N.values()),edges=ed,rejected_relationships=rej,deferred_relationships=defer,attributes=attrs,indicator_conditions=conds,membership_rules=membership,inheritance_rules=policy,change_log=changes,review_tables={'Indicator roles':roles,'Class tests':isaReview,'Multiple inheritance':multi,'Organization':orgreview,'Subtype and attribute review':attrReview,'Semantic validation':semantic,'Definition revisions':definitions,'Clinical sources for alogia':speechNotes,'Sources':pr['Source References'],'Traceability':pr['Concept Traceability'],'Evidence':ledger})
dump(base,payload())
# Record exact field deltas, including changes to rationales and generated paths.
prev={x['Edge ID']:x for x in old['edges']}
for e in ed+rej:
 k=e['Edge ID']
 if k not in prev:continue
 before=prev[k]
 fields=[h for h in e if e[h]!=before.get(h) and h in before]
 if fields and not any(k in c['Original ID'] for c in changes):
  log(k,join(fields)+' as in v0.8','Updated '+join(fields),e['Clinical Rationale'],e['Supporting Evidence'],'Clarifies scope of the accepted relationship.',issue='Parent definition or evidence scope clarified')
for c in changes:
 pairs=re.findall(r'R[0-9]{4}',c['Original ID'])
 delta={}
 for k in pairs:
  after=next(e for e in ed+rej+defer if e['Edge ID']==k)
  delta[k]={h:[prev.get(k,{}).get(h),v] for h,v in after.items() if v!=prev.get(k,{}).get(h)}
 c['Exact edge changes']=json.dumps(delta,ensure_ascii=False) if delta else 'See node or policy review.'
from tests import execute
tests=execute('../'+base+'.json')
checks=[]
def check(k,ok,note):
 checks.append(row(Check=k,Result='PASS' if ok else 'FAIL',Method_or_result=note))
 assert ok,k
allrels=ed+rej+defer
check('Node identifiers',len(N)==len(old['nodes'])==len(set(N))==106,'Stable 92 clinical IDs plus 12 organizational classes and two grouping nodes.')
check('Edge identifiers',len(allrels)==len({x['Edge ID'] for x in allrels}),'Unique across all three decision sets.')
check('Triple uniqueness',len(set(map(triple,allrels)))==len(allrels),'No duplicate or conflicting triples.')
check('Endpoints',all(a in N and b in N for a,r,b in map(triple,allrels)),'All subjects and objects resolve.')
check('No self edges',all(a!=b for a,r,b in map(triple,allrels)),'All decision sets checked.')
check('Acyclic',all(k not in v for k,v in A.items()),'Topological construction and ancestor sets.')
check('Root and orphans',all(path[-1]=='O00' for v in paths.values() for path in v),'Every path from every class terminates at O00.')
check('No shortcuts',all(not P[k]&A[p] for k in P for p in P[k]),'No direct parent also reachable through a longer route.')
check('Grouping isolation',set(N)-set(P)=={'C002','C003'} and {t['Object ID'] for t in mem}=={'C002','C003'},'Neither grouping participates in class closure.')
check('Two-parent review',{k for k in P if len(P[k])>1}==set(facets) and all(not x['Redundant'] for x in multi),'Seven independent facet pairs.')
check('Edge direction',all(e['Subject ID'] in clinical and e['Object ID'] in C and N[e['Subject ID']]['Node Type']=='Phenomenon' for e in hi) and all(e['Subject ID'] in clinical for e in mem),'Clinical construct to conditional finding. Clinical ID to dimension.')
check('Evidence safeguards',all(x['Conditional']=='Yes' and x['Interpretation Conditions'] and x['Alternative Explanations'] and C[x['Object ID']]['Link ID']==x['Edge ID'] for x in hi),'Every evidence edge has conditions, alternatives and a matching rule.')
check('Overlap scan',all(x['Subject ID'] not in A[x['Object ID']] and x['Object ID'] not in A[x['Subject ID']] for x in hi),'No evidence pair overlaps inheritance in either direction. Previous overlap N121 to N054 removed.')
check('No automatic context propagation',policy['automatic_inference_relations']==['is_a'] and not policy['clinical_assertions'],'Only descriptive ancestor retrieval enabled.')
check('Membership coverage',Counter(x['Concept ID'] for x in membership)==Counter(clinical) and all(x['Membership role']==N[x['Subject ID']]['Retrieval role'] for x in mem),'92 unique, explicit role-bearing memberships.')
check('Field hosts',all(set(x['Host IDs'].split(', '))<=set(clinical) and x['ID'] not in N and x['Evidence'] for x in attrs),'29 distinct records with explicit valid hosts and sources.')
check('Source provenance',all(set(N[k]['Evidence IDs'].split(', '))<={x['Evidence ID'] for x in ledger} for k in clinical) and set(clinical)=={j for t in pr['Concept Traceability'] for j in re.findall('N[0-9]{3}',t['Nodes or hosts'])} and all(t['Supporting Evidence'] for t in allrels),'All clinical nodes resolve to the source ledger. All proposals cite evidence.')
check('Decision separation',all(x['Semantic Review Decision']==k for k,v in [('Accepted',ed),('Rejected',rej),('Deferred',defer)] for x in v),'Only accepted triples are queried.')
check('Original parent coverage',len([x for x in isaReview if x['Status']!='New parent'])==110,'All original direct parents tested. Two replacement parents reviewed separately.')
check('Competency suite',all(t['Result']=='PASS' for t in tests),str(len(tests))+' executed queries and safeguards against the serialized graph.')
stats=[]
def stat(label,a,b,note=''):
 stats.append(row(Measure=label,v0_8=a,v0_8_1=b,Change=round(b-a,4) if isinstance(a,(float,int)) else '—',Interpretation=note))
for k,a,b in [('Clinical concepts',92,len(clinical)),('Clinical phenomena',54,len(clinical)-len(C)),('Established indicators',0,0),('Conditional clinical indicators',38,len(hi)),('Other related findings',0,len(gaps)),('Organizational classes including root',12,len(org)),('Grouping nodes',2,2),('All nodes',106,len(N)),('Accepted class edges',110,len(isa)),('Accepted evidence edges',27,len(hi)),('Qualified or original memberships',92,len(mem)),('Other edge types',0,0),('All accepted relationships',229,len(ed)),('Contextual edges',65,sum(x['Conditional']=='Yes' for x in ed)),('Rejected',78,len(rej)),('Deferred',7,len(defer))]:
 stat(k,a,b,{'Established indicators':'No unconditional evidence link in either version.','Conditional clinical indicators':'v0.8 counts every designated indicator. 27 had a target. Now only supported indicators count.','Other related findings':'Eleven prior indicators lack an accepted construct link.','Clinical phenomena':'N068 is retained as a conditional indicator.','Contextual edges':'Includes contextual memberships and evidence edges.'}.get(k,''))
for g,p in [('C002','Positive'),('C003','Negative')]:
 for role,num in zip(['Phenomenon','Conditional indicator','Related finding'],[40,16,0] if g=='C002' else [14,22,0]):stat(p+' • '+role,num,sum(x['Grouping']==g and x['Membership role']==role for x in membership))
for label,v in [('Revised definitions',len(definitions)),('Changed direct parent sets',2),('Changed clinical roles',12)]:stat(label,0,v,'Relative to frozen v0.8, used as the zero-change reference.')
for k,v in [('Multiple immediate parents',len(multi)),('Leaves',sum(x['Structural role']=='Leaf' for x in N.values())),('Internal',sum(x['Structural role']=='Internal' for x in N.values())),('Maximum depth',max(N[k]['Depth'] for k in P)),('Mean depth',round(sum(N[k]['Depth'] for k in P)/len(P),4))]:
 key={'Multiple immediate parents':'Multiple immediate parents'}.get(k,k)
 stat(k,old['validation']['statistics']['All classes / '+key],v,'104 classes. Longest path in edges. Root depth 0.')
for s in ['PASS','FAIL']:stat('Competency tests '+s,'Not run',sum(t['Result']==s for t in tests),'The original release did not report this suite.')
for s in stats:
 items=list(s.values());s.clear();s.update(zip(['Measure','v0.8','v0.8.1','Change','Interpretation'],items))
validation=dict(version='0.8.1',checks=checks,statistics=stats,paths=paths,multiple_parents=sorted(facets),groupings=['C002','C003'],depths={k:N[k]['Depth'] for k in P},transitive_redundancies=[],cycles=[],orphans=[],scope='Computational integrity only. See Release_Verification.json for post-export comparisons.')
for key,v in [('Inheritance_Rules',policy),('Competency_Test_Results',tests),('Structural_Validation',validation)]:dump(key,v)
for key,v in [('Taxonomy_Nodes',list(N.values())),('Taxonomy_Edges',ed),('Indicator_Conditions',conds),('Taxonomy_Attributes',attrs),('Membership_Rules',membership),('Rejected_Relationships',rej),('Deferred_Relationships',defer),('Change_Log',changes)]:write(key,v)
canon=payload();canon.update(validation=validation,competency_tests=tests)
dump(base,canon)
sheets={'Summary':stats,'Audit Findings':semantic,'Changes from v0.8':changes,'Final Clinical Concepts':clinicalnodes,'All Taxonomy Nodes':list(N.values()),'Accepted Relationships':ed,'Is A Hierarchy':isa,'Indicator Relationships':hi,'Indicator Role Review':roles,'Membership Review':membership,'Inheritance Rules':rules,'Multiple Inheritance Review':multi,'Organizational Class Review':orgreview,'Subtype and Attribute Review':attrReview,'Clinical Interpretation Rules':conds,'Definition Revisions':definitions,'Rejected Relationships':rej,'Deferred Relationships':defer,'Competency Questions':tests,'Structural Validation':checks,'Semantic Validation':isaReview,'Source References':pr['Source References'],'Concept Traceability':pr['Concept Traceability'],'Attributes and Metadata':attrs,'Alogia Source Comparison':speechNotes,'Evidence Ledger':ledger}
book={}
for i,(n,rs) in enumerate(sheets.items()):
 assert all(list(x)==list(rs[0]) for x in rs),n
 widths=[min(64,max(15,min(len(h)+3,28),int(sorted(len(str(x[h] or '')) for x in rs)[int(len(rs)*.9)]*.76))) for h in rs[0]]
 for j,h in enumerate(rs[0]):
  if h in ('Preferred Clinical Term','Subject Name','Object Name','Indicator','Term','Clinical question'):widths[j]=36
  if h in ('Source Locations','Evidence IDs','Paths to root','Host IDs'):widths[j]=67
 if i==0:widths=[40,14,14,14,64]
 title='Clinical taxonomy   /   Semantic audit     •     v0.8.1' if not i else '%02d    %s     •     %d records'%(i+1,n,len(rs))
 header=list(rs[0]) if i else ['Measure','v0.8','v0.8.1','Change','Interpretation']
 book[n]=[title,widths,[header]+[list(x.values()) for x in rs]]
json.dump([book],open('data.json','w'))
print(len(checks),len(tests),len(changes),len(ed),len(rej),len(defer),stats[-3])

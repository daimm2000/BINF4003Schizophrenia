from changes import *
import graph_tests
name=lambda i:n[i]['Preferred Clinical Term']
def save(f,x):Path(f).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def export(f,rr):
 with open(f+'.csv','w',encoding='utf-8-sig',newline='') as dest:
  w=csv.DictWriter(dest,fieldnames=list(dict.fromkeys(k for x in rr for k in x)),lineterminator='\n');w.writeheader();w.writerows(rr)
for key in ['review_tables','validation','competency_tests','change_log','input_sha256']:j.pop(key,None)
j.update(version='1.0',status='Research draft. Independent clinical review pending.')
par=collections.defaultdict(list)
e=next(x for x in j['edges'] if x['Edge ID']=='R0086')
j['edges'].remove(e);e.update({'Semantic Review Decision':'Deferred','Clinical Rationale':edits['N104'],'Interpretation Conditions':'Do not inherit O09 from isolated acoustic variation.'});j['deferred_relationships'].append(e)
for key in ('edges','deferred_relationships','rejected_relationships'):
 for x in j[key]:
  a,b=x['Subject ID'],x['Object ID']
  x['Subject Name']=name(a);x['Object Name']=name(b)
  if key=='edges' and x['Relationship Type']=='is_a':
   par[a].append(b)
   if a in edits:x['Clinical Rationale']=n[a]['Defining Characteristics'].rstrip('.')+'. '+edits[a]+' Parent criterion: '+n[b]['Harmonized Definition']
def paths(i,trail=()):
 assert i not in trail
 if i=='O00':return [(i,)]
 assert par[i],i
 return [(i,)+p for k in par[i] for p in paths(k,trail+(i,))]
pol=j['inheritance_rules']
pol['hard_restrictions'].update(N045='Audible own thoughts. Record latency separately.',N104='Reduced variation relative to speaking context. No automatic inference about emotion.')
kids={v for a in par.values() for v in a};audit=[]
for i,x in n.items():
 x['Source label retained']=old[i]['Preferred Clinical Term']
 x['Evidence scope']='Evidence grade refers to underlying source material. Local wording and operational constraints are project interpretations.'
 if i=='N045':x['Definition Evidence Level']='D5'
 if i[0]!='C':
  ps=paths(i);anc=sorted(set(sum(ps,())))
  x['Depth']=max(map(len,ps))-1;x['Paths to root']='\n'.join(' → '.join(p) for p in ps)
  x['Direct Parent IDs']=', '.join(par[i]) or '—';x['Required definition IDs']=', '.join(anc)
  pol['effective_constraints'][i]={'all_of_definitions':anc,'necessary_restrictions':[pol['hard_restrictions'][z] for z in anc if z in pol['hard_restrictions']]}
  assert all(not set(par[i]).intersection(path[2:]) for path in ps)
 audit.append({'ID':i,'Preferred name':name(i),'Previous label':old[i]['Preferred Clinical Term'],'Local definition':x['Harmonized Definition'],'Earlier local wording':old[i]['Harmonized Definition'],'Label changed':name(i)!=old[i]['Preferred Clinical Term'],'Definition changed':x['Harmonized Definition']!=old[i]['Harmonized Definition'],'Reason':edits.get(i,'Retain current clinical scope and wording.'),'Boundary':x['Clinical Boundary Notes'],'Source key':x['Source References']})
for x in j['membership_rules']:x['Term']=name(x['Concept ID'])
for x in j['indicator_conditions']:
 i=x['Indicator ID'];x['Finding']=name(i);x['Compared construct']=name(x['Construct ID']);x['Observable or reported']=n[i]['Harmonized Definition']
for code,title,host,values,rule in [
('A07','Echo timing','N045','Concurrent | delayed | unspecified','Preserve a label-only mention with evidence basis. No timing inferred.'),
('A08','Episode and mention IDs','*','Stable event key and one or more source spans','Link onset, content and follow-up without counting a parent twice.'),
('A09','Time reference','*','Current | historical | unspecified plus anchor','Historical does not mean resolved.'),
('A10','Course','*','Onset | ongoing | improving | worsening | resolved | unchanged | unknown','Store a state for each dated event. Improvement alone does not establish absence.'),
('A11','Negation target','*','Exact finding and source phrase | unspecified','Never propagate absence from a child to a parent. Denial differs from verified absence.'),
('A12','Assertion basis','*','Observed | reported | author interpretation | suspected | patient denial','Retain separate accounts even if they disagree. Record source independently.'),
('A13','Documentation granularity','*','Label only | features described | both','Do not substitute an illustrative feature for a required condition.'),
('A14','Voice characteristics','N049, N006, N051, N052','Speaker description and number when given','Do not infer directive content from speaker identity.')]:
 j['attributes'].append({'ID':code,'Attribute name':title,'Kind':'Annotation metadata','Hosts':host if host!='*' else 'All clinical nodes','Host IDs':host if host!='*' else ', '.join(sorted(m)),'Meaning':rule,'Permitted values':values,'Applicability':rule,'Provenance':'Local ABC10 policy'})
j['annotation_policy']={'unspecified_dimension':'Store unspecified positive or negative symptom mentions as observed dimension metadata without guessing a subtype or assigning C002 or C003 as a clinical code.','inheritance':'Only is_a propagates class membership. A negated subtype does not negate an ancestor.','mapping':'Keep local definitions for every match. A semantic neighbor is not a coding authorization. Retain both source text and clinical interpretation.'}
j['change_log']=audit
assert len(set((x['Subject ID'],x['Object ID'],x['Relationship Type']) for x in j['edges']))==len(j['edges'])
j['validation']={'nodes':len(n),'relationships':dict(collections.Counter(x['Relationship Type'] for x in j['edges'])),'multi_parent':[i for i in n if len(par[i])>1],'leaves':len(set(n)-kids-{'C002','C003'}),'levels':1+max(x['Depth'] or 0 for x in n.values()),'acyclic':True,'rooted_classes':sum(i[0]!='C' for i in n)}
f='Schizophrenia_Taxonomy_v10.json'
save('graph.tmp',j);tests=graph_tests.execute('graph.tmp');Path('graph.tmp').unlink()
assert all(x['Result']=='PASS' for x in tests)
assert par['N104']==['O04'] and par['N045']==['N001'] and any(x['Subject ID']=='N064' and x['Object ID']=='N104' and x['Relationship Type']=='has_indicator' for x in j['edges'])
j['competency_tests']=tests
export('Nodes',j['nodes']);export('Edges',j['edges']);export('Term_review',audit);export('Attributes',j['attributes']);export('Checks',tests)
print(j['validation'],len(tests),sum(x['Label changed'] for x in audit),sum(x['Definition changed'] for x in audit))

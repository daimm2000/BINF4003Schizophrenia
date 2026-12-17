from data import *
E=json.load(open('../hpo_extension_v11/Clinical_focus_v11.json'))
V={x['id']:x for x in E['nodes'] if x['dimension']}
assert len(V)==143 and len(h)==19894
choices={}
for l in open('selections.txt'):
 ids,a,b,g1,g2,reason=l.strip().split('|')
 for i in map(int,ids.split(',')):
  assert i not in choices,i
  choices[i]=('HP:'+a if a!='NONE' else '', ('HP:'+b if b.isdigit() else b) if b!='NONE' else '',g1,g2,reason)
excluded={147:'Reduced hobby participation lacks evidence of a symptom (motivation or pleasure); source context preserved.',183:'Ideas of reference are a related attenuated finding; denial does not establish a symptom.',209:'Ideas of reference are a related attenuated finding; denial does not establish a symptom.',258:'Pressured speech is a related finding in the frozen scope, without evidence of a target disorganization phenomenon.'}
print('missing',set(r)-set(choices)-set(excluded),'extra',set(choices)-set(r))
assert set(r)==set(choices)|set(excluded)
assert set(choices)&set(excluded)==set()
shared0=json.load(open('../comparative_annotation_v13/shared.json'))
shared={int(x['id'][1:]):x for x in shared0}
assert set(shared)==set(r)
P=[];X=[]
for i,x in sorted(r.items()):
 assert x['article']==x['sources'][:8]
 if i in excluded:
  X.append(dict(id=x['id'],article=x['article'],finding=x['finding'],source=x['sources'],evidence=x['evidence'],reason=excluded[i]));continue
 a,b,g1,g2,reason=choices[i]
 assert (not a or a in h) and (not b or b in V),(i,a,b)
 assert (g1=='U')==(not a) and (g2=='U')==(not b)
 # For identical HPO IDs apply identical definition and grading in both arms.
 if a==b:assert g1==g2,(i,a)
 z=shared[i]
 P.append(dict(id=x['id'],article=x['article'],dimension=x['dimension'],role=x['role'],assertion=x['assertion'],finding=x['finding'],source=x['sources'],context_ids=x['context'],evidence=x['evidence'],hpo=a,hpo_label=h[a]['label'] if a else '',hpo_grade=g1,taxonomy=b,taxonomy_label=V[b]['name'] if b else '',taxonomy_grade=g2,rationale=reason,hpo_definition=h[a]['definition'] if a else '',taxonomy_definition=(V[b]['local_definition'] or V[b]['official_definition']) if b else '',taxonomy_official_definition=V[b]['official_definition'] if b else '',prior_basis=x['basis']))
# Retrieve from full native vocabulary and the focused taxonomy only. Structural nodes cannot be coded.
def rows(name,rows):
 with open(name+'.csv','w',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def pop(z):
 return z['assertion'] in ('Affirmed','Improving','Historical, stopped')
main=[x for x in P if x['role']=='Phenomenon']
ind=[x for x in P if x['role']=='Conditional indicator']
assert len(P)==216 and len(main)==175 and len(ind)==41 and len(X)==4
S=[]
for name,Z in [('Core phenomena, all assertions',main),('Core phenomena, affirmed/historical',[z for z in main if pop(z)]),('Indicators, all assertions',ind),('Indicators, affirmed/historical',[z for z in ind if pop(z)]),('All included, all assertions',P),('All included, affirmed/historical',[z for z in P if pop(z)])]:
 for dim in ('All','Positive','Negative'):
  K=[z for z in Z if dim=='All' or z['dimension']==dim]
  if not K:continue
  S.append(dict(population=name,dimension=dim,n=len(K),hpo_full=sum(z['hpo_grade']=='F' for z in K),hpo_partial=sum(z['hpo_grade']=='P' for z in K),hpo_uncoded=sum(z['hpo_grade']=='U' for z in K),taxonomy_full=sum(z['taxonomy_grade']=='F' for z in K),taxonomy_partial=sum(z['taxonomy_grade']=='P' for z in K),taxonomy_uncoded=sum(z['taxonomy_grade']=='U' for z in K)))
C=[]
for case in j['cases']:
 id=case['article'];Z=[z for z in main if z['article']==id];I=[z for z in ind if z['article']==id]
 C.append(dict(article=id,title=case['title'],access=case['access'],core=len(Z),positive=sum(x['dimension']=='Positive' for x in Z),negative=sum(x['dimension']=='Negative' for x in Z),indicators=len(I),HPO_full=sum(x['hpo_grade']=='F' for x in Z),HPO_partial=sum(x['hpo_grade']=='P' for x in Z),HPO_uncoded=sum(x['hpo_grade']=='U' for x in Z),Taxonomy_full=sum(x['taxonomy_grade']=='F' for x in Z),Taxonomy_partial=sum(x['taxonomy_grade']=='P' for x in Z),Taxonomy_uncoded=sum(x['taxonomy_grade']=='U' for x in Z)))
def arm(k):
 return [dict(id=z['id'],article=z['article'],dimension=z['dimension'],role=z['role'],finding=z['finding'],assertion=z['assertion'],evidence=z['evidence'],sources=z['source'],code=z[k],label=z[k+'_label'],definition=z[k+'_definition'],grade=z[k+'_grade'],reason=z['rationale']) for z in P]
A=arm('hpo');B=arm('taxonomy')
for name,z in [('Summary',S),('Cases',C),('Core',main),('Indicators',ind),('Excluded',X),('HPO',A),('Taxonomy',B)]:
 rows(name,z)
shared_subset=[shared[int(z['id'][1:])] for z in P]
json.dump(shared_subset,open('shared_observations.json','w'),ensure_ascii=False,indent=2)
for name,z in [('hpo_only',A),('integrated_taxonomy',B),('paired_comparison',P),('summary',S)]:
 json.dump(z,open(name+'.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(HPO_terms=19894,integrated_terms=143,scope='175 core phenomena, 41 supporting indicators, 4 related findings excluded',HPO_release=E['base'],taxonomy_release=E['version'],full='Supported coding distinction',partial='Broader, narrower or otherwise incompletely supported distinction. Preserve exact source target/qualifier; no stronger assertion.',uncoded='No adequate code selected',method='AI-assisted paired annotation on existing source-derived observations; earlier screening informed by taxonomy; no independent clinical validation.'),open('metadata.json','w'),indent=2)
W={}
for name,z in [('Summary',S),('Cases',C),('Core',main),('Indicators',ind),('Excluded',X),('HPO',A),('Taxonomy',B),('Differences',[x for x in P if x['hpo']!=x['taxonomy'] or x['hpo_grade']!=x['taxonomy_grade']])]:
 W[name]=[list(z[0])]+[list(x.values()) for x in z]
json.dump(W,open('workbook_data.json','w'),ensure_ascii=False)
print(S[0],S[3],S[6],S[12])
print('Outside focus HPO selections:',sorted(set(z['hpo'] for z in P if z['hpo'] and z['hpo'] not in V)))

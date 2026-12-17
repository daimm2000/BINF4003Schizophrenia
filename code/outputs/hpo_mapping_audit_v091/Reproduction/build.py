from scan import *
from itertools import product
out=Path('..')
def lines(f):return [l.strip().split('|') for l in open(f)]
cats=dict(zip('ECBNRMU',['Exact','Close','Broader','Narrower','Related','No adequate match','Unresolved']))
rev={v:k for k,v in cats.items()}
def fq(h):return h+' '+label(h) if h else 'None'
def fmt(hs):return '\n'.join(fq(h) for h in hs) or 'None'
def syn(h):return '\n'.join(k+' • '+' / '.join(v) for k,v in A[h]['synonyms'].items() if v) or 'None'
def idn(s):return 'N'+s if s.isdigit() else s
init=dict(zip(clin,open('initial').read().split(),strict=True))
extra={('N'+s.split()[0],H(s.split()[1])):t for s,t in lines('extras')}
conf={H(i):t for i,t in lines('conflict')}
sy=[(H(i),s,t) for i,s,t in lines('syn')]
assert all(s in A[h]['synonyms']['EXACT'] for h,s,t in sy)
assert not extra.keys()&pairs.keys()
search=json.load(open('../Search_091.json'))
D={};yes='Yes';no='No'
for s,*v1 in lines('decisions'):
 i,h,abc,c,z=s.split();k=idn(i);h=H(h) if h!='-' else None
 if len(v1)==2:v1=[v1[0],'-','-',v1[1]]
 keep,lose,add,why=v1
 x=prior[k];n=nodes[k];p=x['Selected HPO ID'];g=rev[x.get('Mapping Category',x.get('Category'))]
 safe=h if z=='=' else H(z) if z!='-' else None
 a1,b1,f=abc
 selected=h if f not in 'UM' else None
 assert ((not safe or (k,safe) in pairs or (k,safe) in extra) and (not h or h in A)),(k,safe)
 D[k]=dict(h=h,p=p,g=g,abc=abc,f=f,t=selected,z=safe,r=why,keep=keep,lose=lose,add=add,c=dict(H='High',M='Moderate',L='Low')[c],name=n['Preferred Clinical Term'])
assert set(D)==set(nodes)
def conflict(h):
 return [u for u in conf if u==h or h and u in A[h]['ancestors']]
def detail(h):
 if not h:return 'No single candidate'
 return '\n'.join(conf[u] for u in conflict(h)) or 'No decisive hierarchy conflict identified. See the specific scope test.'
def desc(h):
 if not h:return 'No target.'
 d=A[h]['definition']
 if not d:return 'Definition absent. No defining conditions inferred from synonyms.'
 return '\n'.join(x for x in re.split('(?<=[.]) (?=[A-Z])',d) if re.search(r'\b(often|may|can|frequent\w*|typical\w*|generally|some|usually|e\.g|example|such as|sometimes)\b',x,re.I)) or 'No explicit illustrative qualifier detected.'
def scope(k,h):
 if not h:return 'No defensible single target.'
 t=A[h]['definition']
 if not t:return 'Undefined. No added conditions inferred.'
 return t.split('. ')[0]+('.' if '. ' in t else '')
def reason(k,h):
 if not h:return D[k]['r']
 if (k,h) in extra:return extra[k,h]
 return pairs[k,h]['Comparison']
def alt(k,h):
 v=search[k];r=[]
 for i in ['name','definition','expanded']:
  if h in v[i]:r.append(i+' rank '+str(v[i].index(h)+1))
 for seed,sets in v['graph'].items():
  for t,ids in sets.items():
   if h in ids:r.append(t+' of '+seed)
 return ' / '.join(r[:5]) or 'Full-index contrast by label, scoped synonym or definition'
def codeflags(h):return [s for t,s,r in sy if t==h]
def same(k):return D[k]['p']==D[k]['t'] and D[k]['f']==D[k]['g']
def fam(k):return 'Clinical' if k in clin else 'Class' if k.startswith('O') else 'Grouping'
def delta(a,b):return cats[a]+' → '+cats[b] if a!=b else 'Stable'
def fallback(k,z):
 if not z:return 'None. '+D[k]['r']
 if z==D[k]['h'] and D[k]['f']=='E':return 'No direct sense loss. Confirm the frozen context and review any ancestor warning.'
 return {25779:'Retains abnormal conviction. Drops fixity and the specific proposition or mechanism.',4000072:'Retains abnormal expressive language. Drops discourse mechanism, trigger and timing.',8765:'Retains hearing without stimulus. Drops linguistic form, ownership, content and timing.',25766:'Retains abnormal display. Drops reduction, severity and channel.',5200011:'Rate alone. Loses quantity, intensity and interruption resistance.',5200214:'Bodily percept only. Surface location is lost.',4000068:'Interest only. Direction, prior level and commitment are unspecified.',5200010:'Intonation only. Loses direction and persistence.',4000087:'Facial communication only. Direction and cue modulation are lost.'}.get(code(z),D[k]['lose'])
def origsafe(k):
 d=D[k];z=d['z']
 if z and (k,z) in pairs and pairs[k,z]['Category'] in ['Exact','Broader']:return z
 if d['g'] in 'EB' and d['p'] and k not in ['N041','N081','N088','N112']:return d['p']
 return None
rows={};comparison=[];synrows=[];confrows=[];sense=[];facts={};cfset=set()
for k in nodes:
 d=D[k];x=prior[k];n=nodes[k];h,p,g,abc,f,t,z,r,keep,lose,add,c,name=d.values()
 aa,bb,cc=abc
 l,m={'E':('Yes','Yes'),'C':('Unverified','Unverified'),'B':('Yes','No'),'N':('No','Yes'),'R':('No','No'),'U':('Unknown','Unknown'),'M':('N/A','N/A')}[f]
 if f=='C':
  l,m={'008':('Unverified','Unverified'),'042':('Unverified','Yes'),'046':('Unverified','Unverified'),'038':('Unverified','No'),'084':('Unverified','Yes')}.get(k[1:],(l,m))
 ident={'Clinical Concept ID':k,'Clinical Preferred Term':name}
 limitation=detail(h) if h else 'No adequate match after screening. Retrieval recall is unknown.'
 flags=conflict(h)
 if k=='N041':limitation+=' Local equivalence only. Block identifier reuse pending hierarchy review.'
 if f=='U':limitation+=' Review lead only. No selected ID.'
 material={'E':'No at entry level','C':'Limited but prevents verified substitution','M':'No candidate to substitute','U':'Undetermined'}.get(f,'Yes')
 rows[k]=ident|{'Original Mapping Category':cats[g],'Final Recommended Mapping':cats[f],'Original HPO Candidate':p,'Revised HPO Candidate':t,'HPO Preferred Label':label(t) if t else None,'Mapping Confidence':c,'Decision Rationale':r,'Best Semantic Candidate':t,'Best Safe Representation':z,'Exact Reusable Identifier':t if f=='E' and t==z else None,'Human Reviewer Decision':None,'Review lead only':h if not t else None,'Clinical Role':x.get('Clinical Role',x.get('Role')),'Dimension':x.get('Dimension'),'Clinical Definition':n['Harmonized Definition'],'Definitional Constraints':n['Defining Characteristics'],'Inherited constraints':x.get('Inherited Semantic Constraints',n['Required definition IDs']),'Clinical boundaries':n['Clinical Boundary Notes'],'Interpretation conditions':x.get('Interpretation Conditions'),'HPO Definition':A[h]['definition'] if h else None,'HPO Synonyms':syn(h) if h else None,'HPO Parents':fmt(A[h]['parents']) if h else None,'Relevant HPO Ancestors':fmt(A[h]['ancestors']) if h else None,'HPO Children':fmt(A[h]['children']) if h else None,'HPO opening clause':scope(k,h),'Descriptive Characteristics':desc(h),'Definition-Based Mapping':cats[aa],'Hierarchy-Aware Mapping':cats[bb],'Clinical-to-HPO Subsumption':l,'HPO-to-Clinical Subsumption':m,'Material difference':material,'Information Preserved':keep,'Information Lost':lose if lose!='-' else 'None identified at entry level','Unsupported Information Added':add if add!='-' else 'None identified at entry level','Evidence Limitations':limitation,'Safe representation limits':fallback(k,z),'Source references':x.get('Clinical Source References',x.get('Evidence')),'Evidence IDs':n['Evidence IDs'],'Original decision visible':'Yes during comparison. First lead recorded before reopening row table.' if k in clin else 'Yes','Screening lead':fq(H(init[k])) if k in init and init[k]!='-' else None,'Decision revised':not same(k),'Original confidence':x.get('Mapping Confidence'),'Previous reason':x.get('Semantic Justification',x.get('Scope'))}
 for u in flags:
  confrows.append({'ID':k,'Target or lead':fq(h),'Conflict entry':fq(u),'Official definition':A[u]['definition'],'Scoped synonyms':syn(u),'Issue and interpretation':conf[u],'A to B':delta(aa,bb),'B to C':delta(bb,f),'Final':cats[f],'Application':r,'Residual uncertainty':limitation})
 for i,u in list(pairs)+list(extra):
  if i!=k:continue
  a2=A[u];priorpair=pairs.get((i,u),{})
  role='Primary' if u==t else 'Review lead' if h==u else 'Safe fallback' if u==z else 'Alternative'
  ev=reason(k,u)
  comparison.append({'ID':k,'Clinical term':name,'Scope':fam(k),'Candidate':u,'Label':label(u),'Audit use':role,'New shortlist pair':not bool(priorpair),'Search route':alt(k,u),'Prior retrieval':priorpair.get('Retrieval method'),'Previous category':priorpair.get('Category'),'Audit comparison':r if u==h else ev if (k,u) in extra else fallback(i,z) if u==z else ('Retained as comparison only. '+ev),'Review action':('New comparison' if not priorpair else 'Reassessed primary or lead' if u==h else 'Verified broader fallback' if u==z else 'Superseded target. '+r if u==p else 'Reconsidered against preferred scope. '+r),'Prior comparison':priorpair.get('Comparison'),'Definition':a2['definition'],'Definition status':'Present' if a2['definition'] else 'Absent','Synonyms':syn(u),'Parents':fmt(a2['parents']),'Hierarchy caution':detail(u),'Source':str(a2['definition_source'])})
  for uu,ss,rr in sy:
   if uu==u:synrows.append({'ID':k,'Candidate':fq(u),'Scope':'EXACT','Official synonym':ss,'Conflict':rr,'Candidate role':role,'Official definition':a2['definition'],'Impact':r if u==h else ev})
  facts[u]=a2
 sense.append({'ID':k,'Term':name,'Scope':fam(k),'Target or lead':fq(h),'v0.9':cats[g],'A':cats[aa],'B':cats[bb],'C':cats[f],'Old to A':delta(g,aa),'A to B':delta(aa,bb),'B to C':delta(bb,f),'Old to C':delta(g,f),'Assumption':r,'Hierarchy evidence':limitation})
def multi(keys,field):
 b=defaultdict(list)
 for k in keys:
  if D[k][field]:b[D[k][field]].append(k)
 return {h:v for h,v in b.items() if len(v)>1}
oldm,newm,safem=[multi(clin,i) for i in 'ptz']
cluster=[]
for i,status,base1,lost,other in lines('clusters'):
 h=H(i);ks=list(dict.fromkeys(oldm.get(h,[])+newm.get(h,[])))
 def members(field):return '\n'.join(k+' '+D[k]['name']+' • '+cats[D[k]['g' if field=='p' else 'f']] for k in clin if D[k][field]==h) or 'None'
 cluster.append({'Target':fq(h),'Assessment':status,'Previous members':members('p'),'Current members':members('t'),'Preserved':base1,'Distinct axes lost':lost,'Alternative and possible attributes':other,'Other active candidates tested':fmt(sorted({u for k,u in list(pairs)+list(extra) if k in ks and u!=h})),'Safe-use members':', '.join(safem.get(h,[]))})
assert {H(x[0]) for x in lines('clusters')}==set(oldm)|set(newm)
groups={'All clinical concepts':clin}
for t1 in ['Phenomenon','Conditional indicator','Related finding','Positive','Negative']:
 groups[t1]=[k for k in clin if t1 in (rows[k]['Clinical Role'],rows[k]['Dimension'])]
groups['Organizational classes']=[k for k in nodes if k.startswith('O')]
groups['Clinical groupings']=[k for k in nodes if k.startswith('C')]
assert list(map(len,groups.values()))==[92,53,28,11,56,36,12,2]
def stats(keys,stage):
 g='g' if stage==0 else 'f';s='p' if not stage else 't'
 def which(k):return D[k][s] or (D[k]['h'] if D[k][g]=='U' else None)
 q=Counter(D[k][g] for k in keys)
 return {v:q[i] for i,v in cats.items()}|{'Exact + Close':q['E']+q['C'],'Safe representation (old reconstructed)':sum(bool(origsafe(k) if not stage else D[k]['z']) for k in keys) if keys[0] in clin else None,'Distinct selected IDs':len(set(D[k][s] for k in keys)-{None}),'Shared targets':len(multi(keys,s)),'Selected rows':sum(bool(D[k][s]) for k in keys),'Definition or hierarchy flags':sum(bool(conflict(which(k))) for k in keys),'EXACT synonym flags':sum(bool(codeflags(which(k))) for k in keys),'Revised since v0.9':sum(not same(k) for k in keys) if stage else 0}
metrics=[];sensitivity=[]
for group,ks in groups.items():
 n=len(ks);o1,b1=stats(ks,0),stats(ks,1)
 for m,j in o1.items():
  u=b1[m]
  metrics.append({'Group':group,'Measure':m,'N':n,'Original':j,'Revised':u,'Original %':round(100*j/n,4) if j!=None else None,'Revised %':round(100*u/n,4) if j!=None else None,'Delta pp':round(100*(u-j)/n,4) if j!=None else None,'Count change':u-j if j!=None else None})
 for j,s in enumerate(['v0.9','A','B','C']):
  seq={k:D[k]['g']+D[k]['abc'] for k in ks};cnt=Counter(x[j] for x in seq.values())
  sensitivity.append({'Group':group,'Stage':s,'N':n,**{c:cnt[q] for q,c in cats.items()},'Exact + Close':cnt['E']+cnt['C'],'Exact %':round(cnt['E']*100/n,4),'Exact + Close %':round((cnt['E']+cnt['C'])*100/n,4),'Category vs original':sum(x[j]!=x[0] for x in seq.values()),'Category vs preceding':sum(x[j]!=x[j-1] for x in seq.values()) if j else 0,'Unresolved IDs':', '.join(k for k,x in seq.items() if x[j]=='U')})
def matrix(group,ks,i,j):
 return [{'Group':group,'From':'0ABC'[i],'To':'0ABC'[j],'Origin':cats[oldc],**{v:sum((D[k]['g']+D[k]['abc'])[i]==oldc and (D[k]['g']+D[k]['abc'])[j]==newc for k in ks) for newc,v in cats.items()}} for oldc in cats]
trans=[r for group,ks in groups.items() for i,j in [(0,3),(0,1),(1,2),(2,3),(1,3)] for r in matrix(group,ks,i,j)]
edges={(x['Subject ID'],x['Object ID']):x['Edge ID'] for x in a['edges'] if x['Relationship Type']=='is_a' and x['Semantic Review Decision']=='Accepted'}
paths={z:list(z) for z in edges}
while True:
 add1={(x,z):p+[z] for (x,y),p in paths.items() for y1,z in edges if y==y1 and (x,z) not in paths}
 if not add1:break
 paths.update(add1)
assert len(edges)==110 and all(i!=j for i,j in paths)
th=['E','EC','ECBN','ECBNR']
def status(i,j,level,stage):
 t,g=('t','f') if stage else ('p','g')
 if not D[i][t] or not D[j][t]:return 'Missing'
 if D[i][g] not in level or D[j][g] not in level:return 'Insufficient'
 return 'Collapsed' if D[i][t]==D[j][t] else 'Comparable'
ledger=[]
for (i,j),path in paths.items():
 u,vv=D[i],D[j]
 ledger.append({'Child':i,'Ancestor':j,'Edge':edges.get((i,j)),'Path type':'Direct' if (i,j) in edges else 'Indirect','Pair type':fam(i)+' to '+fam(j),'Witness':' > '.join(path),'Child ID':u['t'],'Ancestor ID':vv['t'],'Child category':cats[u['f']],'Ancestor category':cats[vv['f']],'Same ID':bool(u['t'] and u['t']==vv['t']),**{pre+l:status(i,j,l,stage) for stage,pre in enumerate(['Old ','New ']) for l in th}})
ready=[]
for rel,typ,l in product(['Direct','Indirect','All pairs'],['All','Clinical to Clinical','Clinical to Class','Class to Class'],th):
 sub=[x for x in ledger if (typ=='All' or typ==x['Pair type']) and (rel=='All pairs' or rel==x['Path type'])]
 n=len(sub);d1={'Relationships':rel,'Endpoints':typ,'Level':l,'N':n}
 for pre in ['Old ','New ']:
  q=Counter(x[pre+l] for x in sub)
  d1.update({pre+t:q[t] for t in ['Comparable','Collapsed','Missing','Insufficient']})
  d1[pre+'eligible']=q['Comparable']+q['Collapsed'];d1[pre+'comparable %']=round(100*q['Comparable']/n,3) if n else None
 d1['Delta pp']=round(100*(d1['New Comparable']-d1['Old Comparable'])/n,3) if n else None
 ready.append(d1)
if __name__=='__main__':
 print(stats(clin,0),stats(clin,1));print(sensitivity[:4]);print([(x['Relationships'],x['Endpoints'],x['N'],x['Level'],x['New Comparable'],x['New Collapsed'],x['New Missing']) for x in ready if x['Endpoints']=='All' or x['Relationships']=='Direct'])
 print(len(extra),len(comparison),len(confrows),len(synrows),len(safem),len([k for k in clin if D[k]['p']!=D[k]['t']]))
rules={H(i):(t,r) for i,t,r in lines('constraints')}
for k,d in D.items():
 h=d['h'];row=rows[k]
 row['HPO necessary core'],row['Descriptive Characteristics']=rules[h] if h else ('No single target','No definition assigned')
 del row['HPO opening clause']
 if k in clin:
  row['Retrospective v0.9 safe proxy']=origsafe(k)
  row['Safe label']=label(d['z']) if d['z'] else 'No suitable safe representation'
  row['Safe necessary test']=rules[d['z']][0] if d['z'] else 'No assignment'
  row['Safe caution']=detail(d['z']) if d['z'] else 'No assignment'
  row['Safe scope']='Exact' if row['Exact Reusable Identifier'] else 'Broader' if d['z'] else 'None'
  row['Safe route']=reason(k,d['z']) if d['z'] and d['z']!=d['h'] else d['r']
  if d['f']=='M':row['Unsupported Information Added']='N/A. No substitution proposed.'
  if d['z'] and d['z']!=d['h']:
   row['Safe route']=nodes[k]['Defining Characteristics']+' → '+rules[d['z']][0]+'. '+fallback(k,d['z'])
  row['Safe scope guard']='Require the finding in its frozen context. Never infer the associated symptom. '+('Use the specific entry sense only. Block automatic ancestor claims.' if conflict(d['z']) else 'Confirm the target criterion.') if d['z'] else 'Withhold coding.'
  row['Confidence basis']={'High':'Explicit shared criterion or clear counterexample establishes the direction at entry level. ','Moderate':'Judgment depends on a boundary interpretation or hierarchy qualification. ','Low':'Incomplete or conflicting target documentation. '}[d['c']]+d['r']
  row['Conflict flag']=bool(conflict(h));row['EXACT synonym caution']=bool(codeflags(h))
  row['Clinical evidence context']=nodes[k]['Modeling Rationale']
  row['Prior HPO lead']=x0=prior[k]['Review lead']
  row['Material change from v0.9']=delta(d['g'],d['f'])+(' • target changed' if d['p']!=d['t'] else '')
  if k in ('N060','N061','N066'):row['Decision Rationale']+=' The reduced-display target preserves direction better than the former general abnormal-affect target.'
  if k=='N104':row['Decision Rationale']+=' Monotonic speech preserves direction better than abnormal intonation, which remains the fallback.'
  for field in ['Decision revised','Conflict flag','EXACT synonym caution']:row[field]='Yes' if row[field] else 'No'
def subset(keys,cols):return [{name:rows[k][name] for name in cols} for k in keys]
cl=[rows[k] for k in clin];org=[rows[k] for k in nodes if k not in clin]
def cut(keys,s):return subset(keys,('Clinical Concept ID|Clinical Preferred Term|'+s).split('|'))
def audit(q):
 return cut([k for k in clin if D[k]['g'] in q or D[k]['f'] in q],'Original Mapping Category|Final Recommended Mapping|Original HPO Candidate|Revised HPO Candidate|Review lead only|Clinical-to-HPO Subsumption|HPO-to-Clinical Subsumption|Material difference|Unsupported Information Added|Information Lost|Decision Rationale|HPO necessary core|Descriptive Characteristics|Evidence Limitations|Mapping Confidence|Human Reviewer Decision')
changes=cut(clin,'Decision revised|Material change from v0.9|Original HPO Candidate|Revised HPO Candidate|Original Mapping Category|Final Recommended Mapping|Previous reason|Decision Rationale|Original confidence|Mapping Confidence|Human Reviewer Decision')
safe=cut(clin,'Best Semantic Candidate|Final Recommended Mapping|Best Safe Representation|Safe label|Safe scope|Safe scope guard|Exact Reusable Identifier|Safe necessary test|Safe representation limits|Safe caution|Safe route|Retrospective v0.9 safe proxy|Human Reviewer Decision')
loss=cut(clin,'Final Recommended Mapping|Revised HPO Candidate|Information Preserved|Information Lost|Unsupported Information Added|Safe representation limits|Decision Rationale')
checks=[]
def check(name,test,note):
 assert test,name
 checks.append({'Check':name,'Result':'PASS','Evidence':str(note)})
check('Frozen sources',len(A)==19894 and len(T)==20482,sha(hp)+' • '+o['version'])
check('Source verification',len(prior)==106 and len(trace)==106,'Manifest hashes, OBO reparse, frozen source tables and v0.9 Excel / CSV / JSON agreement')
check('Clinical inventory',len(cl)==len(set(clin))==92 and all(prior[k]['Clinical Definition']==nodes[k]['Harmonized Definition'] for k in clin),sha(base))
check('Group counts',len(org)==14,[len(z) for z in groups.values()])
check('Active IDs',all(x in A for x in facts) and all(d['z'] in facts or not d['z'] for d in D.values()),len(facts))
check('Selection',all((d['f'] in 'MU')==(not d['t']) for d in D.values()),'Unresolved and unmatched excluded from target counts')
check('Search space',len(search)==106 and all(k in search for k in prior),len(A))
check('Unique comparisons',len(comparison)==len(pairs)+len(extra)==len({(x['ID'],x['Candidate']) for x in comparison}),len(comparison))
check('Synonym scopes',all(s in A[h]['synonyms']['EXACT'] for h,s,t in sy),len(sy))
check('Exact reuse',all(not x['Exact Reusable Identifier'] or x['Final Recommended Mapping']=='Exact' and x['Exact Reusable Identifier']==x['Best Safe Representation'] for x in cl),sum(bool(x['Exact Reusable Identifier']) for x in cl))
check('No unsupported direct assignment',all(not d['z'] or d['z']!=d['t'] or d['f'] in 'EB' for d in D.values()),len(safe))
check('Sensitivity denominators',all(sum(x[v] for v in cats.values())==x['N'] for x in sensitivity),len(sensitivity))
check('Transitions',sum(sum(x[v] for v in cats.values()) for x in trans[:7])==92,'7 by 7')
check('Shared targets',len(oldm)==19 and len(cluster)==len(set(oldm)|set(newm)),len(newm))
check('Closure',len(edges)==110 and all((i,z) in paths for i,j in paths for y,z in edges if y==j),len(paths))
check('Edge partitions',all(sum(x[pre+t] for t in ['Comparable','Collapsed','Missing','Insufficient'])==x['N'] for x in ready for pre in ['Old ','New ']),len(ready))
check('Human adjudication pending',all(x['Human Reviewer Decision']==None for x in cl+org),'Computational recommendations only')
manual={
'Exact':'Entry-level equivalence. N041 is withheld from reuse.',
'Close':'Limited residual differences. No automatic substitution.',
'Broader':'HPO includes more instances.',
'Narrower':'HPO imposes extra conditions.',
'Related':'Overlap alone cannot anchor comparison.',
'No adequate match':'No selected target after retrieval.',
'Unresolved':'Review leads only. See N037 and N068.',
'Exact + Close':'Descriptive correspondence only.',
'Safe representation (old reconstructed)':'Prior proxy reconstructed from shortlist. No recorded v0.9 safe field.',
'Distinct selected IDs':'Count per 92 concepts. Related included.',
'Shared targets':'Clusters per 92 concepts. See Many-to-One Analysis.',
'Selected rows':'Includes Related. Excludes review leads.',
'Definition or hierarchy flags':'Review flags on selected targets or leads, including inherited cautions.',
'EXACT synonym flags':'Rows exposed to flagged official aliases on target or lead.',
'Revised since v0.9':'Any target or category revision. 13 category changes.'}
summary=[{'Clinical measure':m['Measure'],'v0.9':m['Original'],'v0.9.1':m['Revised'],'Old %':m['Original %'],'New %':m['Revised %'],'Delta pp':m['Delta pp'],'Interpretation':manual[m['Measure']]} for m in metrics if m['Group']=='All clinical concepts']
for m,j,note in [('Exact identifiers released for reuse',sum(bool(x['Exact Reusable Identifier']) for x in cl),'Local equivalence with no direct hierarchy contradiction. Human review pending.'),('New shortlist pairs',len(extra),'Additional comparisons across all clinical concepts.'),('Exact direct edges',ready[0]['New Comparable'],'Out of 110. No formal hierarchy reconciliation.'),('Exact or Close direct edges',ready[1]['New Comparable'],'Distinct endpoints only. Exploratory.')]:
 summary.append(dict(zip(summary[0],[m,None,j,None,None,None,note])))
tables={}
def tab(file,title,rr):
 assert rr and len(title)<=31 and all(list(x)==list(rr[0]) for x in rr),(file,title,len(title))
 tables[file]=(title,rr)
tab('Summary','Summary',summary)
tab('Reviewed_Mappings','All 92 Reviewed Mappings',cl)
tab('Decision_Changes','Original vs Revised Decisions',changes)
for code1,title in [('E','Exact Mapping Audit'),('C','Close Mapping Audit'),('BN','Broader and Narrower Review'),('R','Related Mapping Review'),('MU','Missing and Unresolved Review')]:tab(title.replace(' ','_'),title,audit(code1))
tab('Newly_Identified_Candidates','Newly Identified Candidates',[x for x in comparison if x['New shortlist pair']])
tab('Definition_and_Hierarchy_Conflicts','Definition & Hierarchy Issues',confrows)
tab('Synonym_Conflicts','Synonym Conflicts',synrows)
tab('Best_Safe_Representations','Best Safe Representations',safe)
tab('Many_to_One','Many-to-One Analysis',cluster)
tab('Semantic_Information_Loss','Semantic Information Loss',loss)
tab('Mapping_Sensitivity_Analysis','Mapping Sensitivity Analysis',sense)
tab('Clinical_Role_Coverage','Clinical Role Coverage',metrics[15:60])
tab('Clinical_Dimension_Coverage','Clinical Dimension Coverage',metrics[60:90])
tab('Organizational_Alignment','Organizational Alignment',org)
tab('Structural_Comparison_Readiness','Structural Comparison Readiness',ready)
tab('Source_References','Source References',old['source_references'])
tab('Validation_Checks','Validation Checks',checks)
tab('Candidate_Comparisons','Candidate Comparisons',comparison)
tab('Sensitivity_Counts','Sensitivity Counts',sensitivity)
tab('Transition_Matrix','Transition Matrix',trans)
tab('Coverage','All Group Statistics',metrics)
tab('Edge_Ledger','Direct and Indirect Pairs',ledger)
tab('HPO_Constraint_Review','HPO Constraint Review',[{'ID':h,'Label':label(h),'Official definition':A[h]['definition'],'Defining core for review':c1,'Descriptive or contextual reading':c2,'Synonyms':syn(h),'Parents':fmt(A[h]['parents']),'Hierarchy interpretation':detail(h),'Children':fmt(A[h]['children'])} for h,(c1,c2) in rules.items()])
tab('Search_Log','Audit Search Log',[{'ID':k,'Clinical term':D[k]['name'],'Name query':q['queries'][0],'Definition query':q['queries'][1],'Expanded query':q['queries'][2],'Name hits shown':fmt(q['name'][:5]),'Definition hits shown':fmt(q['definition'][:5]),'Expanded hits shown':fmt(q['expanded'][:5]),'Graph seeds':len(q['graph']),'Prior pairs':sum(i==k for i,h in pairs),'New pairs':sum(i==k for i,h in extra),'Prior gap':next((g['Gap'] for g in old['Semantic_Gap_Analysis'] if k==g['ID']),None)} for k,q in search.items()])
tab('Transition_Rates','Transition Rates',[dict(Group=x['Group'],Origin=x['Origin'],Destination=cat,Count=x[cat],Denominator=len(groups[x['Group']]),Inventory_percent=round(x[cat]*100/len(groups[x['Group']]),4),Origin_percent=round(x[cat]*100/sum(x[v] for v in cats.values()),4) if sum(x[v] for v in cats.values()) else None) for x in trans if x['From']=='0' and x['To']=='C' for cat in cats.values()])
tab('Clinical_Evidence','Clinical Evidence',old['clinical_evidence'])
tab('Indicator_Conditions','Indicator Conditions',a['indicator_conditions'])
book={};bundle={'version':'0.9.1','release':old['release'],'status':'Computational audit. Human review pending.','HPO evidence':facts,'sheet index':{f:t for f,(t,rr) in tables.items()}}
for f,(t,rr) in tables.items():
 bundle[f]=rr
 with open(out/(f+'.csv'),'w',encoding='utf-8-sig',newline='') as fp:
  writer=csv.DictWriter(fp,fieldnames=list(rr[0]));writer.writeheader();writer.writerows(rr)
 cols=list(rr[0]);widths=[]
 for h in cols:
  lengths=sorted(len(str(x[h] or '')) for x in rr);widths.append(min(76,max(15,min(len(h)+3,27),int(lengths[int(len(rr)*.87)]*.78),int(max(lengths)/21))))
 if t=='Summary':widths=[39,13,13,14,14,14,64]
 if t in ('All 92 Reviewed Mappings','Organizational Alignment'):widths[:9]=[18,33,22,22,20,20,33,18,65]
 book[t]=['Schizophrenia   /   HPO semantic audit     •     v0.9.1' if not book else f'{len(book)+1:02}    {f.replace("_"," ")}     /     {len(rr)} rows',widths,[cols]+[list(x.values()) for x in rr]]
for f,ob in [('Schizophrenia_HPO_Alignment_v091',bundle),('Validation_Report',dict(checks=checks,post_export='Release_Verification.json'))]:
 (out/(f+'.json')).write_text(json.dumps(ob,ensure_ascii=False,indent=2,allow_nan=False))
Path('data.json').write_text(json.dumps([book]))

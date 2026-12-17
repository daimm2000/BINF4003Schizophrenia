from src import *
from extract import L,save
T={r['ID']:r for r in csv.DictReader(open('../taxonomy_revision_v10/Alignment.csv',encoding='utf-8-sig'))}
E={x['unit']:x for x in L}
O=[];U=collections.defaultdict(list)
for line in open('decisions.txt'):
 units,data=line.strip().split(' ',1);ids=list(map(int,units.split(',')));case=E[ids[0]]['source'][:8]
 assert all(E[i]['source'].startswith(case) for i in ids)
 for part in data.split('|'):
  flag=part[0];status={'?':'Review','#':'Dimension only','x':'Exclude'}.get(flag,'Retain')
  state={'!':'Denied','~':'Uncertain','-':'Absent','=':'Resolved','+':'Improving','^':'Historical, stopped','?':'See evidence','#':'See evidence','x':'See evidence'}.get(flag,'Affirmed')
  key,_,note=part.partition(':');key=key.lstrip('?!~-+=^');code='N'+key.zfill(3) if key.isdigit() and key!='0' else ''
  if not note:note=part[1:]
  c=T[code] if code else {};oid='R%03d'%(len(O)+1)
  if not code and status=='Retain':status='Review'
  for i in ids:U[i].append(oid)
  O.append(dict(id=oid,article=case,decision=status,dimension=c.get('Dimension',''),role=c.get('Role',''),assertion=state,finding=note,accepted=code if status=='Retain' else '',candidate=code if status=='Review' else '',term=c.get('Local term',''),units=units,sources=' | '.join(dict.fromkeys(E[i]['source'] for i in ids)),evidence=' […] '.join(E[i]['text'] for i in ids),definition=c.get('Local definition','')))
for e in L:
 assert S[e['source']][e['start']:e['end']]==e['text']
 e['links']=' '.join(U[e['unit']]);e['screen']='Linked' if e['links'] else 'Context / repeated mention' if re.search('hallucin|delus|speech|voice|negativ|positiv|thought|withdraw|motiv|social|percept|jinn|interest|express',e['text'],re.I) else 'Other clinical or non-target context'
print(len(S),len(L),len(O),collections.Counter(o['decision'] for o in O))
print(collections.Counter((o['dimension'],o['role']) for o in O if o['decision']=='Retain'))
for o in O:print(o['id'][1:],o['units'].split(',')[0],o['accepted'] or o['candidate'] or '-',end=';')
M={int(x.split(':')[0]):[O[int(n)-1] for n in x.split(':')[1].split(',')] for x in open('links.txt').read().split()}
C=[]
for i,r in enumerate(old,1):
 z=M.get(i,[]);assert all(o['article']==r['article_id'] for o in z),(i,r['article_id'])
 C.append(dict(legacy=r['evidence_id'],article=r['article_id'],stratum=r['stratum'],feature=r['normalized_feature'],prior_assertion=r['assertion'],legacy_evidence=r['evidence_paraphrase'],locations=' | '.join(s['id'] for s in r['sources']),status='Related evidence' if z else 'Source unavailable' if i in [281,294,296] else 'Outside target scope',links=' '.join(o['id'] for o in z),decisions=' | '.join(sorted(set(o['decision'] for o in z)))))
assert len(C)==326
print('\n',[(r['legacy'],r['status']) for r in C if r['stratum'] in ['positive','negative'] and not r['links']])
for o in O:o['legacy_leads']=' '.join(c['legacy'] for c in C if o['id'] in c['links'].split())
R=[o for o in O if o['decision']=='Retain']
Q=[o for o in O if o['decision']=='Review']
D=[o for o in R if o['assertion'] in ('Affirmed','Improving','Historical, stopped')]
assert all(o['accepted'] in T for o in R) and len(T)==92 and len(S)==145
assert all(c['links'] for c in C if c['stratum'] in ('positive','negative'))
B=[]
for r in a:
 p=r['id'];z=[o for o in R if o['article']==p]
 B.append(dict(article=p,access='Excerpts' if p[-2:] in ['06','17','18'] else 'Local XML sections',units=sum(k.startswith(p) for k in S),spans=sum(x['source'].startswith(p) for x in L),candidates=sum(o['article']==p for o in O),positive=sum(o['dimension']=='Positive' for o in z),negative=sum(o['dimension']=='Negative' for o in z),review=sum(o['article']==p for o in Q),title=r['title'],url='https://pmc.ncbi.nlm.nih.gov/articles/'+r['pmcid']+'/'))
V=[dict(source=k,section=P[k]['section'] if k in P else 'Abstract' if 'A001' in k else 'Excerpt',characters=len(t),spans=sum(e['source']==k for e in L),text=t) for k,t in sorted(S.items())]
A=[]
def add(m,n,s):A.append(dict(metric=m,count=n,interpretation=s))
add('Reports',len(B),'17 local case-section sets and 3 excerpt-only reports. Selective research extraction.')
add('Source units',len(S),'136 case-section blocks including tables and patient perspective, one abstract and eight excerpts.')
add('Evidence spans',len(L),'Trigger-based passages plus targeted additions. Multiple findings can share one passage.')
add('Screening rows',len(O),'One candidate finding per row where possible. Repeated narrative and table reports may share a row.')
for key,l in [('Retained',R),('Affirmed or historical',D)]:
 add(key,len(l),'The first group includes negation, resolution and uncertainty. The second includes improving and historical stopped episodes.')
 for dim in ['Positive','Negative']:
  Z=[o for o in l if o['dimension']==dim]
  add(key+' / '+dim,len(Z),' • '.join(f'{x} {y}' for x,y in collections.Counter(o['role'] for o in Z).items()))
for k,n in collections.Counter(o['decision'] for o in O if o not in R).items():add(k,n,'Outside retained counts. Candidate IDs are leads only.')
for k,n in collections.Counter(o['assertion'] for o in R).items():add(k,n,'Assertion at the documented encounter or historical time.')
add('Distinct local IDs',len(set(o['accepted'] for o in R)),'Repeated observations count separately across encounters.')
add('Legacy audit',len(C),'Crosswalk links indicate related material only. Old records may pool encounters, use different labels or have different assertions.')
add('Scope',92,'Local taxonomy v1.0. Named symptoms can be retained on author wording alone. Indicators never imply their parent symptoms.')
for x in A:print(*x.values())
W={}
for name,l in [('Summary',A),('Cases',B),('Retained',R),('Review',Q),('Screening',O),('Evidence',L),('Legacy',C),('Sources',V)]:
 save(name,l);W[name]=[list(l[0])]+[list(x.values()) for x in l]
json.dump(W,open('workbook_data.json','w'),ensure_ascii=False)
json.dump(dict(cases=B,sources=V,evidence=L,screening=O,legacy=C),open('Cases_v12.json','w'),ensure_ascii=False,indent=1)

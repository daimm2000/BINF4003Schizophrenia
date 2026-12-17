from shared import *
from lxml import html
import re,collections
def idxfile(f):return {r['id']:r for r in load(f+'.json')}
A=idxfile('hpo_only');B=idxfile('hpo_plus_local')
def idn(s):return 'O'+s if s.isdigit() else s
def readcsv(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
def lines(f):return [l.split('|') for l in Path(f).read_text().splitlines()]
def js(f):return {u['item_id']:u for u in map(json.loads,(root.parent/(f+'.jsonl')).read_text().splitlines()) if u['task']=='C'}
J=js('judge_inputs');K=js('private_key_DO_NOT_SEND');assert len(J)==len(K)==20
lookup={(x['target'],x['arm']):i for i,x in K.items()}
permissions=[];missing=[];used={}
for i,j in J.items():
 d=j['data'];p=K[i]['target'];arm=K[i]['arm'];q=K[i]['lookup'];perm=set(d['permitted_for_C2'])
 assert d['passages'][0]['text']==para[p]['text'] and set(q)=={u['term'] for u in d['comparison_catalog']} and perm<=q.keys()
 used[i]=set()
 for x in d['annotations']:
  ids=[n for n,t in old.items() if t['paragraph']==p and t['finding']==x['finding'] and t['assertion']==x['assertion'] and t['evidence']==x['evidence_span']]
  assert len(ids)==1,(i,x,ids)
  n=ids[0];used[i].add(n)
  assert q.get(x['code'])==old[n]['HPO' if arm=='HPO' else 'combined']
 for t in d['comparison_catalog']:
  u=t['term'];permissions.append(dict(item=i,paragraph=p,arm=arm,alias=u,identifier=q[u],label=t['label'],permitted=u in perm,definition=t.get('definition')))
 for n,x in (A if arm=='HPO' else B).items():
  if x['paragraph']==p and x['code'] and x['code'] not in {q[t] for t in perm}:missing.append((i,n,x['code']))
print('shortlist gaps',missing)
assert sum(map(len,used.values()))==86
csvout('alias_audit',permissions)
time=[]
for ids,anchor,change,qual,ms in lines('temporal.txt'):
 ev=[M[x] for x in ms.split()]
 p=ev[0]['paragraph_id'];text=para[p]['text']
 cue={'01':'During the examination' if 'O008' in ids else 'According to the heteroanamnesis' if 'O010' in ids or 'F01' in ids else 'when asked','02':'At the time of the first hospitalization','03':'for the past two years' if 'O044' in ids else 'From the records' if 'after' in anchor else 'in 2012','04':'In early 2023','09':'First psychotic symptoms manifested 2 months prior' if 'O091' in ids else 'The patient became socially avoidant','12':'at around the age of 18-years-old' if '18' in anchor else 'when she was hospitalized' if 'hospitalization' in anchor else 'She recognized the voices','14':'In the current episode','15':'for 6 months' if 'six' in anchor else 'When she was admitted','19':'While in the hospital' if 'O215' in ids else 'He additionally was prescribed haloperidol and quetiapine, following which','20':'His illness was characterized by'}[p[6:8]]
 start=text.index(cue)
 time.append(dict(ids=ids,anchor=anchor,state=change,limits=qual,mention_ids=ms,evidence=' | '.join(x['span'] for x in ev),paragraph=p,anchor_cue=cue,cue_start=start,cue_end=start+len(cue)))
assert set(i for x in time for i in x['ids'].split())==rows.keys()
csvout('temporal_states',time)
pair=[]
for i,x in rows.items():
 a=A[i];b=B[i]
 pair.append(dict(id=i,paragraph=x['paragraph'],episode=x['episode'],finding=x['finding'],assertion=x['assertion'],HPO=a['code'],extended=b['code'],label_A=a['label'],label_B=b['label'],time=x['time'],course=x['course'],reporter=x['reporter'],role=x['role'],dimension=x['dimension'],qualifiers=x['qualifiers'],reason_A=a['reason'],reason_B=b['reason'],mentions=', '.join(t['mention'] for t in x['evidence']),evidence=' | '.join(t['span'] for t in x['evidence'])))
csvout('paired_comparison',pair)
xw={x['original']:x['revised'] for x in cross if x['original']}
decision={}
for line,r in lines('decisions.txt'):
 u,d,c=line.split();decision[idn(u)]=(d,c,r)
queue=readcsv(root/'Audit_queue.csv')
assert len(queue)==len(decision)==53 and {q['Original_ID'] for q in queue}==decision.keys()
ad=[];before=[]
for q in queue:
 u=q['Original_ID'];p=q['Paragraph'];x=old.get(u);d,c,r=decision[u]
 if x:
  assert x['paragraph']==p
  i=xw[u];ev=rows[i]['evidence']
  before.append(dict(old_id=u,new_id=i,original=x['finding'],revised=rows[i]['finding'],old_A=x['HPO'],new_A=A[i]['code'],old_B=x['combined'],new_B=B[i]['code'],old_assertion=x['assertion'],new_assertion=rows[i]['assertion'],old_time=x['time'],new_course=rows[i]['course'],basis=r))
 else:
  i=' '.join(a for a,b in rows.items() if b['paragraph']==p)
  ev=[t for t in out if t['paragraph_id']==p]
 ad.append(dict(issue=u,paragraph=p,priority=q['Priority'],decision=d,category=c,adjudication=r,revised_ids=i,evidence=' | '.join(y['mention']+' '+y['span'] for y in ev),A_reason=A[i]['reason'] if x else 'See linked records',B_reason=B[i]['reason'] if x else 'See linked records',source_queue_row=queue.index(q)+2))
csvout('adjudication',ad);csvout('before_after',before)
checks={k:s for k,ids,s in lines('checks.txt')}
def resolve(i,txt):
 return ' | '.join(t+' '+K[i]['lookup'].get(t,'UNKNOWN')+(' eligible' if t in J[i]['data']['permitted_for_C2'] else ' reference only') for t in sorted(set(re.findall(r'\bT\d\d\b',txt))))
scores={(x['item'],x['model'],x['criterion']):x for x in readcsv(root.parent/'scores.csv') if x['item'] in J}
assert len(scores)==160
reviews=[];proposals=[]
for s in html.parse(str(root/'Annotation_review.html')).xpath('//section'):
 k=s.xpath('.//h2')[0].text_content()[:2];p=src[k]['paragraph_id']
 assert s.xpath('.//blockquote')[0].text_content().strip()==src[k]['text']
 for criterion,t in zip(['C1','C2','C3','C4','Flags'],s.xpath('.//table[@class="why"]'),strict=True):
  for cell,(m,a) in zip(t.xpath('.//td'),[('gpt','HPO'),('gpt','Extended'),('claude','HPO'),('claude','Extended')],strict=True):
   i=lookup[p,a];txt=cell.text_content();sc=scores.get((i,m,criterion),{})
   assert sc.get('rationale','') in txt,(i,m,criterion)
   reviews.append(dict(paragraph=p,item=i,arm=a,model=m,criterion=criterion,original_paragraph_score=sc.get('score'),original_evidence=txt,resolved=resolve(i,txt),review=checks[k]))
   if sc.get('revision'):
    key=m[0]+i[1:]+criterion[-1]
    actions=[(text,ids) for keys,text,ids in lines('proposals') if key in keys.split()]
    assert actions,key
    for text,ids in actions:
     links=[idn(v) for v in ids.split()]
     assert all(old.get(u,rows.get(u))['paragraph']==p for u in links)
     proposals.append(dict(item=i,arm=a,model=m,paragraph=p,criterion=criterion,proposal=sc['revision'],aliases=resolve(i,sc['revision']),decision=text,links=' '.join(links),basis=' | '.join(decision[u][2] if u in decision else rows[u]['qualifiers'] for u in links)))
assert len(reviews)==200
csvout('paragraph_judge_audit',reviews);csvout('proposal_decisions',proposals)
print('proposals',len(proposals),sum(bool(v['revision']) for v in scores.values()))
print('counts',[(len(t),sum(bool(v['code']) for v in t.values())) for t in [oa,ob,A,B]])
print('episodes',len({x['episode'] for x in rows.values()}),'mentions',len({t['mention'] for x in rows.values() for t in x['evidence']}))
print('old links',len({rows[i]['episode'] for i in xw.values()}))
print('decision',collections.Counter(x['decision'] for x in ad))

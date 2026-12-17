from first import *
import csv
def csvout(name,data):
 with open(name+'.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
V=Path('../comparative_case_annotation_v10')
pid={s['paragraph_id'] for s in src.values()}
def ix(n):
 u=[x for x in load(V/(n+'.json')) if x['paragraph'] in pid]
 assert len(u)==len(set(x['id'] for x in u))==43
 return {x['id']:x for x in u}
old=ix('paired_comparison');base=ix('shared_observations');oa=ix('hpo_only');ob=ix('hpo_plus_local')
assert old.keys()==base.keys()==oa.keys()==ob.keys()
for i,x in old.items():
 assert {q[i]['paragraph'] for q in [old,oa,ob,base]}=={x['paragraph']} and x['HPO']==oa[i]['code'] and x['combined']==ob[i]['code']
para=load(V/'source_paragraphs.json');proof=[]
for k,s in src.items():
 f=Path('../case_report_selection_20/case_mapping_pilot/SCZ20-'+k);j=load(str(f)+'_paragraphs.json');p=s['paragraph_id']
 assert j['sha256']==hashlib.sha256(f.with_suffix('.xml').read_bytes()).hexdigest() and [x['text'] for x in j['paragraphs'] if x['paragraph_id']==p]==[s['text']]==[para[p]['text']]
 assert str(j['pmid'])==s['citation']['pmid']
 proof.append(dict(paragraph=p,pmid=j['pmid'],xml_sha256=j['sha256'],section=s['section'],text=s['text'],url=s['citation']['url']))
csvout('source_verification',proof)
M={x['mention']:x for x in out};rows={};cross=[]
for line in Path('inventory').read_text().splitlines():
 if '|' not in line:k=line;continue
 spec,name,why=line.split('|');ids,ms,t,pol,action=spec.split()
 ids=['O'+a if a.isdigit() else a for a in ids.split('+')];i=ids[0]
 ev=[M[k+'.'+n.zfill(2)] for n in ms.split(',')];m=ev[0];p=m['paragraph_id']
 assert i not in rows
 role=dict(P='Positive phenomenon',N='Negative phenomenon',I='Conditional indicator candidate',R='Related finding',U='Unresolved interpretation',X='Negative dimension unspecified')[t]
 change={ '01':'During assessment or collateral history','02':'First admission','03':'Two-year presenting course' if i!='O046' else 'Apparent group remission after brief 2012 admission','04':'Early 2023','09':m['anchor'],'12':'Onset around 18 → commands at unspecified time → reported inpatient cessation','14':'Current episode','15':'Admission → symptom group unchanged at six months, individual persistence uncertain','19':m['anchor'],'20':'Illness history'}[k]
 rows[i]=dict(id=i,paragraph=p,patient=next(x['patient'] for x in base.values() if x['paragraph']==p),episode=m['episode'],finding=name,role=role,dimension='Negative' if t in 'NX' or k=='04' or i in ['O010','O011','F01','F02','O087','O088','O089','O090'] else 'Indeterminate' if i in ['O007','B15'] else 'Positive scope',assertion=pol,experiencer=m['experiencer'],reporter=m['reporter'],time=m['anchor'],course=change,qualifiers=why,evidence=ev,prior_ids=[u for u in ids if u in old])
 for u in ids:
  x=old.get(u,{})
  assert not x or x['paragraph']==p
  cross.append(dict(paragraph=p,original=x.get('id',''),revised=i,action=action,previous=x.get('finding'),finding=name,mentions=ms,reason=why))
assert sorted(x['original'] for x in cross if x['original'])==sorted(old)
Path("corrected_shared_observations.json").write_text(json.dumps(list(rows.values()),ensure_ascii=False,indent=2))
csvout('observation_crosswalk',cross)
print(len(rows),len(set(x['episode'] for x in rows.values())))

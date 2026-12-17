from pathlib import Path
import csv,json,statistics as st,collections,sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[2]/'llm_judge_pilot'))
import abc10 as a,judge as j
j.verify_frozen(root)
m=['gpt','claude']
key={x['item_id']:x for x in j.jsonl(root/'private_key_DO_NOT_SEND.jsonl')}
scores={}; stats=collections.defaultdict(list);par={};rows=[];docs={'A':[],'B':[],'C':[]}
for p in j.jsonl(root/'judge_inputs.jsonl'):
 i=p['item_id'];x=key[i];t=x['task'];g=x.get('arm',x.get('stratum','definition'));pid=x['target']
 if t=='C':par.setdefault(pid,{})[g]=i
 for model in m:
  d=root/'runs'/model
  v=a.validated(model,p)
  assert v==a.parse(j.load(d/(i+'.raw.json')),model,p)
  assert j.digest(j.load(d/(i+'.request.json')))==j.digest(a.request(model,p))
  scores[model,i]=v
  for z in v['assessments']:
   k=z['criterion'];s=z['score'];assert z['status']=='assessed'
   stats[model,g,k].append(s)
   rows.append([t,pid,g,i,model,k,s,z['rationale'],z['suggested_revision'],v.get('unsupported_inference'),v.get('redundant_annotation'),p['data']['passages'][0]['text'] if t=='C' else x['label']])
assert len(rows)==280
for f in ('summary','agreement'):
 for r in csv.DictReader(open(root/(f+'.csv'),encoding='utf-8-sig')):
  k=r['criterion'];g=r['group']
  if g=='Paired delta':continue
  if f=='summary':assert abs(st.mean(stats[r['model'],g,k])-float(r['mean']))<1e-8
  else:
   pairs=list(zip(stats['gpt',g,k],stats['claude',g,k]))
   assert abs(float(r['linear_weighted_kappa'])-j.linear_kappa(pairs))<1e-8
   assert abs(float(r['exact_agreement'])-st.mean(x==y for x,y in pairs))<1e-8
with (root/'review_evidence.csv').open('w',encoding='utf-8-sig',newline='') as file:
 w=csv.writer(file);w.writerow('task target group item model criterion score rationale revision unsupported redundant source_or_label'.split());w.writerows(sorted(rows))
def vec(model,i):return [z['score'] for z in sorted(scores[model,i]['assessments'],key=lambda z:z['criterion'])]
def fmt(v):return ' · '.join(map(str,v))
lines=['# ABC10 逐项复核','每组数字按 A1–A3、B1–B3 或 C1–C4 排列，分值 1–5。原始理由与修改建议见 review_evidence.csv。']
for t in 'AB':
 lines+=['','## '+t,'','|项目|分组|GPT|Claude|','|---|---|---|---|']
 for i,x in sorted(key.items(),key=lambda z:z[1]['target']):
  if x['task']==t:lines.append('|'+x['label']+'|'+x.get('stratum','definition')+'|'+'|'.join(fmt(vec(model,i)) for model in m)+'|')
lines+=['','## C 配对结果','顺序为证据支持、特异性、语境、信息保留。左边是 HPO，右边是 HPO + Local。星号表示提交编码相同，允许使用的候选范围仍有差别。','','|段落|GPT|Claude|','|---|---|---|']
for pid,d in sorted(par.items()):
 lines.append('|'+pid+(' ★' if key[d['HPO']]['same_codes'] else '')+'|'+'|'.join(' → '.join(fmt(vec(model,d[g])) for g in ['HPO','Extended']) for model in m)+'|')
for model in m:
 for c in range(4):
  deltas={pid:vec(model,d['Extended'])[c]-vec(model,d['HPO'])[c] for pid,d in sorted(par.items())}
  print(model,c+1,[(k[6:8],v) for k,v in deltas.items() if v],st.mean(v for k,v in deltas.items() if not key[par[k]['HPO']]['same_codes']))
for pid,d in sorted(par.items()):
 lines+=['','### '+pid,'',next(r[-1] for r in rows if r[1]==pid),'']
 for model in m:
  for g in ['HPO','Extended']:
   z=scores[model,d[g]]
   lines+=['**'+model+' / '+g+'**','']+['- '+x['criterion']+' ('+str(x['score'])+') '+x['rationale'] for x in z['assessments']]+['']
(root/'review_zh.md').write_text('\n'.join(lines))

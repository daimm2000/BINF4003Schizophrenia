from pathlib import Path
import json,hashlib
root=Path('../llm_judge_comparative_annotation_v10/ABC10/annotation_review')
def load(p):return json.loads(Path(p).read_text())
def save(p,x):
 s=json.dumps(x,ensure_ascii=False,indent=2)+'\n';p=Path(p)
 if p.exists():assert p.read_text()==s,p
 else:p.write_text(s)
src={x['paragraph_id'][6:8]:x for x in load(root/'Source_only.json')}
out=[]
for line in Path('evidence.txt').read_text().splitlines():
 if '|' not in line:k,time=line.split(' ',1);n=0 if not out or out[-1]['paragraph_id']!=src[k]['paragraph_id'] else n;continue
 spec,span,note=line.split('|');e,t,r=spec.split();n+=1
 text=src[k]['text'];i=text.index(span);assert text.count(span)==1
 out.append(dict(mention=f'{k}.{n:02}',paragraph_id=src[k]['paragraph_id'],episode=k+e,start=i,end=i+len(span),span=span,reporter=dict(A='Case author',P='Patient via narrative',E='Clinical observation',F='Collateral history',S='Examiner inference',D='Patient denial',Z='Clinician or author',R='Prior records')[r],experiencer='Index patient',assertion='denied' if r=='D' else 'absent or excluded' if r=='Z' else 'possible' if r in 'SR' else 'reported',certainty='qualified' if r in 'SR' else 'as stated only',anchor=time,role=dict(P='Positive phenomenon',N='Negative phenomenon',I='Conditional indicator candidate',R='Related finding',X='Unspecified dimension',C='Context only',O='Out of scope',U='Unresolved')[t],course_qualifiers_and_scope=note))
assert len(src)==10
save('source_first_pass.json',out)
print(len(out),len(set(x['episode'] for x in out)))

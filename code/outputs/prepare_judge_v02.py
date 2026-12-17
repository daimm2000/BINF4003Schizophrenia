import json, hashlib
from pathlib import Path
from collections import Counter
import openpyxl

root=Path(__file__).resolve().parent
src=Path('/path/to/home/Documents/Codex/2026-11-03/co-de/outputs/hpo_schizophrenia/Schizophrenia_Atomic_Concept_HPO_Crosswalk.xlsx')
w=openpyxl.load_workbook(src,data_only=True)
rows=list(w['Concept crosswalk'].values)[7:]
h={r[0]:r for r in list(w['HPO matches'].values)[7:]}
e={}
for r in list(w['Source evidence'].values)[7:]: e.setdefault(r[1],[]).append(r)
judgments={int(p[0]):p[1:] for line in (root/'judge_v02_review.tsv').read_text().splitlines() if (p:=line.split('\t'))}
assert len(rows)==len(judgments)==201 and set(judgments)==set(range(1,202))
cats=['Direct','Close','Broader','Narrower','Related','Insufficient evidence','Unresolved','Not applicable']
mapping=dict(zip(['Direct candidate','Close; boundary review','HPO broader candidate','HPO narrower candidate','Related only','Insufficient HPO definition','No adequate match identified','Not a symptom-class mapping'],cats))
records=[]
for i,r in enumerate(rows,1):
    j,reason=judgments[i]; old=mapping[r[5]]; native=h.get(r[0])
    evidence=e.get(r[0],[])
    records.append([r[0],r[1],r[6],r[7],old,j,int(old==j),reason,(i-1)//40+1,
        'Missing HPO definition' if native and not native[5] else ('No candidate supplied' if not r[6] else 'Source inventory paraphrase; no full clinical definition'),
        native[5] if native else None,native[6] if native else None,native[7] if native else None,
        '\n'.join(x[3]+': '+x[5]+'; '+x[7] for x in evidence),
        '\n'.join(sorted({x[9] for x in evidence if x[9]})),
        'Same model conversational review; not blinded; clinician adjudication pending'])
counts1=Counter(x[4] for x in records); counts2=Counter(x[5] for x in records)
po=sum(x[6] for x in records)/201; pe=sum(counts1[c]*counts2[c] for c in cats)/201**2
metrics={'n':201,'agreement_n':sum(x[6] for x in records),'agreement':po,'expected_agreement':pe,'kappa':(po-pe)/(1-pe),'baseline':dict(counts1),'judge':dict(counts2),'original_sha256':hashlib.sha256(src.read_bytes()).hexdigest()}
out={'source':str(src),'records':records,'categories':cats,'metrics':metrics,'original_sheets':{s.title:[list(r) for r in s.values] for s in w}}
(root/'judge_v02_data.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(metrics,indent=2))

"""Calibrated run, complete pairs only for the exploratory C composite."""
import csv
import statistics
import sys
import abc20
from prepare_abc20 import calibrated_out as folder, build

weights={'C1':0.30,'C2':0.30,'C3':0.20,'C4':0.20}

def weighted():
    rows={}
    with (folder/'paired_C.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['delta']:
                rows.setdefault((r['model'],r['paragraph']),{})[r['criterion']]=r
    results=[]
    for (model,pid),group in rows.items():
        if group.keys()!=weights.keys():
            continue
        entry=dict(model=model,paragraph=pid)
        for arm in ['HPO','Extended','delta']:
            entry[arm]=round(sum(float(group[k][arm])*w for k,w in weights.items()),4)
        results.append(entry)
    abc20.table(folder/'weighted_C.csv',results)
    for model in abc20.models:
        chosen=[x for x in results if x['model']==model]
        if chosen:
            print(model,len(chosen),{arm:statistics.mean(x[arm] for x in chosen) for arm in ['HPO','Extended','delta']})

if __name__=='__main__':
    abc20.out=folder
    if sys.argv[1:]==['prepare']:
        build(folder)
    else:
        abc20.main()
        if sys.argv[1]=='summary':
            weighted()

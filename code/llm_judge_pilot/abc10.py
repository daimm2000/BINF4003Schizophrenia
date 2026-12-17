"""Offline by default. Use the existing provider transports and validators."""
import argparse, collections, csv, json, os, statistics as st, sys, urllib.request
from datetime import datetime,timezone
import judge as j, claude_judge as cl
from prepare_abc10 import out
models={'gpt':'gpt-6.2-sol','claude':'claude-sonnet-5-5'}
flags=('unsupported_inference','redundant_annotation')
def write(path,obj):
    tmp=path.with_suffix('.tmp')
    j.dump(tmp,obj);tmp.replace(path)
def request(provider,p):
    fn=j.request_body if provider=='gpt' else cl.request_body
    b=fn(p,(out/'instructions.txt').read_text(),models[provider],6000,'medium')
    schema=b['text' if provider=='gpt' else 'output_config']['format']['schema']
    if p['task']=='C':
        for f in flags:
            schema['properties'][f]={'type':'string','enum':['yes','no','uncertain']}
            schema['required'].append(f)
    return b
def check(v,p):
    core=dict(v)
    if p['task']=='C':
        for f in flags:
            if core.pop(f,None) not in ('yes','no','uncertain'):raise ValueError('Missing flag '+f)
    j.validate_judgment(core,p)
    return v
def parse(raw,provider,p):
    if provider=='gpt':
        if raw.get('status')!='completed':raise ValueError('Incomplete response')
        groups=[z for x in raw['output'] for z in x.get('content',[])]
        if any(x['type']=='refusal' for x in groups):raise ValueError('Refusal')
        v=json.loads(''.join(z['text'] for z in groups if z['type']=='output_text'))
    else:
        if raw.get('stop_reason')!='end_turn' or raw.get('role')!='assistant':raise ValueError('Incomplete response')
        v=json.loads(''.join(z['text'] for z in raw['content'] if z['type']=='text'))
        v['assessments']=[dict(criterion=k,**a) for k,a in v['assessments'].items()]
    return check(v,p)
def access(provider):
    model=models[provider]
    if provider=='claude':
        key=cl.load_key()
        meta,_=cl.transport(cl.MODELS_ENDPOINT+model,key)
    else:
        key=os.getenv('OPENAI_API_KEY')
        if not key:raise ValueError('Set OPENAI_API_KEY in this terminal.')
        req=urllib.request.Request('https://api.openai.com/v1/models/'+model,headers={'Authorization':'Bearer '+key})
        with urllib.request.urlopen(req,context=j.tls_context()[0],timeout=30) as response:meta=json.load(response)
    if not meta.get('id'):raise ValueError('Model access unconfirmed')
    print('Model access:',meta['id'])
    return key
def validated(provider,p):
    path=out/'runs'/provider/(p['item_id']+'.result.json')
    if not path.exists():return None
    result=j.load(path)
    if result['request_sha256']!=j.digest(request(provider,p)) or result['packet_sha256']!=p['packet_sha256']:raise ValueError('Result configuration mismatch')
    return check(result['judgment'],p)
def table(path,rows):
    if not rows:return
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def summary(packets):
    key={x['item_id']:x for x in j.jsonl(out/'private_key_DO_NOT_SEND.jsonl')}
    rows=[];pairs=[];stats=[];inter=[];flagrows=[];done={}
    for provider in models:
        dest=out/'runs'/provider
        if not dest.exists():continue
        scores={};groups=collections.defaultdict(list);done[provider]=scores
        for p in packets:
            uid=p['item_id'];m=key[uid];g=m.get('stratum',m.get('arm','definition'))
            v=validated(provider,p)
            for k in p['criteria']:
                a=next(x for x in v['assessments'] if x['criterion']==k) if v else {}
                s=a.get('score');scores[uid,k]=s;groups[g,k].append(s)
                rows.append(dict(model=provider,item=uid,group=g,target=m['target'],label=m.get('label',''),criterion=k,status=a.get('status','missing'),score=s,rationale=a.get('rationale',''),revision=a.get('suggested_revision',''),references=' '.join(a.get('reference_ids',[]))))
            if p['task']=='C' and v:
                flagrows.append(dict(model=provider,arm=g,paragraph=m['target'],**{f:v[f] for f in flags},issues=' | '.join(v['critical_issues'])))
        for (g,k),allvals in sorted(groups.items()):
            vs=[x for x in allvals if x!=None]
            stats.append(dict(model=provider,group=g,criterion=k,expected=len(allvals),n=len(vs),mean=st.mean(vs) if vs else None,sd=st.stdev(vs) if len(vs)>1 else None,median=st.median(vs) if vs else None,counts_1_to_5=str([vs.count(s) for s in range(1,6)])))
        for pid in sorted({m['target'] for m in key.values() if m['task']=='C'}):
            ids={m['arm']:i for i,m in key.items() if m['target']==pid}
            for k in ['C1','C2','C3','C4']:
                a,b=[scores[ids[g],k] for g in ('HPO','Extended')]
                pairs.append(dict(model=provider,paragraph=pid,criterion=k,same_codes=key[ids['HPO']]['same_codes'],HPO=a,Extended=b,delta=b-a if None not in (a,b) else None))
        for k in ['C1','C2','C3','C4']:
            vs=[x['delta'] for x in pairs if x['model']==provider and x['criterion']==k and x['delta']!=None]
            stats.append(dict(model=provider,group='Paired delta',criterion=k,expected=10,n=len(vs),mean=st.mean(vs) if vs else None,sd=st.stdev(vs) if len(vs)>1 else None,median=st.median(vs) if vs else None,counts_1_to_5=''))
    if len(done)==2:
        for g,k in sorted(groups):
            matched=[(a,done['claude'][i,c]) for (i,c),a in done['gpt'].items() if c==k and key[i].get('arm',key[i].get('stratum','definition'))==g and None not in (a,done['claude'][i,c])]
            inter.append(dict(group=g,criterion=k,n=len(matched),linear_weighted_kappa=j.linear_kappa(matched),exact_agreement=st.mean(a==b for a,b in matched) if matched else None))
    for name,rr in [('scores',rows),('paired_C',pairs),('summary',stats),('agreement',inter),('flags',flagrows)]:table(out/(name+'.csv'),rr)
    if stats:
        lines=['# ABC10 results','', '|Model|Group|Criterion|Assessed / planned|Mean|','|---|---|---|---:|---:|']
        for r in stats:
            avg='—' if r['mean']==None else '%.2f'%r['mean']
            lines.append('|{model}|{group}|{criterion}|{n}/{expected}|'.format(**r)+avg+'|')
        (out/'results.md').write_text('\n'.join(lines)+'\n')
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('provider',choices=['gpt','claude','summary'])
    ap.add_argument('selection',nargs='?',default='all',choices=['all','A','B','C'])
    ap.add_argument('--execute',action='store_true');ap.add_argument('--check-access',action='store_true')
    args=ap.parse_args();m=j.verify_frozen(out);allp=j.jsonl(out/'judge_inputs.jsonl')
    if args.provider=='summary':return summary(allp)
    provider=args.provider
    packets=[p for p in allp if args.selection in ('all',p['task'])]
    todo=[(p,request(provider,p)) for p in packets if validated(provider,p) is None]
    print(models[provider],'medium',dict(collections.Counter(p['task'] for p in packets)),len(todo),'pending',flush=True)
    if args.check_access:access(provider);return
    if not args.execute:print('Offline preview. No credentials or network used.');return
    if not todo:return summary(allp)
    key=access(provider)
    dest=out/'runs'/provider;dest.mkdir(exist_ok=True,parents=True)
    config=dict(model=models[provider],effort='medium',max_tokens=6000,manifest=j.digest(m),requests=j.digest([request(provider,p) for p in allp]))
    configfile=dest/'run_config.json'
    if configfile.exists() and j.load(configfile)!=config:raise ValueError('Changed configuration')
    write(configfile,config)
    try:
        for p,b in todo:
            uid=p['item_id'];prefix=dest/uid
            write(prefix.with_suffix('.request.json'),b)
            rawpath=prefix.with_suffix('.raw.json')
            if rawpath.exists():rawpath.rename(dest/(uid+'.'+str(rawpath.stat().st_mtime_ns)+'.raw.json'))
            print('Request',uid,p['task'],flush=True)
            raw,rid=j.post_response(b,key) if provider=='gpt' else cl.transport(cl.ENDPOINT,key,b)
            write(rawpath,raw)
            v=parse(raw,provider,p)
            write(prefix.with_suffix('.result.json'),dict(request_id=rid,packet_sha256=p['packet_sha256'],request_sha256=j.digest(b),returned_model=raw.get('model'),usage=raw.get('usage'),utc=datetime.now(timezone.utc).isoformat(),judgment=v))
            print(uid,'validated',flush=True)
    finally:summary(allp)
if __name__=='__main__':
    try:main()
    except Exception as e:
        print('Stopped:',type(e).__name__,str(e) if isinstance(e,(ValueError,RuntimeError,urllib.error.HTTPError)) else 'Check connection or result format.',file=sys.stderr);sys.exit(1)

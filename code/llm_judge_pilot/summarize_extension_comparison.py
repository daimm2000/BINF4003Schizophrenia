#!/usr/bin/env python3
"""Describe the new paired C results; never substitute earlier local-only scores."""
import argparse, collections, json, statistics
from pathlib import Path
import judge
from prepare_extension_comparison import OUT

def summarize(out, run_name):
    judge.verify_frozen(out)
    packets={p['item_id']:p for p in judge.jsonl(out/'judge_inputs.jsonl')}
    keys={p['item_id']:p for p in judge.jsonl(out/'private_key_DO_NOT_SEND.jsonl')}
    audit={a['paired_unit']:a for a in judge.load(out/'construction_audit_PRIVATE.json')}
    dest=out/'runs'/run_name
    if not dest.exists():raise ValueError('No new run exists. Old local-only scores cannot be used here.')
    values={};rows=[];completed=set()
    for f in sorted(dest.glob('*.result.json')):
        r=judge.load(f);p=packets[r['item_id']]
        if p['packet_sha256']!=r['packet_sha256']:raise ValueError('Stale result')
        judge.validate_judgment(r['judgment'],p);meta=keys[p['item_id']];completed.add(p['item_id'])
        for a in r['judgment']['assessments']:
            rows.append({'item_id':p['item_id'],'paired_unit':meta['paired_unit'],'condition':meta['condition'],**a})
            values[(meta['paired_unit'],meta['condition'],a['criterion'])]=a
    summaries=[];pair_rows=[]
    for criterion in ['C1','C2','C3','C4']:
        arms={}
        for arm in ['hpo_only','hpo_plus_extension']:
            scores=[r['score'] for r in rows if r['criterion']==criterion and r['condition']==arm and r['status']=='assessed']
            arms[arm]={'n':len(scores),'mean':statistics.mean(scores) if scores else None,'median':statistics.median(scores) if scores else None}
        diffs=[];changed=[];unchanged=[]
        for unit in sorted(audit):
            a=values.get((unit,'hpo_only',criterion));b=values.get((unit,'hpo_plus_extension',criterion))
            if not a or not b or a['status']!='assessed' or b['status']!='assessed':continue
            delta=b['score']-a['score'];diffs.append(delta)
            addition=audit[unit]['extended_annotations']>audit[unit]['baseline_annotations']
            (changed if addition else unchanged).append(delta)
            pair_rows.append({'paired_unit':unit,'criterion':criterion,'hpo_only':a['score'],'hpo_plus_extension':b['score'],'delta':delta,'has_local_additions':addition})
        summaries.append({'criterion':criterion,'conditions':arms,'numeric_pairs':len(diffs),
            'mean_paired_delta':statistics.mean(diffs) if diffs else None,
            'median_paired_delta':statistics.median(diffs) if diffs else None,
            'wins':sum(d>0 for d in diffs),'ties':sum(d==0 for d in diffs),'losses':sum(d<0 for d in diffs),
            'addition_pair_n':len(changed),'addition_pair_mean_delta':statistics.mean(changed) if changed else None,
            'identical_pair_n':len(unchanged),'identical_pair_mean_delta':statistics.mean(unchanged) if unchanged else None})
    report={'run_name':run_name,'completed_inputs':len(completed),'expected_inputs':len(packets),'missing_inputs':sorted(set(packets)-completed),
        'interpretation':'Descriptive paired candidate annotation scores on 10 selected paragraphs. Four pairs have identical submissions and help reveal judge variability; six have additions. Not clinical accuracy, full 20-report validation or an isolated hierarchy effect.',
        'criterion_summary':summaries,'paired_scores':pair_rows}
    judge.dump(dest/'extension_comparison.json',report);judge.write_jsonl(dest/'extension_scores.jsonl',rows)
    def fmt(x):return 'n/a' if x is None else f'{x:.2f}'
    lines=['# HPO-only versus HPO plus extension','',f"Completed inputs: {len(completed)}/{len(packets)}.",'',report['interpretation'],'',
        '| Criterion | HPO-only mean (n) | Extended mean (n) | Paired delta (n) | Win / tie / loss |','|---|---:|---:|---:|---:|']
    for r in summaries:
        a,b=r['conditions']['hpo_only'],r['conditions']['hpo_plus_extension']
        lines.append(f"| {r['criterion']} | {fmt(a['mean'])} ({a['n']}) | {fmt(b['mean'])} ({b['n']}) | {fmt(r['mean_paired_delta'])} ({r['numeric_pairs']}) | {r['wins']} / {r['ties']} / {r['losses']} |")
    lines+=['','## Pairs with additions versus identical submissions','','| Criterion | Addition-pair mean delta (n) | Identical-pair mean delta (n) |','|---|---:|---:|']
    for r in summaries:lines.append(f"| {r['criterion']} | {fmt(r['addition_pair_mean_delta'])} ({r['addition_pair_n']}) | {fmt(r['identical_pair_mean_delta'])} ({r['identical_pair_n']}) |")
    (dest/'extension_comparison.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'completed_inputs':len(completed),'report':str(dest/'extension_comparison.md')},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=OUT);p.add_argument('--run-name',required=True);a=p.parse_args();summarize(a.out,a.run_name)

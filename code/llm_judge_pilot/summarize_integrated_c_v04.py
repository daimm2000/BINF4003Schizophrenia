#!/usr/bin/env python3
"""Summarize only fresh v0.4 integrated C results; report missing pairs explicitly."""
import argparse,statistics
from pathlib import Path
import judge
DEFAULT=judge.ROOT/'outputs/llm_judge_integrated_C_v04'
def summarize(out,run):
 judge.verify_frozen(out)
 packets={p['item_id']:p for p in judge.jsonl(out/'judge_inputs.jsonl')};keys={k['item_id']:k for k in judge.jsonl(out/'private_key_DO_NOT_SEND.jsonl')};audit={a['paired_unit']:a for a in judge.load(out/'construction_audit_PRIVATE.json')}
 dest=out/'runs'/run
 if not dest.exists():raise ValueError('No fresh results exist for this run.')
 completed=set();values={};rows=[]
 for f in sorted(dest.glob('*.result.json')):
  r=judge.load(f);p=packets[r['item_id']]
  if r['packet_sha256']!=p['packet_sha256']:raise ValueError('Stale input/result mismatch')
  judge.validate_judgment(r['judgment'],p);completed.add(p['item_id']);k=keys[p['item_id']]
  for score in r['judgment']['assessments']:
   row={'item_id':p['item_id'],'paired_unit':k['paired_unit'],'condition':k['condition'],**score};rows.append(row);values[(k['paired_unit'],k['condition'],score['criterion'])]=score
 mean=lambda xs:statistics.mean(xs) if xs else None
 median=lambda xs:statistics.median(xs) if xs else None
 summary=[];paired=[]
 for criterion in ['C1','C2','C3','C4']:
  arms={}
  for condition in ['hpo_only','hpo_plus_extension']:
   scores=[x['score'] for x in rows if x['criterion']==criterion and x['condition']==condition and x['status']=='assessed'];arms[condition]={'n':len(scores),'mean':mean(scores),'median':median(scores)}
  changes=[];same=[];diffs=[]
  for unit,a in audit.items():
   left=values.get((unit,'hpo_only',criterion));right=values.get((unit,'hpo_plus_extension',criterion))
   if not left or not right or left['status']!='assessed' or right['status']!='assessed':continue
   delta=right['score']-left['score'];diffs.append(delta);(changes if a['has_representation_changes'] else same).append(delta)
   paired.append({'paired_unit':unit,'criterion':criterion,'hpo_only':left['score'],'hpo_plus_extension':right['score'],'delta':delta,'has_representation_changes':a['has_representation_changes']})
  summary.append({'criterion':criterion,'conditions':arms,'numeric_pairs':len(diffs),'mean_paired_delta':mean(diffs),'median_paired_delta':median(diffs),'wins':sum(x>0 for x in diffs),'ties':sum(x==0 for x in diffs),'losses':sum(x<0 for x in diffs),'changed_annotation_pair_n':len(changes),'changed_annotation_pair_mean_delta':mean(changes),'same_annotation_pair_n':len(same),'same_annotation_pair_mean_delta':mean(same)})
 report={'protocol_version':'0.4-source-reviewed-integrated-C','run_name':run,'completed_inputs':len(completed),'expected_inputs':len(packets),'missing_inputs':sorted(packets.keys()-completed),'interpretation':'Development-set re-evaluation after source review and prior judge feedback. Same 54 observations in both arms; a single primary code or explicit uncoded status. Three pairs have changed selected codes. All pairs have different permitted candidate sets, so same-annotation pairs are not identical full-input repeatability controls. Not independent clinical validation or automatic-mapping accuracy.','criterion_summary':summary,'paired_scores':paired}
 judge.dump(dest/'integrated_comparison.json',report);judge.write_jsonl(dest/'integrated_scores.jsonl',rows)
 fmt=lambda x:'n/a' if x is None else f'{x:.2f}'
 lines=['# Integrated C v0.4 comparison','',f'Completed inputs: {len(completed)}/{len(packets)}.','',report['interpretation'],'','| Criterion | HPO-only mean (n) | HPO+extension mean (n) | Paired delta (n) | Higher / tie / lower |','|---|---:|---:|---:|---:|']
 for x in summary:
  a=x['conditions']['hpo_only'];b=x['conditions']['hpo_plus_extension'];lines.append(f"| {x['criterion']} | {fmt(a['mean'])} ({a['n']}) | {fmt(b['mean'])} ({b['n']}) | {fmt(x['mean_paired_delta'])} ({x['numeric_pairs']}) | {x['wins']} / {x['ties']} / {x['losses']} |")
 lines+=['','## Changed versus unchanged submitted codes','','| Criterion | Changed-code pair delta (n) | Same-code pair delta (n) |','|---|---:|---:|']
 for x in summary:lines.append(f"| {x['criterion']} | {fmt(x['changed_annotation_pair_mean_delta'])} ({x['changed_annotation_pair_n']}) | {fmt(x['same_annotation_pair_mean_delta'])} ({x['same_annotation_pair_n']}) |")
 (dest/'integrated_comparison.md').write_text('\n'.join(lines)+'\n');print(f'Results: {dest / "integrated_comparison.md"} ({len(completed)}/{len(packets)} inputs)')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=DEFAULT);p.add_argument('--run-name',required=True);args=p.parse_args();summarize(args.out,args.run_name)

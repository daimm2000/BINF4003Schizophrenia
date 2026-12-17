#!/usr/bin/env python3
"""Summarize fresh taxonomy-v0.5.1 A/B/C judgments and paired C without score imputation."""
import argparse,collections,statistics
from pathlib import Path
import judge
OUT=judge.ROOT/'outputs/llm_judge_taxonomy_v05'
def mean(xs):return statistics.mean(xs) if xs else None
def fmt(v):return 'n/a' if v is None else f'{v:.2f}'
def load_run(out,run):
 judge.verify_frozen(out);pack={p['item_id']:p for p in judge.jsonl(out/'judge_inputs.jsonl')};keys={k['item_id']:k for k in judge.jsonl(out/'private_key_DO_NOT_SEND.jsonl')};dest=out/'runs'/run;results={}
 if not dest.exists():raise ValueError('No run directory exists.')
 for f in sorted(dest.glob('*.result.json')):
  r=judge.load(f);p=pack[r['item_id']]
  if r['packet_sha256']!=p['packet_sha256']:raise ValueError('Stale result: '+r['item_id'])
  judge.validate_judgment(r['judgment'],p);results[r['item_id']]=r
 return pack,keys,results,dest

def summarize(out,run):
 pack,keys,results,dest=load_run(out,run);rows=[]
 for ident,r in results.items():
  for a in r['judgment']['assessments']:rows.append({'item_id':ident,'task':pack[ident]['task'],**a})
 tasks={t:{'expected_inputs':sum(p['task']==t for p in pack.values()),'completed_inputs':sum(pack[i]['task']==t for i in results)} for t in 'ABC'};criteria={}
 for criterion in ['A1','A2','A3','B1','B2','B3','C1','C2','C3','C4']:
  current=[r for r in rows if r['criterion']==criterion];scores=[r['score'] for r in current if r['status']=='assessed'];criteria[criterion]={'n':len(scores),'mean':mean(scores),'median':statistics.median(scores) if scores else None,'statuses':dict(collections.Counter(r['status'] for r in current))}
 report={'run_name':run,'taxonomy_version':'0.5.1','completed_inputs':len(results),'expected_inputs':len(pack),'missing_inputs':sorted(pack.keys()-results.keys()),'task_counts':tasks,'criterion_summary':criteria,'limits':'Selected exposed development material; scores are model judgments, not clinical accuracy or independent validation. A includes candidate coding guidance; B adds three revised placements; C preserves reviewed case choices while changing the definition catalog.'};judge.dump(dest/'judge_summary.json',report);judge.write_jsonl(dest/'criterion_scores.jsonl',rows)
 lines=['# Taxonomy v0.5.1 judge summary','',f'Completed: {len(results)}/{len(pack)} inputs.','', '| Task | Completed | Expected |','|---|---:|---:|']
 for task,count in tasks.items():lines.append(f"| {task} | {count['completed_inputs']} | {count['expected_inputs']} |")
 lines+=['','| Criterion | Mean | Numeric n | Non-numeric statuses |','|---|---:|---:|---|']
 for c,v in criteria.items():lines.append(f"| {c} | {fmt(v['mean'])} | {v['n']} | { {k:n for k,n in v['statuses'].items() if k!='assessed'} } |")
 lines+=['',report['limits'],'','Missing or nonapplicable scores are never zero. Completed tasks can be reviewed separately from tasks that have not been run.']
 # Split the B sample using the private key only after evaluation.
 b_groups={}
 for label,decisions in [('retained',{'Retain candidate'}),('challenge',{'Reject'})]:
  bucket={}
  for criterion in ['B1','B2','B3']:
   scores=[r['score'] for r in rows if r['criterion']==criterion and r['status']=='assessed' and keys[r['item_id']]['prior_decision'] in decisions];bucket[criterion]={'n':len(scores),'mean':mean(scores)}
  b_groups[label]=bucket
 report['relation_groups']=b_groups;judge.dump(dest/'judge_summary.json',report)
 lines+=['','## B: retained versus challenge candidates','','| Group | Criterion | Mean | Numeric n |','|---|---|---:|---:|']
 for label,group in b_groups.items():
  for criterion,v in group.items():lines.append(f"| {label} | {criterion} | {fmt(v['mean'])} | {v['n']} |")
 (dest/'judge_summary.md').write_text('\n'.join(lines)+'\n')
 cpack={i:p for i,p in pack.items() if p['task']=='C'};audit={a['paired_unit']:a for a in judge.load(out/'construction_audit_PRIVATE.json')};values={};cs=[];pairs=[]
 for r in rows:
  if r['task']=='C':k=keys[r['item_id']];values[(k['paired_unit'],k['condition'],r['criterion'])]=r
 for criterion in ['C1','C2','C3','C4']:
  arms={};diffs=[];changed=[];same=[]
  for arm in ['hpo_only','hpo_plus_extension']:
   scores=[r['score'] for r in rows if r['task']=='C' and r['criterion']==criterion and keys[r['item_id']]['condition']==arm and r['status']=='assessed'];arms[arm]={'n':len(scores),'mean':mean(scores)}
  for unit,a in audit.items():
   left=values.get((unit,'hpo_only',criterion));right=values.get((unit,'hpo_plus_extension',criterion))
   if not left or not right or left['status']!='assessed' or right['status']!='assessed':continue
   delta=right['score']-left['score'];diffs.append(delta);(changed if a['has_representation_changes'] else same).append(delta);pairs.append({'paired_unit':unit,'criterion':criterion,'hpo_only':left['score'],'hpo_plus_extension':right['score'],'delta':delta,'has_representation_changes':a['has_representation_changes']})
  cs.append({'criterion':criterion,'conditions':arms,'numeric_pairs':len(diffs),'mean_paired_delta':mean(diffs),'median_paired_delta':statistics.median(diffs) if diffs else None,'wins':sum(x>0 for x in diffs),'ties':sum(x==0 for x in diffs),'losses':sum(x<0 for x in diffs),'changed_annotation_pairs':{'n':len(changed),'mean_delta':mean(changed)},'same_annotation_pairs':{'n':len(same),'mean_delta':mean(same)}})
 case={'taxonomy_version':'0.5.1','run_name':run,'completed_inputs':sum(i in results for i in cpack),'expected_inputs':len(cpack),'missing_inputs':sorted(cpack.keys()-results.keys()),'criterion_summary':cs,'paired_scores':pairs,'limits':'Same annotations are not identical-input controls because eligibility sets differ. Preserved candidate mappings are reviewed claims, not previously accepted correct mappings. No new 20-report coverage rate is inferred.'};judge.dump(dest/'case_comparison.json',case)
 lines=['# C: HPO-only versus HPO plus extension','',f"Completed C inputs: {case['completed_inputs']}/{case['expected_inputs']}.",'','| Criterion | HPO mean (n) | HPO+extension mean (n) | Paired delta (n) | Higher/tie/lower |','|---|---:|---:|---:|---:|']
 for c in cs:
  a,b=c['conditions']['hpo_only'],c['conditions']['hpo_plus_extension'];lines.append(f"| {c['criterion']} | {fmt(a['mean'])} ({a['n']}) | {fmt(b['mean'])} ({b['n']}) | {fmt(c['mean_paired_delta'])} ({c['numeric_pairs']}) | {c['wins']}/{c['ties']}/{c['losses']} |")
 lines+=['',case['limits']];(dest/'case_comparison.md').write_text('\n'.join(lines)+'\n')
 print(f"Saved {dest/'judge_summary.md'}; A/B/C={tasks['A']['completed_inputs']}/{tasks['B']['completed_inputs']}/{tasks['C']['completed_inputs']}")

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=OUT);p.add_argument('--run-name',required=True);args=p.parse_args();summarize(args.out,args.run_name)

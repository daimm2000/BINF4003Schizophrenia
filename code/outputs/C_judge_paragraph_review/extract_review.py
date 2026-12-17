from pathlib import Path
import json
root=Path('outputs/llm_judge_extension_v03');out=Path('outputs/C_judge_paragraph_review')
keys=[json.loads(x) for x in (root/'private_key_DO_NOT_SEND.jsonl').read_text().splitlines()];inputs={x['item_id']:x for x in map(json.loads,(root/'judge_inputs.jsonl').read_text().splitlines())}
groups={}
for k in keys:groups.setdefault(k['paired_unit'],{})[k['condition']]=k
runs={'GPT':'sol_medium_C_extension01','Claude':'sonnet55_medium_C_extension01'}
allrows=[]
for unit,pair in sorted(groups.items()):
 a=pair['hpo_only'];b=pair['hpo_plus_extension'];data=inputs[b['item_id']]['data'];row={'unit':unit,'article':data['article'],'paragraph_id':b['paragraph_id'],'passages':data['passages'],'original_annotations':a['annotations'],'extended_annotations':b['annotations'],'packet':data,'judges':{}}
 for name,run in runs.items():
  j={}
  for cond,k in pair.items():j[cond]=json.loads((root/'runs'/run/(k['item_id']+'.result.json')).read_text())['judgment']
  row['judges'][name]=j
 allrows.append(row)
(out/'review_data.json').write_text(json.dumps(allrows,ensure_ascii=False,indent=2))
for r in allrows:
 print('\n###',r['unit'],r['article']['title'],r['paragraph_id'])
 for p in r['passages']:
  if p['reference_id']==r['paragraph_id']:print('FOCAL:',p['text'])
 old={a['annotation_id'] for a in r['original_annotations']};print('ADDED:',[a for a in r['extended_annotations'] if a['annotation_id'] not in old])
 for model,j in r['judges'].items():
  aa={a['criterion']:a for a in j['hpo_only']['assessments']};bb={a['criterion']:a for a in j['hpo_plus_extension']['assessments']}
  print(model,'SCORES',[(c,aa[c]['score'],bb[c]['score']) for c in aa])
  for c in aa:
   if bb[c]['score']<aa[c]['score']:
    print('DOWN',c,'BASE:',aa[c]['rationale'],'EXT:',bb[c]['rationale'],'REVISION:',bb[c].get('suggested_revision'))
  print('EXT ISSUES:',j['hpo_plus_extension']['critical_issues'])

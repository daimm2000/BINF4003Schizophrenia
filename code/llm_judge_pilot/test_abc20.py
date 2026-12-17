"""Offline integration test for the frozen ABC20 packet and both API response formats."""
import csv,json,tempfile,shutil,unittest,sys,collections,re
from pathlib import Path
from unittest.mock import patch
import abc20 as a, judge as j
class ABC20(unittest.TestCase):
 def test_frozen(self):
    j.verify_frozen(a.out)
    packets=j.jsonl(a.out/'judge_inputs.jsonl');keys=j.jsonl(a.out/'private_key_DO_NOT_SEND.jsonl')
    pd={x['item_id']:x for x in packets}
    self.assertEqual(collections.Counter(x['task'] for x in packets),{'A':20,'B':20,'C':40})
    for task in 'AB':
        self.assertEqual(len({x['target'] for x in keys if x['task']==task}),20)
    self.assertTrue(all(x.get('stratum')=='active' for x in keys if x['task']=='B'))
    groups=collections.defaultdict(list)
    for k in keys:
        if k['task']=='C':groups[k['target']].append(k)
    self.assertEqual(len(groups),20)
    seen=set()
    for pid,pair in groups.items():
        self.assertEqual({k['arm'] for k in pair},{'HPO','Extended'})
        self.assertEqual(pair[0]['observation_ids'],pair[1]['observation_ids'])
        self.assertFalse(seen.intersection(pair[0]['observation_ids']))
        seen.update(pair[0]['observation_ids'])
        x,y=[pd[k['item_id']]['data'] for k in pair]
        self.assertEqual(x['passages'],y['passages'])
        self.assertEqual(x['comparison_catalog'],y['comparison_catalog'])
        self.assertEqual([{k:v for k,v in t.items() if k!='code'} for t in x['annotations']],[{k:v for k,v in t.items() if k!='code'} for t in y['annotations']])
        for d in (x,y):
            self.assertTrue(all(z['code'] is None or z['code'] in d['permitted_for_C2'] for z in d['annotations']))
            lookup={p['reference_id']:p['text'] for p in d['passages']}
            for z in d['annotations']:
                for s in z['evidence_spans']:
                    self.assertTrue(all(s['text'] in lookup[k] for k in s['reference_ids']))
            self.assertNotRegex(json.dumps(d),r'HP:\d{7}|\bN\d{3}\b|SCZ20-|hpo_grade|taxonomy_grade|rationale')
    print('20 unique paired passages,',len(seen),'unique observations')
    for p in packets:
        q=dict(p);sha=q.pop('packet_sha256')
        self.assertEqual(j.digest(q),sha)
        self.assertNotIn('challenge',p['data'])
 def test_structural_reference_recovery(self):
    p=next(x for x in j.jsonl(a.out/'judge_inputs.jsonl') if x['task']=='A' and {'S1','S2','S3'} <= j.allowed_refs(x))
    scores={k:dict(status='assessed',score=3,rationale='Mock citation test',reference_ids=['S1'],suggested_revision='') for k in p['criteria']}
    scores['A2']['reference_ids']=['S1','S2','S3','comparison']
    def response(v):
        return dict(role='assistant',stop_reason='end_turn',content=[dict(type='text',text=json.dumps(dict(item_id=p['item_id'],assessments=v,critical_issues=[],counterexample=None,possible_omissions=[],unrepresentable_distinctions=[])))])
    repairs=[]
    result=a.parse(response(scores),'claude',p,repairs)
    self.assertEqual(result['assessments'][1]['reference_ids'],['S1','S2','S3'])
    self.assertEqual(result['assessments'][1]['score'],3)
    self.assertEqual(repairs[0]['removed_non_source_fields'],['comparison'])
    scores['A2']['reference_ids']=['S1','S99']
    with self.assertRaisesRegex(ValueError,'Unknown evidence citation'):a.parse(response(scores),'claude',p,[])
    scores['A2']['reference_ids']=['comparison']
    with self.assertRaisesRegex(ValueError,'Unknown evidence citation'):a.parse(response(scores),'claude',p,[])
 def test_mock_both(self):
    frozen=a.out
    with tempfile.TemporaryDirectory() as tmp,patch.object(a,'out',Path(tmp)):
        for f in frozen.iterdir():
            if f.is_file() and f.suffix in ('.jsonl','.txt','.json'):shutil.copy(f,tmp)
        pp={p['item_id']:p for p in j.jsonl(a.out/'judge_inputs.jsonl')}
        def mock(body,provider):
            g=provider=='gpt'
            p=json.loads(body['input'][0]['content'] if g else body['messages'][0]['content'])
            self.assertEqual(p,pp[p['item_id']])
            self.assertEqual(body['reasoning' if g else 'output_config']['effort'],'medium')
            v=dict(item_id=p['item_id'],critical_issues=[],counterexample=None,possible_omissions=[],unrepresentable_distinctions=[])
            scores={}
            for k in p['criteria']:
                empty=p['task']=='C' and not any(x.get('code') for x in p['data']['annotations']) and k in ('C1','C2')
                scores[k]=dict(status='not_applicable' if empty else 'assessed',score=None if empty else (4 if g else 3),rationale='mock',reference_ids=[] if empty else [sorted(j.allowed_refs(p))[0]],suggested_revision='')
            v['assessments']=[dict(criterion=k,**s) for k,s in scores.items()] if g else scores
            if p['task']=='C':v.update({f:'no' for f in a.flags})
            schema=body['text' if g else 'output_config']['format']['schema']
            self.assertEqual(set(v),set(schema['required']))
            txt=json.dumps(v)
            if g:return dict(status='completed',output=[dict(content=[dict(type='output_text',text=txt)])]),'mock'
            return dict(role='assistant',stop_reason='end_turn',content=[dict(type='text',text=txt)]),'mock'
        for provider in a.models:
            with patch.object(a,'access',return_value='mock') as access,patch.object(j,'post_response',side_effect=lambda b,k:mock(b,'gpt')),patch.object(a.cl,'transport',side_effect=lambda u,k,b:mock(b,'claude')):
                with patch.object(sys,'argv',['abc20',provider,'A','--execute']):a.main()
                self.assertEqual(len(list((a.out/'runs'/provider).glob('*.result.json'))),20)
                with patch.object(sys,'argv',['abc20',provider,'all','--execute']):a.main();a.main()
                self.assertEqual(access.call_count,2)
                self.assertEqual(len(list((a.out/'runs'/provider).glob('*.result.json'))),80)
        for name,count in [('agreement',14),('scores',560),('paired_C',160),('flags',80)]:
            with open(a.out/(name+'.csv'),encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),count,name)
if __name__=='__main__':unittest.main()

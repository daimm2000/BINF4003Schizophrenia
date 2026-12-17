"""Mock both wire formats and run aggregation in a disposable directory."""
import tempfile,shutil,json,csv,unittest,sys
from pathlib import Path
from unittest.mock import patch
import abc10 as a, judge as j
class Pilot(unittest.TestCase):
 def test_run(self):
    frozen=a.out
    with tempfile.TemporaryDirectory() as tmp,patch.object(a,'out',Path(tmp)):
        for f in frozen.iterdir():
            if f.is_file() and f.suffix in ('.jsonl','.txt','.json'):shutil.copy(f,tmp)
        key=j.jsonl(a.out/'private_key_DO_NOT_SEND.jsonl')
        pp={p['item_id']:p for p in j.jsonl(a.out/'judge_inputs.jsonl')}
        self.assertEqual(len(pp),40)
        for packet in pp.values():
            self.assertNotRegex(json.dumps(packet),r'\bN[0-9]{3}\b|HP:|SCZ20-|DO_NOT_SEND')
        self.assertEqual(sum(len(v['data']['annotations']) for v in pp.values() if v['task']=='C'),86)
        self.assertEqual(sum(x.get('stratum')=='challenge' for x in key),2)
        self.assertEqual(sum(bool(x.get('same_codes')) for x in key),4)
        for pid in {x['target'] for x in key if x['task']=='C'}:
            u,v=[pp[x['item_id']]['data'] for x in key if x['target']==pid]
            self.assertEqual(u['passages'],v['passages'])
            self.assertEqual(u['comparison_catalog'],v['comparison_catalog'])
            for d in [u,v]:
                self.assertTrue(all(x['code'] is None or x['code'] in d['permitted_for_C2'] for x in d['annotations']))
                self.assertNotRegex(json.dumps(d),r'HP:|\bN[0-9]{3}\b|SCZ20-|HPO|Extended|grade_A|grade_B|same_codes')
                self.assertTrue(all(set(t)=={'term','label','definition','parents'} for t in d['comparison_catalog']))
                self.assertEqual(len(d['annotations']),len(u['annotations']))
                self.assertTrue(all(x['evidence_span'] in d['passages'][0]['text'] for x in d['annotations']))
        def simulate(body,provider):
            g=provider=='gpt'
            p=json.loads(body['input' if g else 'messages'][0]['content'])
            self.assertEqual(p,pp[p['item_id']])
            self.assertEqual(body['reasoning' if g else 'output_config']['effort'],'medium')
            s=body['text' if g else 'output_config']['format']['schema']
            value=dict(item_id=p['item_id'],critical_issues=[],counterexample=None,possible_omissions=[],unrepresentable_distinctions=[])
            scores={k:dict(status='assessed',score=4 if g else 3,rationale='mock',reference_ids=[sorted(j.allowed_refs(p))[0]],suggested_revision='') for k in p['criteria']}
            value['assessments']=[dict(criterion=k,**v) for k,v in scores.items()] if g else scores
            if p['task']=='C':value.update({f:'no' for f in a.flags})
            self.assertEqual(set(value),set(s['required']))
            txt=json.dumps(value)
            return (dict(status='completed',output=[dict(content=[dict(type='output_text',text=txt)])]) if g else dict(role='assistant',stop_reason='end_turn',content=[dict(type='text',text=txt)])),'test'
        for provider in a.models:
            with patch.object(sys,'argv',['abc10',provider,'all','--execute']),patch.object(a,'access',return_value='mock') as access,patch.object(j,'post_response',side_effect=lambda b,k:simulate(b,'gpt')),patch.object(a.cl,'transport',side_effect=lambda url,k,b:simulate(b,'claude')):
                with patch.object(sys,'argv',['abc10',provider,'A','--execute']):
                    a.main()
                self.assertEqual(len(list((a.out/'runs'/provider).glob('*.result.json'))),10)
                a.main();a.main();self.assertEqual(access.call_count,2)
        for name,count in [('agreement',17),('scores',280),('paired_C',80),('flags',40)]:
            with open(a.out/(name+'.csv'),encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),count,name)
            if name=='paired_C':self.assertTrue(all(r['delta']=='0' for r in rows))
if __name__=='__main__':unittest.main()

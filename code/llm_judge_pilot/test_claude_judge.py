"""Offline tests of the Claude adapter. No actual provider requests or study scores."""
import argparse
import contextlib
import copy
import io
import json
from pathlib import Path
import ssl
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

import claude_judge as claude
import judge


def fixture(packet):
    aa=[]
    for criterion in packet['criteria']:
        na=packet['task']=='B' and packet['data']['edge']['relation']!='is_a' and criterion in ['B1','B3']
        na|=packet['task']=='C' and not packet['data']['annotations'] and criterion in ['C1','C2','C3']
        aa.append({'criterion':criterion,'status':'not_applicable' if na else 'assessed',
            'score':None if na else 4,'rationale':'Synthetic parser fixture, not a real judge score.',
            'reference_ids':[] if na else [next(iter(judge.allowed_refs(packet)))],'suggested_revision':''})
    return {'item_id':packet['item_id'],'assessments':aa,'critical_issues':[],
        'counterexample':None,'possible_omissions':[],'unrepresentable_distinctions':[]}


class ClaudeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packets=judge.jsonl(claude.DEFAULT_OUT/'judge_inputs.jsonl')

    def test_model_effort_and_identical_prompt_payload(self):
        p=self.packets[0];instructions=(claude.DEFAULT_OUT/'instructions.txt').read_text()
        body=claude.request_body(p,instructions)
        self.assertEqual(body['model'],'claude-sonnet-5-5')
        self.assertEqual(body['output_config']['effort'],'medium')
        self.assertEqual(body['thinking'],{'type':'adaptive'})
        self.assertEqual(body['system'],judge.instructions_for_task(instructions,p['task']))
        self.assertEqual(json.loads(body['messages'][0]['content']),p)
        for name in ['temperature','top_p','top_k','store','previous_response_id','tools']:
            self.assertNotIn(name,body)

    def test_schema_transformation_keeps_original_unchanged(self):
        original=judge.response_schema();schema=claude.wire_schema()
        score=schema['properties']['assessments']['properties']['A1']['properties']['score']
        self.assertNotIn('minimum',score);self.assertNotIn('maximum',score)
        self.assertNotIn('type',score)
        self.assertEqual(score['anyOf'],[{'type':'integer','enum':[1,2,3,4,5]},{'type':'null'}])
        self.assertEqual(schema['properties']['counterexample']['anyOf'],[{'type':'string'},{'type':'null'}])
        self.assertEqual(original,judge.response_schema())

    def test_each_task_requires_exact_criterion_keys(self):
        for task,criteria in claude.TASK_CRITERIA.items():
            schema=claude.wire_schema(task)['properties']['assessments']
            self.assertEqual(schema['type'],'object')
            self.assertFalse(schema['additionalProperties'])
            self.assertEqual(schema['required'],criteria)
            self.assertEqual(set(schema['properties']),set(criteria))
            for value in schema['properties'].values():self.assertNotIn('criterion',value['properties'])

    def test_keyed_response_normalizes_without_changing_or_filling_scores(self):
        p=next(p for p in self.packets if p['task']=='A');value=fixture(p)
        expected=copy.deepcopy(value)
        value['assessments']={r['criterion']:{k:v for k,v in r.items() if k!='criterion'} for r in value['assessments']}
        def raw(v):return {'type':'message','role':'assistant','stop_reason':'end_turn',
                           'content':[{'type':'text','text':json.dumps(v)}]}
        self.assertEqual(claude.parse_response(raw(value),p),expected)
        value['assessments'].pop('A3')
        with self.assertRaisesRegex(ValueError,'missing.*A3'):claude.parse_response(raw(value),p)

    def test_failed_attempt_archive_keeps_old_raw_response(self):
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d);judge.dump(dest/'A-004.raw.json',{'partial':'synthetic old response'})
            judge.dump(dest/'A-004.error.json',{'message':'missing A3'})
            claude.archive_failed_attempt(dest,'A-004')
            judge.dump(dest/'A-004.raw.json',{'replacement':'synthetic new response'})
            self.assertEqual(judge.load(dest/'attempts/A-004/001/A-004.raw.json'),{'partial':'synthetic old response'})

    def test_wire_schema_has_no_type_arrays_or_mixed_type_enums(self):
        def visit(v):
            if isinstance(v,dict):
                self.assertNotIsInstance(v.get('type'),list)
                if 'anyOf' in v:self.assertNotIn('type',v)
                if v.get('type')=='integer' and 'enum' in v:
                    self.assertTrue(all(type(x) is int for x in v['enum']))
                for child in v.values():visit(child)
            elif isinstance(v,list):
                for child in v:visit(child)
        visit(claude.wire_schema())

    def test_parser_ignores_thinking_and_validates_all_rubrics(self):
        for p in self.packets:
            raw={'type':'message','role':'assistant','stop_reason':'end_turn','content':[
                {'type':'thinking','thinking':'Synthetic ignored block'},
                {'type':'text','text':json.dumps(fixture(p))}]}
            self.assertEqual(claude.parse_response(raw,p)['item_id'],p['item_id'])

    def test_incomplete_refusal_and_invalid_scores_are_not_scored(self):
        p=self.packets[0]
        for reason in ['max_tokens','refusal','tool_use',None]:
            with self.assertRaises(ValueError):claude.parse_response({'type':'message','role':'assistant','stop_reason':reason},p)
        value=fixture(p);value['assessments'][0].update(status='assessed',score=6)
        with self.assertRaises(ValueError):claude.parse_response({'type':'message','role':'assistant',
            'stop_reason':'end_turn','content':[{'type':'text','text':json.dumps(value)}]},p)

    def test_openai_key_is_not_used(self):
        with patch.dict(claude.os.environ,{'OPENAI_API_KEY':'synthetic-openai-only'},clear=True):
            with self.assertRaises(ValueError):claude.load_key()
        with patch.dict(claude.os.environ,{'ANTHROPIC_API_KEY':' key with spaces '},clear=True):
            with self.assertRaises(ValueError):claude.load_key()

    def test_dry_run_never_reads_key_or_connects(self):
        with (patch.object(claude,'load_key',side_effect=AssertionError('No key access allowed')),
             patch.object(claude,'transport',side_effect=AssertionError('No network allowed')),
             contextlib.redirect_stdout(io.StringIO()) as output):
            self.assertEqual(claude.main(['run']),0)
        self.assertEqual(json.loads(output.getvalue())['by_task'],{'A':10,'B':10,'C':20})

    def test_transport_header_version_and_verification(self):
        class Response:
            headers={'request-id':'synthetic-request-id'}
            def __enter__(self):return self
            def __exit__(self,*unused):pass
            def read(self):return b'{"type":"message"}'
        with patch.object(claude.urllib.request,'urlopen',return_value=Response()) as mocked:
            claude.transport(claude.ENDPOINT,'synthetic-claude-key',{'model':claude.MODEL})
        request=mocked.call_args.args[0]
        self.assertEqual(request.get_header('Authorization'),'Bearer synthetic-claude-key')
        self.assertEqual(request.get_header('Anthropic-version'),claude.API_VERSION)
        self.assertEqual(mocked.call_args.kwargs['context'].verify_mode,ssl.CERT_REQUIRED)
        self.assertTrue(mocked.call_args.kwargs['context'].check_hostname)

    def test_error_body_credentials_are_not_logged(self):
        content=json.dumps({'error':{'type':'authentication_error','message':'Invalid key synthetic-claude-secret'}}).encode()
        error=urllib.error.HTTPError(claude.ENDPOINT,401,'Denied',{},io.BytesIO(content))
        with patch.object(claude.urllib.request,'urlopen',side_effect=error):
            with self.assertRaises(claude.ClaudeHTTPError) as ctx:
                claude.transport(claude.ENDPOINT,'synthetic-claude-secret',{})
        self.assertNotIn('synthetic-claude-secret',str(ctx.exception))
        self.assertEqual(ctx.exception.error_type,'authentication_error')

    def test_error_diagnostic_retains_useful_message_without_key_fragments(self):
        message='Your credit balance is too low. Key sk-ant-123***xyz Bearer secret123'
        clean=claude.redact_provider_message(message,'not-echoed-key')
        self.assertIn('credit balance is too low',clean)
        self.assertNotIn('sk-ant',clean);self.assertNotIn('secret123',clean)
        self.assertNotIn('test-secret',claude.redact_provider_message('bad test-secret','test-secret'))

    def test_400_preserves_sanitized_provider_reason(self):
        content=json.dumps({'error':{'type':'invalid_request_error','message':'output_config: invalid format; key sk-ant-test-secret'}}).encode()
        error=urllib.error.HTTPError(claude.ENDPOINT,400,'Invalid',{},io.BytesIO(content))
        with patch.object(claude.urllib.request,'urlopen',side_effect=error):
            with self.assertRaises(claude.ClaudeHTTPError) as ctx:
                claude.transport(claude.ENDPOINT,'sk-ant-test-secret',{})
        self.assertIn('output_config: invalid format',str(ctx.exception))
        self.assertNotIn('sk-ant-test-secret',str(ctx.exception))

    def test_optional_organization_workspace_header(self):
        error=urllib.error.HTTPError(claude.ENDPOINT,401,'Synthetic',{},io.BytesIO(b'{"error":{"type":"authentication_error"}}'))
        with (patch.dict(claude.os.environ,{'ANTHROPIC_WORKSPACE_ID':'workspace-synthetic'}),
              patch.object(claude.urllib.request,'urlopen',side_effect=error) as mocked):
            with self.assertRaises(claude.ClaudeHTTPError):claude.transport(claude.ENDPOINT,'synthetic',{})
        self.assertEqual(mocked.call_args.args[0].get_header('Anthropic-workspace-id'),'workspace-synthetic')

    def test_auth_check_uses_metadata_endpoint_not_generation(self):
        with (patch.object(claude,'load_key',return_value='synthetic'),
             patch.object(claude,'transport',return_value=({'id':claude.MODEL},'synthetic-id')) as mocked,
             contextlib.redirect_stdout(io.StringIO()) as output):
            claude.check_auth(argparse.Namespace(execute=True,model=claude.MODEL))
        self.assertEqual(mocked.call_args.args,(claude.MODELS_ENDPOINT+claude.MODEL,'synthetic'))
        self.assertFalse(json.loads(output.getvalue())['model_called'])

    def test_resume_separate_run_and_summary_with_temporary_synthetic_result(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            for name in ['manifest.json','judge_inputs.jsonl','instructions.txt','rubrics.json','private_key_DO_NOT_SEND.jsonl']:
                (out/name).write_bytes((claude.DEFAULT_OUT/name).read_bytes())
            p=next(p for p in self.packets if p['task']=='A')
            raw={'type':'message','role':'assistant','stop_reason':'end_turn','model':claude.MODEL,
                'content':[{'type':'text','text':json.dumps(fixture(p))}],'usage':{'input_tokens':1,'output_tokens':1}}
            argv=['run','--out',str(out),'--item-id',p['item_id'],'--execute','--run-name','synthetic-test-only']
            with (patch.object(claude,'load_key',return_value='synthetic-secret'),
                 patch.object(claude,'transport',return_value=(raw,'synthetic-id')) as mocked,
                 contextlib.redirect_stdout(io.StringIO())):
                self.assertEqual(claude.main(argv),0);self.assertEqual(claude.main(argv),0)
                self.assertEqual(mocked.call_count,1)
                self.assertEqual(claude.main(['summarize','--out',str(out),'--run-name','synthetic-test-only']),0)
            dest=out/'runs/synthetic-test-only'
            self.assertEqual(judge.load(dest/'summary.json')['validated_results'],1)
            self.assertEqual(judge.load(dest/'run_config.json')['provider'],'anthropic')
            self.assertNotIn('synthetic-secret',(dest/(p['item_id']+'.request.json')).read_text())

    def test_known_schema_repair_can_resume_wholly_failed_run(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            for name in ['manifest.json','judge_inputs.jsonl','instructions.txt','rubrics.json','private_key_DO_NOT_SEND.jsonl']:
                (out/name).write_bytes((claude.DEFAULT_OUT/name).read_bytes())
            p=next(p for p in self.packets if p['task']=='A')
            argv=['run','--out',str(out),'--item-id',p['item_id'],'--execute','--run-name','synthetic-schema-repair']
            with (patch.object(claude,'load_key',return_value='synthetic-secret'),
                  patch.object(claude,'transport',side_effect=claude.ClaudeHTTPError(400,'invalid_request_error')),
                  contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO())):
                self.assertEqual(claude.main(argv),1)
            dest=out/'runs/synthetic-schema-repair';old=judge.load(dest/'run_config.json')
            old['runner_sha256']='synthetic-old-runner';old['schema_sha256']=claude.LEGACY_MIXED_ENUM_SCHEMA_SHA256
            judge.dump(dest/'run_config.json',old)
            raw={'type':'message','role':'assistant','stop_reason':'end_turn','model':claude.MODEL,
                 'content':[{'type':'text','text':json.dumps(fixture(p))}],'usage':{}}
            with (patch.object(claude,'load_key',return_value='synthetic-secret'),
                  patch.object(claude,'transport',return_value=(raw,'synthetic-id')),
                  contextlib.redirect_stdout(io.StringIO())):
                self.assertEqual(claude.main(argv),0)
            self.assertEqual(judge.jsonl(dest/'run_config_history.jsonl')[0]['previous_config'],old)
            self.assertTrue((dest/(p['item_id']+'.result.json')).exists())


if __name__=='__main__':unittest.main(verbosity=2)

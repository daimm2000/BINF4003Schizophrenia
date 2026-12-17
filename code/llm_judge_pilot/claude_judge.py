#!/usr/bin/env python3
"""Claude Messages API adapter for the SAME frozen judge packets. Offline by default."""
import argparse
import collections
import copy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import ssl
import sys
import time
import urllib.error
import urllib.request

import judge

ENDPOINT='https://api.anthropic.com/v1/messages'
MODELS_ENDPOINT='https://api.anthropic.com/v1/models/'
API_VERSION='2026-10-21'
MODEL='claude-sonnet-5-5'
DEFAULT_OUT=judge.ROOT/'outputs/llm_judge_pilot_v02'
DEFAULT_RUN='sonnet55_medium_10A10B10C_neutral01'
LEGACY_MIXED_ENUM_SCHEMA_SHA256='99989401e1fa6f9278d8a2044e74bb8863fecc2ab637b05975a64bcce0424659'
LEGACY_ARRAY_SCHEMA_SHA256='a0845c7405b3b9edba7650fc9836a38775d5c64b651ee9bf4da3798f62cdadc7'
TASK_CRITERIA={'A':['A1','A2','A3'],'B':['B1','B2','B3'],'C':['C1','C2','C3','C4']}


def redact_provider_message(message,key):
    if not isinstance(message,str):return ''
    message=message.replace(key,'[REDACTED]') if key else message
    message=re.sub(r'sk-[A-Za-z0-9_.*-]+','[REDACTED]',message)
    message=re.sub(r'(?i)Bearer\s+[A-Za-z0-9_.*-]+','Bearer [REDACTED]',message)
    return ' '.join(message.split())[:1000]


class ClaudeHTTPError(RuntimeError):
    def __init__(self,status,error_type,provider_message=''):
        self.status=status
        self.error_type=error_type
        hint={401:'Check that ANTHROPIC_API_KEY is active and belongs to Claude Platform.',
              403:'Check workspace permissions and model access.',
              400:'Check request parameters and API credit availability.',
              404:'Check model availability for this account.',
              429:'Check rate limits or API quota.'}.get(status,'Check the provider status and local request configuration.')
        self.provider_message=provider_message
        detail=(' Provider detail: '+provider_message) if provider_message else ''
        super().__init__(f'Claude HTTP {status} ({error_type}). {hint}'+detail)


def wire_schema(task='A'):
    """Require every task-specific criterion as an object key; retain nullable scores."""
    schema=copy.deepcopy(judge.response_schema())
    template=schema['properties']['assessments']['items']
    template['properties'].pop('criterion')
    template['required'].remove('criterion')
    score=template['properties']['score']
    score.pop('minimum');score.pop('maximum')
    score.pop('type')
    score['anyOf']=[{'type':'integer','enum':[1,2,3,4,5]},{'type':'null'}]
    score['description']='Integer 1 through 5 when assessed, otherwise null. Missing evidence is not a midpoint score.'
    schema['properties']['assessments']={'type':'object','additionalProperties':False,
        'properties':{criterion:copy.deepcopy(template) for criterion in TASK_CRITERIA[task]},
        'required':TASK_CRITERIA[task],
        'description':'Return one assessment for every required criterion; omit none.'}
    # Avoid type arrays altogether in the provider wire schema. anyOf is not
    # combined with type/properties at the same level, per Claude's limitations.
    def normalize(value):
        if isinstance(value,dict):
            types=value.get('type')
            if isinstance(types,list):
                value.pop('type')
                value['anyOf']=[{'type':t} for t in types]
            for child in value.values():normalize(child)
        elif isinstance(value,list):
            for child in value:normalize(child)
    normalize(schema)
    return schema


def schema_bundle_hash():
    return judge.digest({task:wire_schema(task) for task in TASK_CRITERIA})


def request_body(packet,instructions,model=MODEL,max_tokens=5000,effort='medium'):
    return {'model':model,'max_tokens':max_tokens,'system':judge.instructions_for_task(instructions,packet['task']),
        'messages':[{'role':'user','content':json.dumps(packet,ensure_ascii=False)}],
        'thinking':{'type':'adaptive'},
        'output_config':{'effort':effort,'format':{'type':'json_schema','schema':wire_schema(packet['task'])}}}


def load_key():
    key=os.environ.get('ANTHROPIC_API_KEY')
    if not key:
        raise ValueError('ANTHROPIC_API_KEY is not set in this terminal. OPENAI_API_KEY is not used by Claude.')
    if key!=key.strip() or any(c.isspace() for c in key) or any(ord(c)>127 for c in key):
        raise ValueError('ANTHROPIC_API_KEY contains whitespace or non-ASCII characters. Re-enter it; the value is not displayed.')
    return key


def transport(url,key,body=None):
    context,_=judge.tls_context()
    headers={'Authorization':'Bearer '+key,'anthropic-version':API_VERSION,'Content-Type':'application/json'}
    workspace=os.environ.get('ANTHROPIC_WORKSPACE_ID')
    if workspace:
        if not re.fullmatch(r'[A-Za-z0-9_.:-]+',workspace):raise ValueError('Invalid ANTHROPIC_WORKSPACE_ID')
        headers['anthropic-workspace-id']=workspace
    request=urllib.request.Request(url,
        data=json.dumps(body).encode() if body is not None else None,
        headers=headers,
        method='POST' if body is not None else 'GET')
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request,context=context,timeout=180) as response:
                return json.loads(response.read()),response.headers.get('request-id') or response.headers.get('x-request-id')
        except urllib.error.HTTPError as exc:
            if exc.code in [429,500,502,503,504,529] and attempt<2:
                exc.close();time.sleep(2**(attempt+1));continue
            # Provider messages can quote credentials. Retain only a redacted bounded
            # message and restricted error type, not the full remote error body.
            message=''
            try:
                detail=json.loads(exc.read()).get('error',{})
                typ=detail.get('type','unknown_error')
                if not isinstance(typ,str) or not re.fullmatch(r'[a-z_]{1,80}',typ):typ='unknown_error'
                message=redact_provider_message(detail.get('message',''),key)
            except (ValueError,AttributeError):typ='unparsed_error'
            status=exc.code;exc.close()
            raise ClaudeHTTPError(status,typ,message) from None


def parse_response(raw,packet):
    if raw.get('type')!='message' or raw.get('role')!='assistant':
        raise ValueError('Unexpected Claude response type; no score recorded.')
    if raw.get('stop_reason')!='end_turn':
        raise ValueError('Claude did not finish normally: '+str(raw.get('stop_reason'))+'. No score recorded; check output budget or refusal.')
    text=''.join(x['text'] for x in raw.get('content',[]) if x.get('type')=='text')
    if not text:raise ValueError('No structured text in Claude response.')
    value=json.loads(text)
    assessments=value.get('assessments')
    if isinstance(assessments,dict):
        expected=set(packet['criteria'])
        if set(assessments)!=expected:
            raise ValueError('Criterion keys mismatch: missing '+str(sorted(expected-set(assessments)))+
                             '; unexpected '+str(sorted(set(assessments)-expected)))
        # Format conversion only. Never add a missing assessment or change a score.
        normalized=[]
        for criterion in packet['criteria']:
            if not isinstance(assessments[criterion],dict) or 'criterion' in assessments[criterion]:
                raise ValueError('Invalid keyed assessment format')
            normalized.append({'criterion':criterion,**assessments[criterion]})
        value['assessments']=normalized
    return judge.validate_judgment(value,packet)


def archive_failed_attempt(dest,item_id):
    files=[dest/(item_id+suffix) for suffix in ['.request.json','.raw.json','.error.json']]
    if not any(p.exists() for p in files):return
    root=dest/'attempts'/item_id;n=1
    while (root/f'{n:03d}').exists():n+=1
    archive=root/f'{n:03d}';archive.mkdir(parents=True)
    for path in files:
        if path.exists():shutil.copy2(path,archive/path.name)


def select(args):
    packets=judge.jsonl(args.out/'judge_inputs.jsonl')
    if args.task:packets=[p for p in packets if p['task']==args.task]
    if args.item_id:
        packets=[p for p in packets if p['item_id'] in args.item_id]
        missing=set(args.item_id)-{p['item_id'] for p in packets}
        if missing:raise ValueError('Unknown/filtered item IDs: '+str(sorted(missing)))
    if args.max_items is not None:packets=packets[:args.max_items]
    if not packets:raise ValueError('No matching packets')
    return packets


def run(args):
    args.out=args.out.resolve();manifest=judge.verify_frozen(args.out)
    packets=select(args)
    if not args.execute:
        print(json.dumps({'mode':'DRY RUN — no network or API key access','provider':'anthropic',
            'model':args.model,'effort':args.reasoning_effort,'items':len(packets),
            'by_task':dict(collections.Counter(p['task'] for p in packets)),
            'item_ids':[p['item_id'] for p in packets]},indent=2));return
    if not re.fullmatch(r'[A-Za-z0-9_.-]+',args.run_name):raise ValueError('Invalid run name')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+',args.model):raise ValueError('Invalid model ID')
    key=load_key()
    instructions=(args.out/'instructions.txt').read_text()
    spec={'provider':'anthropic','model':args.model,'reasoning_effort':args.reasoning_effort,
        'max_output_tokens':args.max_output_tokens,'thinking':'adaptive','endpoint':ENDPOINT,
        'api_version':API_VERSION,'workspace_id':os.environ.get('ANTHROPIC_WORKSPACE_ID'),
        'packet_file_sha256':manifest['packet_file_sha256'],
        'instructions_sha256':manifest['instructions_sha256'],'schema_sha256':schema_bundle_hash(),
        'runner_sha256':judge.file_hash(__file__),'shared_validator_sha256':judge.file_hash(judge.HERE/'judge.py'),
        'tls_trust_store':judge.tls_context()[1]}
    dest=args.out/'runs'/args.run_name;dest.mkdir(parents=True,exist_ok=True)
    if (dest/'run_config.json').exists():
        previous=judge.load(dest/'run_config.json')
        if previous!=spec:
            # Only diagnostics changes and the known semantically equivalent schema
            # repair may upgrade a wholly failed run. Freeze all scoring inputs.
            excluded={'runner_sha256','schema_sha256'}
            same_settings=({k:v for k,v in previous.items() if k not in excluded}==
                           {k:v for k,v in spec.items() if k not in excluded})
            same_or_repaired_schema=(previous.get('schema_sha256')==spec['schema_sha256'] or
                                    previous.get('schema_sha256') in {LEGACY_MIXED_ENUM_SCHEMA_SHA256,LEGACY_ARRAY_SCHEMA_SHA256})
            compatible=same_settings and same_or_repaired_schema
            if compatible and not any(dest.glob('*.result.json')):
                with (dest/'run_config_history.jsonl').open('a') as stream:
                    stream.write(json.dumps({'reason':'Runner/schema compatibility repair before any successful result; prompts/model/score semantics unchanged',
                        'previous_config':previous,'updated_utc':datetime.now(timezone.utc).isoformat()})+'\n')
            else:
                raise ValueError('Run name has a different configuration. Use a new --run-name; do not mix providers or settings.')
    judge.dump(dest/'run_config.json',spec)
    failures=0
    for packet in packets:
        ident=packet['item_id'];result_path=dest/(ident+'.result.json')
        if result_path.exists():
            previous=judge.load(result_path)
            if previous['packet_sha256']!=packet['packet_sha256']:raise ValueError('Cannot resume a changed input')
            judge.validate_judgment(previous['judgment'],packet)
            print(ident+': already complete; skipped');continue
        archive_failed_attempt(dest,ident)
        body=request_body(packet,instructions,args.model,args.max_output_tokens,args.reasoning_effort)
        judge.dump(dest/(ident+'.request.json'),body)
        try:
            raw,rid=transport(ENDPOINT,key,body)
            judge.dump(dest/(ident+'.raw.json'),raw)
            result=parse_response(raw,packet)
            judge.dump(result_path,{'item_id':ident,'provider':'anthropic','packet_sha256':packet['packet_sha256'],
                'request_sha256':judge.digest(body),'request_id':rid,'returned_model':raw.get('model'),
                'usage':raw.get('usage'),'created_utc':datetime.now(timezone.utc).isoformat(),'judgment':result})
            print(ident+': saved validated Claude judgment')
        except Exception as exc:
            failures+=1
            # For untrusted parsing errors show only the class, not a text fragment.
            if isinstance(exc,(ClaudeHTTPError,urllib.error.URLError,ValueError)):
                message=str(exc).replace(key,'[REDACTED]')
            else:message=type(exc).__name__+'; inspect the local input/response.'
            judge.dump(dest/(ident+'.error.json'),{'item_id':ident,'provider':'anthropic',
                'error_type':type(exc).__name__,'message':message})
            print(ident+': failed — '+message,file=sys.stderr)
            if isinstance(exc,ClaudeHTTPError) and exc.status in [400,401,403,404]:
                print('Stopping batch after a request/account failure; inspect Provider detail before retrying.',file=sys.stderr);break
            if isinstance(exc,urllib.error.URLError) and isinstance(exc.reason,ssl.SSLCertVerificationError):
                print('Stopping batch after TLS verification failure.',file=sys.stderr);break
    return 1 if failures else 0


def check_auth(args):
    if not args.execute:
        print('Preview only. Add --execute to check Claude model access; no generation request will be sent.');return
    if not re.fullmatch(r'[A-Za-z0-9_.-]+',args.model):raise ValueError('Invalid model ID')
    raw,rid=transport(MODELS_ENDPOINT+args.model,load_key())
    print(json.dumps({'authenticated':True,'model_id':raw.get('id'),'model_called':False,'request_id':rid},indent=2))


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('run');p.set_defaults(func=run)
    p.add_argument('--out',type=Path,default=DEFAULT_OUT);p.add_argument('--task',choices=['A','B','C'])
    p.add_argument('--model',default=MODEL);p.add_argument('--reasoning-effort',choices=['low','medium','high','xhigh','max'],default='medium')
    p.add_argument('--max-output-tokens',type=int,default=5000);p.add_argument('--max-items',type=int)
    p.add_argument('--item-id',action='append');p.add_argument('--run-name',default=DEFAULT_RUN)
    p.add_argument('--execute',action='store_true')
    p=sub.add_parser('summarize');p.set_defaults(func=judge.summarize)
    p.add_argument('--out',type=Path,default=DEFAULT_OUT);p.add_argument('--run-name',default=DEFAULT_RUN);p.add_argument('--human',type=Path)
    p=sub.add_parser('check-auth');p.set_defaults(func=check_auth)
    p.add_argument('--model',default=MODEL);p.add_argument('--execute',action='store_true')
    args=parser.parse_args(argv)
    if getattr(args,'max_items',None) is not None and args.max_items<1:parser.error('--max-items must be positive')
    if getattr(args,'max_output_tokens',5000)<1:parser.error('--max-output-tokens must be positive')
    try:return args.func(args) or 0
    except (ValueError,RuntimeError,OSError,KeyError) as exc:
        print(type(exc).__name__+': '+str(exc),file=sys.stderr);return 1


if __name__=='__main__':sys.exit(main())

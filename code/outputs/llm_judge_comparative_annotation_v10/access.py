from pathlib import Path
import sys,json,urllib.request,os,datetime
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent.parent/'llm_judge_pilot'))
import judge,claude_judge as cj
models={'gpt':'gpt-6.2-sol','claude':'claude-sonnet-5-5'}
def check(provider):
 m=models[provider]
 if provider=='claude':data,_=cj.transport(cj.MODELS_ENDPOINT+m,cj.load_key())
 else:
  req=urllib.request.Request('https://api.openai.com/v1/models/'+m,headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']},method='GET')
  with urllib.request.urlopen(req,context=judge.tls_context()[0],timeout=20) as f:data=json.load(f)
 if not data.get('id') or not (data['id']==m or data['id'].startswith(m+'-')):raise ValueError('Unexpected model')
 return data['id']
if __name__=='__main__':
 result={}
 for k,m in models.items():
  try:r={'available':True,'id':check(k)}
  except Exception as e:r={'available':False,'error':type(e).__name__,'status':getattr(e,'status',getattr(e,'code',None)),'reason':type(getattr(e,'reason',None)).__name__}
  result[m]=r
 result['timestamp']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 result['generation_calls']=0
 print(json.dumps(result,indent=2));(P/'access.json').write_text(json.dumps(result,indent=2))

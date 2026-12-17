from pathlib import Path
import json, urllib.request, concurrent.futures, xml.etree.ElementTree as ET, re, hashlib

base=Path(__file__).resolve().parent
dest=base/'case_mapping_pilot';dest.mkdir(exist_ok=True)
manifest=json.loads((base/'Schizophrenia_Case_Report_Candidates_20_2026-12-02.json').read_text())
def clean(e):return re.sub(r'\s+',' ',''.join(e.itertext())).strip()
def fetch(r):
 p=dest/(r['id']+'.xml');error=None
 if not p.exists():
  try:
   u=f"https://www.ebi.ac.uk/europepmc/webservices/rest/{r['pmcid']}/fullTextXML"
   req=urllib.request.Request(u,headers={'User-Agent':'AcademicPhenotypeReview/1.0'})
   data=urllib.request.urlopen(req,timeout=35).read()
   ET.fromstring(data);p.write_bytes(data)
  except Exception as ex:error=str(ex)
 if not p.exists():return {'id':r['id'],'status':'unavailable','error':error}
 root=ET.parse(p).getroot();body=root.find('body');paras=[]
 def visit(el,path):
  if el.tag=='sec':
   title=el.find('title');path=path+[clean(title)] if title is not None else path
  if el.tag in ['p','table-wrap']:
   text=clean(el)
   if text:paras.append({'paragraph_id':f"{r['id']}:P{len(paras)+1:03d}",'section':' / '.join(path),'text':text})
   return
  for c in el:
   if c.tag not in ['title','label','fig','ref-list']:visit(c,path)
 if body is not None:visit(body,[])
 entry={'id':r['id'],'pmid':r['pmid'],'pmcid':r['pmcid'],'status':'downloaded','sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'paragraphs':paras}
 (dest/(r['id']+'_paragraphs.json')).write_text(json.dumps(entry,ensure_ascii=False,indent=2))
 return {'id':r['id'],'status':'downloaded','paragraphs':len(paras),'sections':list(dict.fromkeys(p['section'] for p in paras))}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(fetch,manifest['records']))
(dest/'source_inventory.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print(json.dumps(results,ensure_ascii=False,indent=2))

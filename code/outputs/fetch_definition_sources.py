from pathlib import Path
import urllib.request, concurrent.futures, json
base=Path(__file__).resolve().parent/'hierarchy_definition_review_v04'/'sources';base.mkdir(parents=True,exist_ok=True)
sources={
 'WHO_CDDR_2024.pdf':['https://iris.who.int/server/api/core/bitstreams/dcf73611-9e0f-4d5c-85f6-85a58b0da6de/content','https://iris.who.int/bitstream/handle/10665/375767/9789240077263-eng.pdf'],
 'WHO_ICD10_CDDG_1992.pdf':['https://www.who.int/docs/default-source/classification/other-classifications/9241544228_eng.pdf'],
 'EPA_2021.xml':['https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8080207/fullTextXML'],
 'CANADA_2017.xml':['https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5593247/fullTextXML']
}
def download(item):
 name,urls=item;p=base/name
 if p.exists():return {'file':name,'bytes':p.stat().st_size,'status':'cached'}
 errors=[]
 for u in urls:
  try:
   data=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'AcademicDefinitionReview/1.0'}),timeout=30).read()
   if name.endswith('.pdf') and not data.startswith(b'%PDF'):raise ValueError('Not a PDF')
   p.write_bytes(data);return {'file':name,'url':u,'bytes':len(data),'status':'downloaded'}
  except Exception as e:errors.append(str(e))
 return {'file':name,'status':'unavailable','errors':errors}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:r=list(pool.map(download,sources.items()))
(base/'download_inventory.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))

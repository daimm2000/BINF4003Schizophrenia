import concurrent.futures,subprocess,pypdfium2 as pdf
from read import *
urls={'C':'https://esilab.berkeley.edu/wp-content/uploads/2017/12/CAINS-manual.pdf','P':'https://lmscontent.embanet.com/MVU/NURS665/documents/MVU_NURS665_PANSS.pdf','APA':S['AS50-001'][19].replace('getmedia','getContentAsset').replace('/APA-','/dfc3d011-8f63-43f6-9ed8-4b444333a1d0/APA-')+'?language=en','B':'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC3044634/supplementaryFiles','P2':'https://www.yourplaceofcare.com/wp-content/uploads/2024/02/PANSS_Scoring_Criteria.pdf'}
def get(k):subprocess.run(['curl','-LsS','--max-time','32',urls[k],'-o',k])
with concurrent.futures.ThreadPoolExecutor() as e:list(e.map(get,urls))
for k in urls:
 try:
  a=pdf.PdfDocument(open(k,'rb').read())
  with open(k+'.txt','w') as f:
   for i,x in enumerate(a):print(i+1,' '.join(x.get_textpage().get_text_range().split()),file=f)
 except:pass

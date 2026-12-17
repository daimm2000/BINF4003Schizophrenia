from pypdf import PdfReader
import glob,re
from lxml import html,etree
p='../hierarchy_definition_review_v04/sources/'
for k,f in [('D','/path/to/home/Documents/BINF 4003/DSM 5 TR.pdf'),('W',p+'WHO_CDDR_2024.pdf'),('H',p+'WHO_ICD10_CDDG_1992.pdf'),('E',p+'EPA_2021.xml')]+[(i,i) for i in glob.glob('AS??')+['GL10','CON10']]:
 try:
  if open(f,'rb').read(4)==b'%PDF':
   a=PdfReader(f); print(k,len(a.pages),flush=True)
   b=[(i+1,x.extract_text()) for i,x in enumerate(a.pages) if k!='D' or 207<=i<=231]
  else:
   a=etree.parse(f) if k=='E' else html.parse(f)
   b=enumerate((' '.join(x.itertext()) for x in a.xpath('//p|//tr|//h2|//h3|//title')),1)
  with open(k+'.txt','w') as o:
   for i,s in b:print(i,' '.join(s.split()),file=o)
 except Exception as e:print(e)

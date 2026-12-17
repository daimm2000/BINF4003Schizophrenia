import json,collections,re,csv
from pathlib import Path
d=Path('../case_report_selection_20/case_mapping_pilot')
j=lambda p:json.load(open(p))
a=j('../comparative_case_annotation_v10/articles.json')
old=j(next(d.glob('*v0.2.json')))['evidence']
P={p['paragraph_id']:p for f in sorted(d.glob('*paragraphs.json')) for p in j(f)['paragraphs']}
if __name__=='__main__':
 for r in a:
  i=r['id'];print(i[-2:],r['pmcid'], ' '.join(str(k[-3:])+':'+p['section'][:12] for k,p in P.items() if k.startswith(i) and (k[-3:]=='001' or P.get(k[:-3]+str(int(k[-3:])-1).zfill(3),{}).get('section')!=p['section'])))
 print(collections.Counter(r['feature_key'] for r in old).keys())
ranges=['8-24','6-18','4-9','8-22','4-6','','2-2','5-12','9-22','2-3','2-2','4-17','2-4','6-10','3-7','3-8','','','9-22','5-12']
S={k:x['text'] for k,x in P.items() if int(ranges[int(k[6:8])-1].split('-')[0])<=int(k[-3:])<=int(ranges[int(k[6:8])-1].split('-')[1]) or k=='SCZ20-02:P030'}
S.update({k:x['text'] for k,x in j('../comparative_case_annotation_v10/source_paragraphs.json').items() if 'Excerpt' in k})
import xml.etree.ElementTree as et
S['SCZ20-08:A001']=' '.join(et.parse(d/'SCZ20-08.xml').find('.//abstract').itertext())
S['SCZ20-17:Excerpt3']='After the onset of paranoid thoughts and insomnia'
S['SCZ20-18:Excerpt2']='visual hallucinations and disorganized, violent behavior'
S['SCZ20-18:Excerpt3']='her delusional parasitosis intensified from flowers to dragons on her skin'

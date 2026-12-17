import csv,json,gzip,re,collections
def read(f):return list(csv.DictReader(open(f+'.csv',encoding='utf-8-sig')))
h={i:x for i,x in json.load(gzip.open('../hpo_concept_alignment_v09/HPO_Parsed.json.gz'))['terms'].items() if not x['obsolete']}
t={x['ID']:x for x in read('../taxonomy_revision_v10/Alignment')}
n={x['Node ID']:x for x in read('../taxonomy_revision_v10/Nodes') if x['Node ID'] in t}
j=json.load(open('../case_review_v121/Cases_v121.json'))
p={x['source']:x['text'] for x in j['sources']};p.update({k:x['text'] for k,x in j['additional_context'].items()})
r={int(x['id'][1:]):x for x in read('../case_review_v121/Retained')}

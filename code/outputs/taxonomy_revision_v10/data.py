import csv,json,gzip,re,collections,hashlib
from pathlib import Path
T=Path('../taxonomy_semantic_audit_v081')
H=Path('../hpo_mapping_audit_v091')
def rows(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
j=json.load(open(T/'Schizophrenia_Taxonomy_v081.json'))
n={x['Node ID']:x for x in j['nodes']}
m={x['Clinical Concept ID']:x for x in rows(H/'Reviewed_Mappings.csv')}
h={k:x for k,x in json.load(gzip.open('../hpo_concept_alignment_v09/HPO_Parsed.json.gz'))['terms'].items() if not x['obsolete']}

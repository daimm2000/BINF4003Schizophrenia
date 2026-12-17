from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
import re,os,json,csv,hashlib,openpyxl,gzip
b=Path('../../taxonomy_semantic_audit_v081');hp=Path(os.environ.get('HPO_FILE','/path/to/home/Downloads/hp.obo'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
 for l in (b/'SHA256SUMS.txt').read_text().splitlines():
  s,f=l.split('  ',1);assert sha(b/f)==s
 for f,k in [('Taxonomy_Nodes','nodes'),('Taxonomy_Edges','edges'),('Indicator_Conditions','indicator_conditions'),('Membership_Rules','membership_rules')]:
  with open(b/(f+'.csv'),encoding='utf-8-sig',newline='') as h:assert list(csv.DictReader(h))==[{u:str(v) if v!=None else '' for u,v in x.items()} for x in a[k]]
 assert a['inheritance_rules']==json.loads((b/'Inheritance_Rules.json').read_text())
 w=openpyxl.load_workbook(b/'Schizophrenia_Taxonomy_v081.xlsx',read_only=True,data_only=True)
 for s,k in [('All Taxonomy Nodes','nodes'),('Membership Review','membership_rules')]:
  assert [list(r) for r in w[s].iter_rows(min_row=6,min_col=2,values_only=True)]==[list(x.values()) for x in a[k]]
base=b/'Schizophrenia_Taxonomy_v081.json';a=json.loads(base.read_text())
nodes={x['Node ID']:x for x in a['nodes']};clin=list(nodes)[:92]
def quoted(x):return re.match(r'"((?:[^"\\]|\\.)*)"',x)[1].replace(r'\"','"')
def code(h):return int(h[3:])
def H(n):return 'HP:%07d'%int(n)
def parse():
 raw=hp.read_text();t={}
 for stanza in re.split(r'(?m)^\[Term\]\s*$',raw)[1:]:
  z=defaultdict(list)
  for l in stanza.strip().splitlines():
   if l.startswith('['):break
   if ': ' in l:
    k,v=l.split(': ',1);z[k].append(v)
  def ids(k):return [v.split()[0] for v in z[k]]
  i=z['id'][0];assert i not in t
  syn={x:[] for x in ['EXACT','RELATED','BROAD','NARROW']}
  for s in z['synonym']:syn[re.search(r'" (EXACT|RELATED|BROAD|NARROW)\b',s)[1]].append(quoted(s))
  t[i]=dict(id=i,label=z['name'][0],definition=quoted(z['def'][0]) if z['def'] else None,definition_source=z['def'],synonyms=syn,alt_ids=ids('alt_id'),parents=ids('is_a'),children=[],xref=z['xref'],obsolete='true' in z['is_obsolete'],replaced_by=ids('replaced_by'),consider=ids('consider'))
 alias={alt:i for i,x in t.items() for alt in x['alt_ids']}
 for i,x in t.items():
  x['parents']=[alias.get(p,p) for p in x['parents']]
  for p in x['parents']:t[p]['children'].append(i)
 @lru_cache(None)
 def anc(i):return set(t[i]['parents']).union(*(anc(p) for p in t[i]['parents']))
 def resolve(i,seen=()):
  i=alias.get(i,i)
  if i in seen or i not in t:return []
  return [i] if not t[i]['obsolete'] else sorted({a for p in t[i]['replaced_by'] for a in resolve(p,seen+(i,))})
 for i,x in t.items():x['ancestors']=sorted(anc(i));x['resolved_active_ids']=resolve(i)
 return dict(version=re.search('data-version: (.+)',raw)[1],checksum=sha(hp),terms=t,alternative_ids=alias)
if __name__=='__main__':
 verify();o=parse()
 with gzip.GzipFile('../HPO_Parsed.json.gz','wb',mtime=0) as g:g.write(json.dumps(o,ensure_ascii=False).encode())
 print(len(o['terms']),o['version'])
else:
 o=json.load(gzip.open('../../hpo_concept_alignment_v09/HPO_Parsed.json.gz'));T=o['terms'];A={i:x for i,x in T.items() if not x['obsolete']}
 def label(i):return T[i]['label']

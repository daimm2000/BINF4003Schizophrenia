from pathlib import Path
from collections import Counter
import json
def execute(f):
 d=json.loads(Path(f).read_text());es=d['edges'];ns={x['Node ID']:x for x in d['nodes']};pol=d['inheritance_rules']
 def targets(k,r):return {e['Object ID'] for e in es if e['Subject ID']==k and e['Relationship Type']==r}
 def closure(k):
  out=set();stack=[k]
  while stack:
   t=stack.pop()
   for r in pol['automatic_inference_relations']:
    for v in targets(t,r)-out:stack.append(v);out.add(v)
  return out
 def sub(k):return {v for v in ns if k in closure(v)}
 def members(g,r):return {e['Subject ID'] for e in es if e['Relationship Type']=='member_of' and e['Object ID']==g and e['Membership role']==r}
 def ids(s):return {'N'+i.zfill(3) for i in s.split()}
 def fmt(o):return ', '.join(sorted(o)) or 'Empty set' if isinstance(o,set) else str(o)
 tests=[]
 def q(question,query,want,got,why):
  tests.append({'Question ID':'Q%03d'%(len(tests)+1),'Clinical question':question,'Intended retrieval or inference':query,'Expected result':fmt(want),'Actual computational result':fmt(got),'Result':'PASS' if want==got else 'FAIL','Explanation':why,'Required correction':'None' if want==got else 'Inspect rule and graph before release.'})
 for k,s in [('N028','1 6 27 35 36 41 42 45 49 50 51 52'),('N001','6 35 45 49 51 52'),('N010','8 9 13 14 15 16 23 26 33 37 40'),('N055','56 62'),('N064','60 61 66'),('N054','')]:
  q('Which classes specialize '+ns[k]['Preferred Clinical Term']+'?','Proper descendants of '+k,ids(s),sub(k),'Traverse only accepted inheritance, counting distinct IDs.')
 for g,ss in [('C002',['1 4 5 6 8 9 10 13 14 15 16 18 19 20 21 23 24 26 27 28 29 30 31 32 33 35 36 37 40 41 42 43 44 45 46 47 49 50 51 52','22 72 74 75 82 83 84 85 89','38 70 76 78 81 87 88']),('C003',['54 55 56 58 59 60 61 62 63 64 65 66 69','57 67 68 91 92 97 101 103 104 105 108 109 110 111 112 120 121 123 124','90 98 113 117'])]:
  for role,s in zip(['Phenomenon','Conditional indicator','Related finding'],ss):
   q('Which '+role.lower()+' records belong in '+ns[g]['Preferred Clinical Term']+' retrieval?','member_of '+g+' and role = '+role,ids(s),members(g,role),'Exact role and dimension filter. No inherited membership.')
 for k,s in [('N054','68 103 121'),('N064','91 97 104 109 111 112 123'),('N058','108 120'),('N055',''),('N020','22')]:
  q('Which findings may support '+ns[k]['Preferred Clinical Term']+'?','Explicit has_indicator targets of '+k,ids(s),targets(k,'has_indicator'),'Only accepted contextual associations count.')
 for k,t in [('N120','N058'),('N117','N055'),('N038','N021'),('N038','N020'),('N083','N037'),('N068','N054'),('N121','N054'),('N111','C003'),('N070','N028'),('N044','N010'),('N056','N062'),('N062','N056'),('N104','N064'),('N076','N016'),('N085','N019'),('N028','N001')]:
  q('Does '+ns[k]['Preferred Clinical Term']+' alone entail '+ns[t]['Preferred Clinical Term']+'?','Automatic closure '+k+' contains '+t,False,t in closure(k),'No reverse evidence inference, clinical conclusion or sibling inference.')
 for k,t in [('N006','N001'),('N051','N028'),('N056','N055'),('N062','N055'),('N008','O03'),('N008','N010'),('N068','O04'),('N121','O04')]:
  q('Can '+ns[k]['Preferred Clinical Term']+' be retrieved under '+ns[t]['Preferred Clinical Term']+'?','Class closure '+k+' includes '+t,True,t in closure(k),'Required parent type holds.')
 attr={x['ID']:x for x in d['attributes']}
 q('Does directive content require hearing?','N007 host plus inherited classes contains N001',False,any('N001' in closure(h)|{h} for h in attr['N007']['Host IDs'].split(', ')),'Modality requires independent documentation.')
 q('Do theme fields generate subtypes?','Field IDs intersect graph',set(),set(attr)&set(ns),'A theme supplies no diagnosis or subtype.')
 q('Is missing documentation distinct from explicit absence?','A05 controlled values',True,all(t in attr['A05']['Permitted values'] for t in ['explicitly absent','undocumented']),'Neither is a positive assertion.')
 q('Can an indicator imply its construct through any ancestor?','All evidence targets with a path to their source',set(),{e['Object ID'] for e in es if e['Relationship Type']=='has_indicator' and e['Subject ID'] in closure(e['Object ID'])},'No inheritance path can bypass the evidence gate.')
 q('Can contextual findings enter direct negative retrieval?','Role intersection',set(),members('C003','Phenomenon')&(members('C003','Related finding')|members('C003','Conditional indicator')),'Distinct role filters.')
 q('Does every delusion subtype require the delusion definition?','Effective conjunction contains N010',True,all('N010' in pol['effective_constraints'][k]['all_of_definitions'] for k in sub('N010')),'Theme alone fails.')
 q('Do all voice forms require percept and hearing?','Effective voice constraints',True,all({'N001','N028'}<=set(pol['effective_constraints'][k]['all_of_definitions']) for k in sub('N049')|{'N049'}),'A message alone fails.')
 q('Can an isolated phase be retrieved separately?','Distinct N056 and N062 nodes',True,{'N056','N062'}<=ns.keys(),'Independent phase IDs.')
 q('Are symptom assertions issued by the graph?','Clinical assertions flag',False,pol['clinical_assertions'],'The model is restricted to class and evidence retrieval.')
 q('Does a parent evidence link automatically pass to a severity variant?','N060 explicit evidence targets',set(),targets('N060','has_indicator'),'Only explicit targets can be returned.')
 return tests
if __name__=='__main__':
 t=execute('../Schizophrenia_Taxonomy_v081.json');print(len(t),[x for x in t if x['Result']=='FAIL'])

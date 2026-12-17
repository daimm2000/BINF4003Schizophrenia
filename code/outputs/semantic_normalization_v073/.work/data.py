import json,csv,collections,re,os,zipfile
from pathlib import Path
a,b,c=json.load(open('inputs.json'))
prev={x[0]:x for x in b['All 405 Filtering Decisions']}
R={int(x[0][1:]):x for x in a['All 277 Entry Reviews'] if x[6] in 'ABCD'}
S={x[1]:x for x in a['Original Source Verification'] if int(x[0][1:]) in R}
E=[x for x in a['Definition Evidence'] if int(x[0][1:]) in R]
o={x[0]:x for k in list(c)[4:] for x in c[k]}
p={x[1]:x for x in b['Source Evidence']}
cid=lambda i:f'C{i:03d}'
def join(l):return '\n'.join(dict.fromkeys(str(x) for x in l if x))
def short(s,n=220):return s if len(s)<=n else s[:n].rsplit(' ',1)[0]+'…'
actions=dict(A='RETAIN',B='RETAIN',C='RETAIN_INDICATOR',D='RETAIN_INDICATOR',S='SYNONYM',M='MERGE',V='SOURCE_VARIANT',Q='ATTRIBUTE',X='SPLIT',U='DEFER')
m={};terms={};cat={}
for line in open('map'):
 j,k,s=line.strip().split(' ',2);j=int(j);ss=s.split('|');z=ss[0]
 if k in 'ABCD':
  assert k==R[j][6];terms[j]=z;cat[j]=k;targets=[j]
 else:targets=[] if z=='-' else list(map(int,z.split(',')))
 m[j]=(k,targets,ss[-1],ss[1] if len(ss)==3 else '')
for j,t,k in [(501,'Command hallucinations','A'),(502,'Command auditory hallucinations','A'),(503,'Constricted affect','B'),(504,'Flat affect','B'),(505,'Delusion of being controlled','A'),(506,'Gustatory hallucinations','A'),(507,'Tactile hallucinations','A')]:
 terms[j]=t;cat[j]=k
assert set(m)==set(R)
keys=sorted(terms,key=lambda x:(cat[x],terms[x].lower()))
N={j:'N%03d'%ix for ix,j in enumerate(keys,1)}
def ids(ts):return ', '.join(N[i] for i in ts)
def labels(ts):return join(N[i]+'  '+terms[i] for i in ts)
def parents(j):return [i for i in m if j in m[i][1]]
def src(i):return R[i][24].split(', ')
def refs(i):return join(S[u][5] for u in src(i))
def route(i,u):
 if i==76:return {'D-095':[501],'H-059':[502]}.get(u,[501,502])
 if i==98:return {'D-012':[505],'GL10-014':[136],'AS11-015':[505,136],'AS12-040':[505,136]}.get(u,[505,136])
 return m[i][1]
def applies(i,x):
 if x[2]=='Cited record':return route(i,x[1])
 if x[7]=='Direct':
  for y in m[i][1]:
   if x[5].lower().startswith(terms[y].lower()+' refer'):return [y]
  if i==98:return [505]
 return m[i][1]
def conceptType(j):
 if j in [20,28,40,50,113,95,120,184,118]:return 'Clinical domain'
 if j in [140,141,142,143,43,44,54,55,346,6,71,304,306,311,326,329,336,337,386]:return 'Indicator • assessment channel'
 if cat[j] in 'CD':return 'Clinical indicator'
 if j in [501,502,503,504,505,506,507,59,35,81]:return 'Named clinical subtype'
 return R[j][8]
bound={
501:'Modality unspecified. D-095 names command content and D-101 supplies a risk example.',502:'H-059 explicitly specifies voices. Do not infer voices for every command experience.',
503:'WHO p. 689 specifies less reduction than blunting.',504:'WHO p. 689 requires absent or nearly absent expression. Generic flattening wording alone is insufficient.',
505:'External agency is a belief here. WHO p. 695 allows subjective control without that belief.',506:'Taste is distinct from odor even when ICD-10 lists them together.',507:'WHO separates perceived touch from an internal bodily state. DIGS combines their assessment.',
20:'EPA includes word output and elaboration. SANS adds content and the Canadian gloss emphasizes thought. Do not substitute the definitions.',
28:'WHO describes inability, DSM reduced capacity and EPA a reduction across two temporal phases.',
40:'DSM allows limited opportunity. EPA requires reduced drive. The SDS emphasizes desire rather than social success.',
50:'WHO emphasizes drive, DSM self-initiated action and EPA initiation and persistence. The SANS pairing does not make apathy identical.',
113:'Use as a broad expressive construct. Generic flattening and the joint SANS item do not select an ICD severity grade.',
59:'A broad EPA construct and a specific WHO grade share the label. The SDS crosswalk does not imply exact severity.',
110:'The synonym is limited to the DSM speech example. ICD-11 enumerates loose associations and thought derailment separately.',
268:'ICD and DSM link this to alogia. Preserve low production as a narrower clinical manifestation and retain the SDS content disagreement.',
257:'DSM describes catastrophe while WHO describes loss of existence. Only the DSM sense is primary here. The WHO comparison is not a substitute.',
136:'The experience does not require a delusional explanation. DIGS uses a belief label with an experiential test.',
143:'The BNSS article names vocal expression. Only the CAINS manual establishes its own precise prosody rules.',
103:'V.16 appears on the DIGS form. The manual records its omission. Do not assume the same item was administered.',
238:'F20 supplies marked intensity. WHO includes feeling, concern and interest. SANS pairs apathy with avolition without defining equivalence.'}
attrs={i:m[i][3] for i in m if m[i][0]=='Q'}
attrs.update({96:'Suicide-related content • either phenomenon',240:'Mild intensity or subthreshold status • either phenomenon',238:'Marked intensity',158:'Historical hebephrenic context',269:'Early presentation',403:'Change from prior social routines • prodromal or residual setting'})
compound={12,18,34,53,56,61,71,75,76,77,80,96,98,99,101,104,136,137,159,185,186,195,205,223,230,240,265,266,275,306,311,326,329,344,345,358,374,375}
comb={12:'One SANS heading bundles descriptors with no separate grade scores.',18:'Two descriptions of purposelessness follow the same abandonment of goals.',53:'Combined assessment coverage, not two diagnostic assertions.',61:'The passage gives no separate operational threshold for an interpolation.',71:'One observation concerns alteration of appearance through dress or other acts.',75:'Alternative sensory examples do not define independent disorders.',77:'The possible targets of a command are content qualifiers.',137:'The WHO passage defines a shared experience of external control.',159:'Duration and degree of formation are alternatives, not separate node identities.',185:'Sexual content qualifies a bodily perception.',230:'Work and social life identify settings for the same observation.',265:'PANSS gives one withdrawal item with alternative contributing mechanisms.',275:'Accompaniment and recurrence are alternative diagnostic conditions.',306:'Interest and actual participation were jointly rated. They are not interchangeable.',311:'The manual evaluates one peer relationship item.',326:'Interest and activity can diverge. The item does not identify an independent deficit in each.',345:'Rambling is additional descriptive information.'}
status0={int(x[0][1:]) for x in E if x[7]=='Direct'}
assert len(status0)==120
ev=[];by=collections.defaultdict(list)
def use(i,x,ts):
 if not ts:return 'Unassigned'
 if m[i][0]=='Q':return 'Qualifier context'
 if x[7]!='Direct':return 'Supporting context'
 if i==268 and x[1] in ['D-039','D']:return 'Domain comparison only'
 if i==257 and x[1]=='W':return 'Discrepant comparison'
 if i in [98,195,344,358] and len(ts)>1:return 'Joint instrument • no component definition'
 if i in [34,35,81] and 'Anhedonia' in x[5]:return 'Facet definition in shared passage'
 if m[i][0]=='V' or i in [268,59] and x[1] in ['D-039','D','E-004']:return 'Source-bound definition'
 if i in [144,155,302,383] and x[1]=='C':return 'Parallel instrument only'
 return 'Direct evidence'
for ix,x in enumerate(E,1):
 i=int(x[0][1:]);ts=applies(i,x);flag=use(i,x,ts)
 row=[f'E{ix:04}',x[0],ids(ts) or '—',flag,*x[1:8]]
 ev.append(row)
 for t in ts:by[t].append(row)
def isdef(r):return r[3] in ['Direct evidence','Source-bound definition','Facet definition in shared passage']
def est(j):
 z=[x for x in by[j] if isdef(x)]
 return 'Direct • cited or same document' if any(x[5]!='Supplementary reference' for x in z) else 'Direct • supplementary only' if z else 'Context or example only'
def evcell(j,supp):
 rows=[r for r in by[j] if isdef(r) and (r[5]=='Supplementary reference')==supp]
 seen=set();out=[]
 for r in rows:
  if r[8] in seen:continue
  out.append(r[0]+'  '+short(r[8],205));seen.add(r[8])
 return join(out[:3])+('\nFurther excerpts in Definition Evidence' if len(out)>3 else '') if out else 'None assigned'
def exact(t):return re.sub(r'[^a-z0-9]','',t.lower())
def prov(j):
 vals=[S[u][3] for i in parents(j) for u in src(i) if j in route(i,u)]
 if j in [503,504,505,506,507,501,238,296,58,143]:return 'Clinical source term • see evidence'
 if any(exact(terms[j])==exact(x) for x in vals):return 'Original clinical wording'
 if j in [48,56,61,97,100,106,137,164,189,265,308,336,337,386,400,379,136,304,141,142,118]:return 'Normalized lexical form'
 return 'Researcher-proposed wording'
kindnotes={19:"Direction of activity differs from amount.",238:"Apathy is not specific to loss of initiative."}
inventory=[]
for j in keys:
 ps=parents(j);u=[v for i in ps for v in src(i) if j in route(i,v)]
 syn=join(m[i][3]+' ('+cid(i)+')' for i in ps if m[i][0]=='S')
 rationale=m[j][2] if j in m else m[ps[0]][2]
 limit=bound.get(j) or ('Contextual support only. No equivalent definition assigned.' if est(j).startswith('Context') else 'No scoring anchors transferred between instruments.' if conceptType(j).startswith('Indicator') else 'Use only within the documented clinical scope.')
 inventory.append([N[j],terms[j],cat[j],conceptType(j),', '.join(map(cid,ps)),syn or '—',prov(j),est(j),bound.get(j,kindnotes.get(j,R[j][9] if j in R else rationale)),rationale,None,join(v+'  '+S[v][3] for v in u),evcell(j,False),evcell(j,True),join(S[v][5] for v in u),limit,', '.join(r[0] for r in by[j])])
dec=[];trace=[];comp=[];attr=[];mapping=[]
for i,(k,ts,reason,alias) in m.items():
 x=R[i];act=actions[k]
 sd='Direct' if i in status0 else 'Context only'
 result='No concept assigned' if not ts else 'Qualifier only • no definition inherited' if k=='Q' else join(N[t]+'  '+est(t) for t in ts)
 dec.append([cid(i),x[3],x[6],act,ids(ts) or '—',labels(ts) or '—',reason,sd,result,alias if k=='S' else None,attrs.get(i),x[1],x[2],x[24],refs(i),x[10],None])
 if i in compound:comp.append([cid(i),x[1],act,labels(ts),comb.get(i,reason),attrs.get(i),refs(i),x[24]])
 if i in attrs:attr.append([cid(i),x[1],attrs[i],labels(ts) or 'Unspecified psychotic presentation',act,reason,refs(i)])
 for t in ts or [None]:
  mapping.append([cid(i),act,N.get(t),terms.get(t),cat.get(t),', '.join(v for v in src(i) if t is None or t in route(i,v)),reason])
 for v in src(i):
  r=S[v];rt=route(i,v)
  trace.append([cid(i),v,act,ids(rt) or '—',labels(rt) or '—',r[2],r[3],r[5],r[9],r[11],r[13],r[12],r[15],r[16],r[17],r[22],p[v][3],prev[cid(i)][2],x[6],r[8],r[7],r[10],r[21]])
rel=[]
for l in open('relationships'):
 z,note=l.strip().split('|');u,v,kind=z.split(' ',2);u=int(u);v=int(v)
 rel.append([N[u],terms[u],kind,N[v],terms[v],note,', '.join(cid(t) for t in parents(u)+parents(v))])
print('counts',collections.Counter(v[0] for v in m.values()),collections.Counter(cat.values()),len(keys),len(comp),len(attr),len(mapping),len(rel),collections.Counter(v[7] for v in inventory))
print('context to direct',[(i,ids(ts)) for i,(k,ts,*_) in m.items() if i not in status0 and k in 'MSV' and any(est(t).startswith('Direct') for t in ts)])
print('prov',[(x[1],x[6]) for x in inventory if x[6].startswith('Researcher')])

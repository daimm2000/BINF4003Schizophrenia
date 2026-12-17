from src import *
def save(name,L):
 with open(name+'.csv','w',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(L[0]));w.writeheader();w.writerows(L)
pattern=r"hallucin\w*|delusi\w*|voices?\b|thoughts?\b|social\w*|withdraw\w*|withdrew|interest\w*|motiv\w*|amotivation|apathe?\w*|anhedon\w*|avolition|alogia|hypobulia|blunt\w*|affect\b|affective (?:hypo|non)responsiveness|expression|express emotions|eye contact|speech|speak\w*|verbal (?:output|fluency)|communicat\w*|interact\w*|laugh\w*|spontan\w*|smiling|percept\w*|paranoi\w*|suspici\w*|bizarre|passivity|neologisms?|grandios\w*|disorganiz\w*|referenc\w*|insertion|echo\w*|broadcasting|controlled|external influences|positive symptoms?|negative symptoms?|associations|paralogy|dream\w*|belief\w*|jinn|agitat\w*|aggress\w*|self[- ]care|hygiene|psychomotor|motor retardation|catatoni\w*|mutism|anxi\w*|depress\w*|obsess\w*|concentrat\w*|attention|memory|suicid\w*|insomnia|internal stimuli|tangential|talk\w*|silent|unsociable|initiat(?:ion|e) and persist\w*|purposeful|loner|secluded|entered my|inappropriat\w*|tone|convinced|directed behavior|goal.directed|capgras|cotard|nihilistic|self‐related|altered body|somatic passivity|unusual|odd behavior|abnormal behavior|manic|isolat\w*|nonverbal|incoher\w*|flat|fear\w*|energy|emotional|irritab\w*|slow\w*|sleep\w*|judg\w*|cogniti\w*|behavior|behaviour"
L=[]
for k,t in sorted(S.items()):
 if k.endswith('Excerpt3') or k=='SCZ20-18:Excerpt2':continue
 for m in re.finditer(r'[^.!?…]+(?:[.!?…]+|$)',t):
  s=m.group().strip()
  if not s:continue
  z=list(re.finditer(r'\b(?:'+pattern+r')',s,re.I))
  if not z:continue
  start=t.index(s,m.start());i=len(L)+1
  L.append(dict(unit=i,source=k,start=start,end=start+len(s),text=s,triggers=' | '.join(x[0] for x in z)))
  print(i,k[6:], ' '.join(re.findall(r'.{0,12}\b(?:'+pattern+r').{0,13}',s,re.I))[:145])
save('Evidence',L)
for k,phrase in [('01:P011','with pleasure'),('11:P002',"I don't have parents"),('09:P018','He stopped brushing'),('12:P016','internally preoccupied'),('20:P012','any improvement in his symptoms'),('02:P009','started wandering'),('03:P007','did not engage'),('09:P018','He was glad'),('02:P008','has become'),('16:P004','physical God')]:
 k='SCZ20-'+k;t=S[k];i=t.index(phrase);l=t.rfind('. ',0,i)+2 if '. ' in t[:i] else 0;r=t.find('.',i)+1 or len(t)
 L.append(dict(unit=len(L)+1,source=k,start=l,end=r,text=t[l:r],triggers=phrase))
save('Evidence',L)
for k,phrase in [('17:Excerpt3','paranoid thoughts'),('16:P004','He perseverated'),('14:P007','His altered name')]:
 k='SCZ20-'+k;t=S[k];i=t.index(phrase);l=i if i else 0;r=t.find('.',i)+1 or len(t)
 L.append(dict(unit=len(L)+1,source=k,start=l,end=r,text=t[l:r],triggers=phrase))
save('Evidence',L)
for k,phrase in [('16:P004','It is not nice'),('16:P004','He believed his insides'),('18:Excerpt2','visual hallucinations'),('18:Excerpt3','her delusional')]:
 k='SCZ20-'+k;t=S[k];l=t.index(phrase);r=t.find('.',l)+1 or len(t)
 L.append(dict(unit=len(L)+1,source=k,start=l,end=r,text=t[l:r],triggers=phrase))
save('Evidence',L)

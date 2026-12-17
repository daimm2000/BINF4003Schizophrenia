from extra import *
from collections import Counter
import textwrap
# Keep each cited fragment paired with its own evidence. Additional sources are independent of the review unit.
for i in V:
 v,l,z,q=V[i];r=S[i]
 if i=='D-045':l='PDF 223, Schizophrenia, criterion A3';z='Excerpt corrected'
 if i.startswith('AS12') and r[10] and r[10].startswith('0 -'):q=v+' '+r[10]
 if i=='H-001':l='PDF 97, F20 block list and PDF 99, printed p. 86, description'
 if i=='E-004':q=q.replace(' :',':')
 if i=='D-037':q=q.replace('the 103 face','the face')
 if i in ['D-008','D-038']:q=q.replace('- ','-')
 if i=='W-077':q='Among children'+T['W'][185].split('Among children')[1].split(' Disorganized thinking and')[0]
 if i in ['W-075','W-076','W-078']:q='Among children'+T['W'][185].split('Among children')[1].split(' Disorganized thinking and')[0]
 if i.startswith('AS40') and int(i[-3:])<=13:q=q.rsplit(' ',1)[0]
 if i.startswith('H-') and int(i[-3:]) in range(52,64):q='Examples of the most common paranoid symptoms are: '+T['H'][102].split('Examples of the most common paranoid symptoms are: ')[1].split(' Thought disorder')[0]
 if i.startswith('H-') and int(i[-3:]) in range(18,36):q=r[10]
 if i.startswith('H-') and int(i[-3:]) in range(93,100):q='prominent "negative" schizophrenic symptoms'+T['H'][107].split('prominent "negative" schizophrenic symptoms')[1].split('(b)')[0].strip()
 if i.startswith('W-') and int(i[-3:]) in range(10,30):q=r[10]
 if i in ['W-002','W-003','W-004']:l+=' (heading on printed p. 191)'
 if i=='W-004':q=S[i][10]
 if i=='AS30-009':l='Table 1, Distress row and paragraph immediately following Table 1'
 if i.startswith('AS21'):z='Scan matched • punctuation uncertain'
 if i.startswith('AS50'):z='Matched in instructions'
 if i in ['D-014','D-024']:z='Matched • case variation'
 V[i]=(v,l,z,q)
for j,txt in [(196,'Referential thinking'),(176,'Grandiosity'),(58,'Thought blocking')]:
 assert txt in who[j][0][2]
for j in [123,16]:add(j,'W','WHO CDDR 2024, p. 193 (context only)',T['W'][211].split('Positive symptoms include ')[1].split(' Abnormal')[0])
add(163,'P','PANSS Rating Criteria, PDF 3, scoring instructions (context only)',pa[3][:300])
for j in [153,154]:add(j,'H','WHO ICD-10 1992, PDF 97, F20 block list (context only)',T['H'][97][100:490])
# Avoid classifying adjacent but non-equivalent concepts as direct definitions.
for j in [25,39,40,41,52,20,11,158,113,317,318,34,23,203,231,307,115,238,343,355,176,125,268,114,314,199,218,366,277]:
 if j not in who:continue
 for ix,(k,l,q) in enumerate(who[j]):
  if (k=='W' and j in [25,52,20,11,158,203,231,307,115,355]) or (k=='E' and j in [39,40,41,113,317,318,277]) or (k=='FR' and j==366):
   if 'only)' not in l:who[j][ix]=(k,l+' (comparison only)',q)
for j in [107,111]:
 who[j]=sorted(who[j],key=lambda x:x[0]!='D')
for j in [51,29,120,161,136,137,59,47,268,80,95,105,110,118,175,184,210,254,263,270,359,362,365,367,381,46,40,42,38,41,11,176,80]:
 pass
# Recovered definitions are counted only for previously missing evidence.
defs={'Explicit definition','Descriptive definition','Operational definition'}
def etype(r):
 if r[1] in ['H-009','H-010']:return 'Mention only'
 if r[1] in ['D-042','D-055','D-057','D-087','W-075','W-076','W-077','W-078']:return 'Clinical example'
 if r[1]=='E-024':return 'Descriptive definition'
 return typ(r)
def locref(r):return r[1]+' • '+r[13]+' • '+V[r[1]][1]
def scope(j):return 'Full review' if j in J else 'Conflict only'
def decision(k):return {'E':'Further review','F':'Exclude','G':'Exclude','H':'Separate'}.get(k,'Retain')
def sourceform(r):
 if r[15]:return 'Official ICD label'
 if r[18] in ['AS11','AS12','AS21','AS30','AS40','AS50'] and ('item' in r[12].lower() or r[18] in ['AS11','AS12','AS21','AS50'] or 'Table 2' in r[14]):return 'Assessment item or dimension'
 if r[18] in ['AS10','AS60','AS20']:return 'Abstract terminology'
 if r[18]=='D' and 'Criterion' in r[14]:return 'Criterion wording'
 if r[18]=='E' and 'Box' in V[r[1]][1]:return 'Box or comparison table'
 return 'Clinical narrative or study terminology'
def stance(r):
 i=r[1];role=r[12]
 if i in ['E-032','E-034','E-035','E-036','E-038','E-039','E-040','E-042','E-043','E-044','E-050','AS30-021']:return 'Questions dimensional fit'
 if i in ['H-046','E-047']:return 'Consequence in this example'
 if i in ['W-069','W-070','W-072','D-098','D-099','E-046','E-049','CON10-004']:return 'Differential or competing explanation'
 if r[15]:return 'Classification heading'
 if r[18] in ['AS10','AS60','AS20','AS61']:return 'Mentions or measures'
 if r[18] in ['AS11','AS12','AS21','AS30','AS40','AS50']:return 'Assesses or describes construct'
 if etype(r)=='Clinical example':return 'Illustrates'
 if r[18]=='CON10' or r[18]=='E' and (i<='E-007' or i>='E-051') or r[18]=='GL10' and 'Recommendation 6' in r[14]:return 'Endorses construct or assessment'
 if etype(r) in defs:return 'Defines or describes'
 return 'Reports in context'
def join(x):return '\n'.join(dict.fromkeys(s for s in x if s))
def compact(x,w=340):
 if len(x)<=w:return x
 return x[:w].rsplit(' ',1)[0]+'…'
allrev=[];orig=[];de=[];cf=[];track=[];nm=[];orgrows=[];recovered=set();supp=set();directnow=set();needs=[]
def links(j):
 return {r[18] for r in R[j]}
def elig(j,k,l):
 return direct(j,l) and not (j in [358,10,187,176,125,58,348,340] and k=='W' and j not in [58,176])
def base(i):
 r=S[i];return r[18]
for j in sorted(I):
 a=I[j];c=a[0];oldcat=a[2];k,reason=result(j)
 track.append([c,a[9],oldcat,k,scope(j) if j in K else 'Unchanged • outside review',a[10],a[1],a[3],decision(k),a[7]])
 if j not in K:continue
 rs=R[j];title,nd,nr=name(j);cat=kind(j);ss=links(j)
 allsupport=who.get(j,[])
 same=[(l,q) for doc,l,q in allsupport if doc in ss and elig(j,doc,l)]
 ext=[(l,q) for doc,l,q in allsupport if doc not in ss and elig(j,doc,l)]
 context=[(l,q) for doc,l,q in allsupport if not elig(j,doc,l)]
 if ext and j in J:supp.add(j)
 if same and j in J:directnow.add(j)
 for r in rs:
  i=r[1];v,l,z,q=V[i];t=etype(r)
  if t in defs and j in J:directnow.add(j)
  if j in J and r[11].startswith('Missing') and (t in defs or any(doc==r[18] and elig(j,doc,loc) for doc,loc,qt in allsupport)):recovered.add(j)
  orig.append([c,i,r[2],v,z,locref(r),sourceform(r),stance(r),r[12],classification(r),t,q,r[14],r[10],r[11],r[15],r[17],r[18],r[3],k,scope(j),r[16],r[19]])
  de.append([c,i,'Cited record',t,locref(r),q,r[11],'Direct' if t in defs else 'Support only',scope(j)])
 for doc,l,q in allsupport:
  use=elig(j,doc,l)
  typ2='Operational definition' if doc in ['C','P'] else 'Explicit definition'
  if doc=='C' and j in [336,337]:typ2='Operational definition'
  de.append([c,doc,'Same document' if doc in ss else 'Supplementary reference',typ2 if use else 'Contextual description',l,q,'Additional check','Direct' if use else 'Support only',scope(j)])
 if j in conflicts:
  why,status,exp=conflicts[j]
  cf.append([c,a[1],oldcat,k,status,why,exp,join(r[1]+' • '+r[2]+' • '+classification(r) for r in rs),join(r[1]+' • '+r[8] for r in rs),join(locref(r) for r in rs),join(r[1]+' • '+r[3] for r in rs),join(x[0] for x in ext+context),scope(j),None])
 if j not in J:continue
 has=j in directnow or j in supp
 if not has:needs.append(j)
 lim=[]
 if k=='E':lim.append('Unresolved. '+{5:'Clarify motivation and content.',8:'Determine whether low distress is a target deficit.',15:'Establish disorganization during the behavior.',16:'Separate risk content from psychotic content.',17:'Establish loss of drive despite opportunity.',25:'Distinguish secondary presentation from causal mechanism.',60:'Identify blunting versus mismatch.',67:'Document direction of change.',114:'Separate subjective pleasure from dysphoria.',125:'Identify the affected volitional process.',165:'Establish situational incongruity and organization.',177:'Distinguish motor and affective contexts.',179:'Establish motivation independently of ability.',197:'Confirm the person had opportunities for activity.',206:'Clarify the relationship to disorganization.',207:'Establish which affective feature is present.',211:'Differentiate processing delay from thought disruption.',212:'Distinguish motor inhibition from loss of drive.',225:'Establish construct validity for absent distress.',236:'Characterize the movement and setting.',253:'Clarify cause of reduced self-care.',259:'Document impairment of organized action.',261:'Identify specific changes in conduct.',263:'Assess conviction and cultural meaning.',278:'Assess whether the belief has delusional intensity.',286:'Distinguish impairment from reduced initiation.',290:'Resolve expressive versus disorganization interpretations.',291:'Distinguish amount from content.',295:'Specify content and relation to reality testing.',299:'Clarify perceptual quality and cultural context.',301:'Assess motor and medication contributions.',310:'Characterize repetition and its function.',315:'Differentiate rituals and stereotypy from disorganization.',316:'Specify latency direction and mechanism.',322:'Clarify internal focus and social drive.',323:'Clarify congruity and context.',340:'Determine intensity of bodily belief.',341:'Verify conviction and reality testing.',348:'Distinguish rigidity from reduced output.',356:'Establish the source of avoidance.'}[j])
 if not has:lim.append('No independent definition verified. Evidence is contextual or illustrative.')
 if 'AS21' in ss:lim.append('Quikscore scan has limited punctuation resolution. Scoring criteria are a separate reproduction.')
 if 'AS30' in ss:lim.append('BNSS article verified. Standalone manual not verified.')
 if 'AS40' in ss:lim.append('Article numbers differ from final interview numbers.')
 if ss&{'AS10','AS20','AS60'}:lim.append('Early methods paper available only in abstract.')
 if 'H' in ss:lim.append('Historical ICD-10 context.')
 if j==103:lim.append('DIGS manual V.16 records omission despite presence on form.')
 if j==119:lim.append('Previous D-045 excerpt matched adjacent differential text. Corrected to A3 on the same page.')
 if j==59:lim.append('E-004 spacing restored from XML.')
 if j in [43,44,54,55,140,141,142,143,144,155,302,346,383,304,336,337,386]:lim.append('No abnormal response inferred from the item label.')
 if j in conflicts:lim.append('See conflict review for competing interpretations.')
 if not lim:lim.append('Evidence applies to the cited use. No independent diagnostic inference.')
 best=max(rs,key=lambda r:{'Explicit definition':6,'Operational definition':5,'Descriptive definition':4,'Clinical example':3,'Contextual description':2,'Mention only':1}[etype(r)])
 def textref(arr):
  return join(l+' — '+compact(q,245) for l,q in arr[:3]) or 'None verified'
 row=[c,a[1],a[9],title,nd,oldcat,k,decision(k),cat,reason,' '.join(lim),None,join(r[1]+' • '+V[r[1]][0] for r in rs),join(locref(r) for r in rs),join(r[1]+' • '+r[12]+' • '+stance(r) for r in rs),join(r[1]+' • '+classification(r) for r in rs),best[1]+' • '+V[best[1]][3],etype(best),textref(same),textref(ext),join(l for l,q in context) or '—',nr,org.get(j,('','—'))[1],conflicts.get(j,('','—'))[1],a[10]]
 allrev.append(row)
 if nd!='Keep':nm.append([c,a[9],title,nd,nr,a[1],row[12],row[13],reason,None])
 if oldcat=='H':orgrows.append([c,a[9],org[j][0],org[j][1],reason,k,row[12],row[13],row[16],row[15],row[10],None])
print('stats',len(orig),len(de),len(recovered),len(supp),len(directnow),len(nm),len(needs),len(allrev))
print(Counter(r[4] for r in allrev),Counter(r[6] for r in allrev if r[5]=='E'),Counter(r[3] for r in orgrows))
print('needs',needs)

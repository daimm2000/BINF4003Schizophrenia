import json,collections,re
d=json.load(open('input.json'));meta={r[0]:r for r in d['Access']};ev={r[0]:r for k in meta for r in d[k]}
labels=['Positive symptom phenomena','Negative symptom phenomena','Positive symptom-related clinical indicators','Negative symptom-related clinical indicators','Ambiguous or insufficiently supported clinical phenomena','Clinical phenomena outside the target symptom dimensions','Non-symptom information','Organizational, diagnostic and classification concepts']
tabs=['Positive Phenomena','Negative Phenomena','Positive Indicators','Negative Indicators','Ambiguous Phenomena','Excluded Clinical Phenomena','Non-Symptom Information','Organizational Concepts']
cats='ABCDEFGH';decision=dict(zip(cats,['Retain']*4+['Further review','Exclude','Exclude','Separate']))
m={}
for f in ['one','two','three']:
 for l in open(f):
  i,k,r=l.strip().split(' ',2);assert int(i)==len(m)+1 and k in cats
  r,_,lim=r.partition('|');m[int(i)]=k,r,lim
assert len(m)==405
diff={
'AS12-011':('C','The reported interruption supplies a possible sign of disrupted thought flow. The interview does not identify its cause.'),
'E-042':('E','EPA disputes a negative interpretation without assigning a specific alternative.'),
'AS12-014':('D','The manual describes reduced initiation of personal care in its motivational assessment.'),
'E-044':('E','EPA reports that grooming did not load on negative dimensions.'),
'W-072':('E','The cultural differential leaves the referential interpretation unresolved.'),
'D-051':('C','DSM gives attenuated personal reference as a prodromal or residual example.'),
'D-058':('F','DSM lists incongruous affect as an associated feature.'),
'E-040':('C','EPA reports stronger association with disorganization than with negative factors.'),
'AS12-006':('E','DIGS distinguishes mismatch from blunting without identifying its target dimension.'),
'W-077':('C','The childhood passage presents reduced speech as a sign accompanying disorganized thinking.'),
'E-043':('E','EPA reports weak evidence for negative loading of eye contact.'),
'AS12-004':('D','The manual assesses gaze as an expressive behavior.'),
'AS12-010':('D','SANS places low information despite adequate speech volume within its alogia assessment.'),
'E-038':('C','EPA relates content poverty more closely to disorganization.'),
'AS30-021':('C','BNSS design discussion associates content poverty with disorganization and omits it from negative assessment.'),
'H-046':('F','Group h presents withdrawal as a result of other negative symptoms.'),
'H-102':('D','In F20.6, withdrawal is a behavioral manifestation alongside marked interest loss.'),
'E-047':('F','This example describes a consequence of delusional fears.'),
'E-034':('C','EPA explicitly relates PANSS N7 to thought disorganization.'),
'AS21-014':('E','The N7 label alone gives no clinical account of the thought pattern.'),
'E-014':('D','The deficit syndrome criterion considers subjective affective range as evidence of negative disturbance.'),
'E-015':('E','The comparison combines reduced pleasure with absent dysphoria and gives no single corresponding consensus domain.'),
'AS21-012':('E','N5 is listed under negative symptoms with no item definition. The reproduction alone leaves classification uncertain.'),
'E-032':('F','EPA identifies N5 as cognitive in its PANSS discussion.'),
'AS21-007':('E','The positive subscale label has no description here linking hostility to a particular psychotic process.'),
'D-081':('F','DSM presents hostility as associated behavior.'),
'AS21-021':('E','The general item provides no cause for slowing.'),
'E-035':('F','EPA specifically cautions against attributing this motor item to negative symptoms.')}
sense={7:'Motor exclusion versus independent dimension',10:'Avoidance as a differential versus a general item',15:'Behavioral description versus event anchors',50:'Consensus domain versus component of a broader rating',58:'Interrupted thought versus disputed negative item',59:'Broad expression deficit versus observable scale items',94:'Historic diagnostic grouping versus first-rank sign',98:'Delusional belief versus experienced loss of agency',108:'Mood state, competing explanation or rated dimension',112:'Negative subscale placement versus cognitive interpretation',114:'Subjective range versus combined pleasure and dysphoria',120:'Inferred thought process versus symptomatic manifestation',125:'Possible motor presentation versus general volitional disturbance',132:'Assessment indicator versus broader interpersonal item',179:'Observed self-care versus disputed negative loading',190:'Associated behavior versus positive scale placement',196:'Attenuated belief versus cultural boundary',206:'Associated incongruity, disorganization signal or historical negative item',243:'General motor item versus differential explanation',268:'Speech reduction within negative and childhood disorganization contexts',282:'Expressive behavior versus weak negative loading',290:'Low information within alogia versus disorganization',334:'Behavioral manifestation versus downstream consequence',348:'Negative item placement versus thought disorganization',377:'Positive assessment signal versus general scale item'}
checks={7:'ICD-11 CDDR p. 193, 6A25.0',8:'BNSS after Table 1 and EPA BNSS discussion',10:'EPA PANSS factor discussion',23:'Canadian guideline, Diagnosis',25:'EPA primary and secondary symptoms',31:'EPA differential discussion',58:'DIGS U.11, p. 102 and EPA SANS discussion',65:'ICD-11 CDDR p. 194',112:'EPA PANSS discussion, N5',119:'DSM-5-TR PDF 223, criterion A3',139:'CAINS Results, CAINS Structure',179:'EPA SANS factor discussion and DIGS U.14',195:'DIGS V.14',206:'EPA SANS factor discussion and DIGS U.6',211:'DIGS U.12, p. 102 and EPA SANS discussion',225:'EPA BNSS controversy paragraph',243:'EPA PANSS factor discussion',268:'ICD-11 CDDR pp. 163, 167, 194',282:'DSM-5-TR PDF 210, EPA SANS discussion and DIGS U.4',290:'EPA SANS discussion and BNSS design principle 7',334:'ICD-10 F20 (h), F20.6 and EPA secondary symptoms',339:'ICD-11 CDDR p. 194',348:'EPA PANSS discussion, N7'}
for i in [140,141,142,143,303,304,305,320,335,336,337,338,368,384,385,386]:checks[i]='CAINS Results, CAINS Structure and Table 2'
for i in [88,89,90,91,92,93,*range(387,398)]:checks[i]='PSYRATS multisite study, Introduction and Tables 2–3'
allrows=[];src=[];conf=[];ct=collections.Counter();sc=collections.Counter()
for c,t,o,n,ids,*_ in d['Inventory']:
 j=int(c[1:]);k,r,lim=m[j];ct[k]+=1
 records=[ev[i] for i in ids.split(', ')]; assert all(z[-1]==c for z in records)
 assignments={z[0]:diff.get(z[0],(k,r))[0] for z in records}
 split=len(set(assignments.values()))>1
 if split:assert j in sense
 codes=' / '.join(sorted(set(assignments.values())))
 detail='\n'.join(x+'  '+y for x,y in assignments.items())
 if split:conf.append([c,o,k,codes,sense[j],detail,r])
 qlist=[];refs=[];missing=[]
 for i,term,loc,context,status,q,code,note,_ in records:
  doc=i.split('-')[0];sid,edition,_,gap,url=meta[doc][1:]
  if status.startswith('Missing'):missing.append(i)
  qlist.append(i+'  '+(q or '[No description supplied]'))
  refs.append(i+'  '+edition+' — '+loc)
  x,y=diff.get(i,(k,r));sc[x]+=1
  if j==268 and i!='W-077':y='Reduced verbal production appears in the negative symptom or alogia context.'
  src.append([c,i,term,x,decision[x],k,'Yes' if split else 'No','Yes' if x!=k else 'No',y,sense.get(j,'—'),q,status,context,edition,loc,code,note,sid,doc,url,gap,checks.get(j,'—')])
 if missing:lim+=(' ' if lim else '')+'No independent definition at '+', '.join(missing)+'.'
 if not lim:lim='No additional limitation identified in the cited material.'
 allrows.append([c,o,k,decision[k],r,lim,None,'Yes' if split else 'No',sense.get(j,'—'),t,ids,'\n'.join(qlist),'\n'.join(refs),detail,checks.get(j,'—')])
assert len(src)==len(set(z[1] for z in src))==612
print(ct,sc,len(conf),sum(z[7]=='Yes' for z in src))
print([x[0] for x in conf])
header='Entry ID|Original source terms|Primary category|Filtering decision|Decision rationale|Evidence limitations|Human reviewer decision|Source conflict|Meaning or scope flag|Editorial index wording|Source row IDs|Original definition, description or context|Source reference and location|Source categories|Context checked'.split('|')
width=[14,34,15,18,53,47,21,14,36,32,24,86,59,21,39]
out={}
def tab(name,title,ws,h,body):out[name]=[title,ws,[h]+body]
tab('Summary','Schizophrenia clinical relevance review   v0.7.1',[15,46,19,16,16,18,17],['Category','Clinical classification','Decision','Entries','Entry share','Source rows','Record share'],[[k,labels[i],decision[k],ct[k],ct[k]/405,sc[k],sc[k]/612] for i,k in enumerate(cats)]+[['Total','All inventory entries and source records','',405,1,612,1]])
tab('All 405 Filtering Decisions','Clinical relevance decisions for all 405 entries',width,header,allrows)
for k,name in zip(cats,tabs):tab(name,k+'   '+labels[cats.index(k)],width,header,[x for x in allrows if x[2]==k])
tab('Source Evidence','Source-specific assessments and original evidence',[13,16,35,15,19,14,15,17,52,36,79,23,27,35,35,13,34,14,14,50,48,38],'Entry ID|Source row ID|Original source term|Source category|Source decision|Entry category|Source conflict|Differs from entry|Source interpretation|Meaning or scope flag|Original definition, description or context|Evidence status|Original context|Source reference|Location|ICD code|Original editorial note|Source list ID|Document ID|Source location|Source access limits|Context checked'.split('|'),src)
json.dump([out,conf],open('data.json','w'))
print(max(len(z[11]) for z in allrows))

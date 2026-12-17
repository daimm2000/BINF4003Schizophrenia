from verify import *
edited={int(i):(k,r.strip()) for i,k,r in (l.split(' ',2) for l in open('review'))}
def result(j):return edited.get(j,(I[j][2],I[j][4]))
naming={5:'Self-absorbed attitude in F20(i)',6:'Ability to feel intimacy and closeness (SANS)',8:'Distress (BNSS item assessing absence of distress)',9:'Abusive content of hallucinations',12:'Affective flattening or blunting (SANS)',15:'Aggressive and agitated behavior (SAPS)',17:'Aimless behavior in F20.6',18:'Aimless behavior following loss of drive',22:'Alogia (SANS subscale)',23:'Alogia (poverty of thought or thought content)',25:'Amotivation in the medication-related example',32:'Anhedonia–asociality (SANS subscale)',43:'Asociality: behavior (BNSS item)',44:'Asociality: internal experience (BNSS item)',54:'Avolition: behavior (BNSS item)',55:'Avolition: internal experience (BNSS item)',56:'Irresponsible and unpredictable behavior',58:'Thought blocking',60:'Blunting or incongruity of emotional responses',71:'Clothing and appearance (SAPS item)',76:'Voices giving commands',98:'Experiences or delusions of external control',123:'Distortions of thinking and perception (F20 overview)',125:'Disturbance of volition (broad usage)',134:'Excitement (PANSS P4)',139:'Expression (CAINS factor)',140:'Facial expression (CAINS observation)',141:'Expressive gestures (CAINS observation)',142:'Speech quantity (CAINS observation)',143:'Vocal prosody (CAINS observation)',144:'Expressive gestures (BNSS observation)',155:'Facial expression (BNSS observation)',164:'Generally understandable but vague speech',165:'Giggling with inappropriate mood',176:'Grandiosity (PANSS P5)',177:'Grimaces in F20.1',179:'Grooming and hygiene (SANS item)',181:'Grossly disorganized or abnormal motor behavior (domain heading)',182:'Grossly disorganized or catatonic behavior (criterion A4)',197:'Inactivity described as idle in F20.6',207:'Inappropriate or blunted affect',225:'Lack of distress (disputed BNSS construct)',236:'Mannerisms in F20.1',242:'Motivation/pleasure (CAINS factor)',259:'Odd behavior in the childhood prodrome',268:'Paucity of speech (including alogia usage)',269:'Early perplexity in F20',295:'Preoccupation (PANSS G15)',302:'Quantity of speech (BNSS observation)',303:'Expected recreational pleasure (frequency item)',304:'Recreational motivation (CAINS item)',305:'Past-week recreational pleasure (frequency item)',310:'Reiterated phrases in F20.1',313:'Religious content of hallucinations',316:'Response latency (direction unspecified)',322:'Self-absorption in F20.6',329:'Social and sexual behavior (SAPS item)',335:'Expected social pleasure (frequency item)',336:'Social motivation in family relationships (CAINS)',337:'Social motivation in friendships (CAINS)',338:'Past-week social pleasure (frequency item)',340:'Somatic concern (PANSS G1)',346:'Spontaneous elaboration (BNSS observation)',354:'Delusional belief in superhuman powers and abilities',355:'Suspicion in the F20.0 mood description',383:'Vocal expression (BNSS observation)',385:'Expected vocational pleasure (frequency item)',386:'Vocational motivation (CAINS item)',403:'Withdrawal from previous social routines'}
for j in range(247,252):naming[j]='Negative symptoms ('+R[j][0][13]+')'
def name(j):
 if j not in naming:return I[j][9],'Keep','The wording preserves the cited scope.' if len(R[j])==1 else 'The index covers the shared usage. Consult the source rows for differences.'
 if j in [303,305,335,338,385]:why='The final manual specifies a frequency measure. The article uses a shorter item label.'
 elif j in [140,141,142,143,144,155,302,346,383,43,44,54,55,304,336,337,386,6,71,179,329]:why='Keep the assessment target neutral. A finding requires a response or observation.'
 elif j in [17,18,56,164,197,322,354,403,76,9,313]:why='Restore the governing noun or clinical context of the source fragment.'
 elif j in [98,125,268,23]:why='Preserve differences in scope across clinical uses.'
 elif j==8:why='The original item label and the direction of scoring must remain distinguishable.'
 elif j==58:why='The DIGS account specifies interruption of thought.'
 else:why='Identify the source-specific use so the label is not read as a general clinical assertion.'
 return naming[j],('Correct' if j in [8,17,18,56,58,76,98,142,164,197,303,305,335,336,337,338,354,385,403] else 'Clarify'),why
org={}
def orgset(ids,role,action):
 for i in ids:org[i]=(role,action)
orgset([1,145],'Diagnostic entity','Preserve diagnostic metadata')
orgset([2,3,247,248,249,250,251,288],'Potential domain grouping','Keep for future organization')
orgset([4,163],'Outside target organization','Exclude from symptom organization')
orgset([32,139,242,287],'Assessment grouping','Preserve instrument metadata')
orgset([87,157],'Clinical or historical grouping','Preserve construct metadata')
orgset(range(146,155),'Historical diagnostic category','Preserve historical metadata')
orgset([276,277,294,298],'Duration or severity qualifier','Preserve qualifier metadata')
orgset([297,321],'Causal attribution','Preserve attribution metadata')
orgset([123,181,182],'Diagnostic grouping','Preserve criterion metadata')
assert all(j in org for j in J if I[j][2]=='H')
who={}
for page,groups in {
698:{5:[112]},700:{3:[25,50,51,52,115,203,231,307]},703:{1:[118,180]},704:{5:[179],6:[20,268],7:[296]},705:{2:[243,301],3:[334]},706:{1:[24],3:[27,28,29,30],5:[238]},707:{1:[80],2:[59,80],3:[11,80,158],5:[206]},709:{2:[363],3:[69],4:[359]},710:{1:[120,161],2:[210],4:[254],5:[58]},711:{1:[95],2:[57],3:[98],4:[101],5:[105]},712:{1:[133],2:[175],3:[102],4:[270],5:[312],6:[342],7:[257]},713:{2:[136,137],3:[362],4:[365],5:[367]},714:{1:[176],5:[263,278],7:[196]},715:{1:[355,357],3:[107],4:[111],5:[184]},716:{1:[47],2:[186],5:[186,262],6:[343,344],7:[344],8:[381]}}.items():
 for idx,js in groups.items():
  s=T['W'][page].split('• ')[idx];q=re.split(r'(?<!e\.g)(?<!i\.e)\. ',s)[0]+'.'
  if page==704 and idx==6:q+=' It is one of the negative symptoms of schizophrenia.'
  if page==714 and idx==5:q=s.split(' Paranoid ideation')[0]
  for j in js:who.setdefault(j,[]).append(('W',f'WHO CDDR 2024, p. {page-18}, '+q.split(' refer')[0],q))
def add(j,k,l,q):who.setdefault(j,[]).append((k,l,q))
for j,word in [(107,'Depersonalization'),(111,'Derealization')]:add(j,'D','DSM-5-TR 2022, PDF 508, criterion A (dissociation context)',word+': '+ds[508].split(word+': ')[1].split(').')[0]+').')
for j,i in [(35,79),(81,79),(39,80),(40,80),(41,80),(42,80),(34,79),(21,82),(113,81),(317,81),(318,81)]:
 add(j,'E','EPA 2021, Box 1',T['E'][i][0]+T['E'][i][2:])
for j in [95,184,47,52,113,268,30,39,57,110,228,359,210,404]:
 i={95:1,184:13,47:14,52:38,113:37,268:39,30:40,39:41,57:8,110:19,228:20,359:21,210:22,404:23}[j]
 id='D-%03d'%i;add(j,'D','DSM-5-TR 2022, '+S[id][14],S[id][10])
for j,a in R.items():
 for r in a:
  if r[18]=='AS21':
   code=r[14].split()[-1];n,s=next((n,s) for n,s in pa.items() if code+'. ' in s and re.search(r'\b'+code+r'\. ',s))
   q=re.split(r'\b'+code+r'\. ',s)[1].split(' Basis for rating')[0][:370]
   add(j,'P',f'PANSS Rating Criteria, undated reproduction, PDF {n}, {code}',q)
for j in [58,78,110,359,228,69]:
 if j!=78:add(j,'P','PANSS Rating Criteria, PDF 4, P2 (context only)',pa[4].split('P2. ')[1].split(' Basis for rating')[0])
for j,u in {140:10,141:12,142:13,143:11,303:9,304:7,305:8,335:4,336:1,337:2,338:3,385:6,386:5}.items():
 n,s=next((n,s) for n,s in ca.items() if 'ITEM '+str(u)+':' in s)
 x=s.split('ITEM '+str(u)+': ')[1];q=re.split(r'(?<!e\.g)(?<!i\.e)\. ',x)[0][:340]
 add(j,'C',f'CAINS v1.0, 2012, p. {n}, item {u} (manual numbering)',q)
for j,term in [(94,'Delusional perception'),(364,'hearing thoughts spoken aloud'),(366,'Thought withdrawal, insertion, interruption')]:
 s=open('fr1').read().split('TABLE 1')[1]
 q=s[s.index(term):].split('‘')[0].split(' A normal event')[0]
 add(j,'FR','Townsend & De Giorgi 2019, p. 338, Table 1'+(' (related example)' if j!=94 else ''),q[:160])
for j in [43,44,54,55,144,155,302,346,383,282,369,13,224,267,85,280,308,264,265,360,334,230,229,239,198,371,266,306,326,284,222,223,132,285,311,6,205,42,31,25,197,17]:
 i=80 if j in [43,44,264,265,360,334,311,6,285,42] else 82 if j in [302,346,222,223] else 81 if j in [144,155,383,282,369,13,224,267,85,284] else 79 if j in [308,306,326,31] else 78
 add(j,'E','EPA 2021, Box 1 (related domain only)',T['E'][i][0]+T['E'][i][2:])
for j in [8,225]:add(j,'E','EPA 2021, BNSS discussion (context only)',T['E'][190].split('An item evaluates')[1].split('BNSS was')[0].strip())
for j in [179,282,206,211,316,290,58,253,291]:add(j,'E','EPA 2021, SANS factor discussion (context only)',T['E'][170].split('Indeed, ')[1].split(' Moreover')[0])
for j in [112,348]:add(j,'E','EPA 2021, PANSS limitations (context only)',T['E'][166].split('Some limitations')[1].split('Other limitations')[0].strip())
for j in [10,243,301]:add(j,'E','EPA 2021, PANSS factor discussion (context only)','Besides the limitations'+T['E'][167].split('Besides the limitations')[1].split(' Finally')[0])
for j in [181,182,7,4,15,56,68,373,374,245,329,315,261,259,293,236,177,71,134,165,323]:add(j,'W','WHO CDDR 2024, p. 193, 6A25.0 (context only)',T['W'][211].split('disorganized behaviour (')[1].split(' The rating')[0])
for j in [107,111,31,25,356,334,322,5,286,253,114,212]:add(j,'W','WHO CDDR 2024, p. 194, 6A25.1 (context only)',T['W'][212].split('To be considered')[1].split(' Catatonia')[0])
for j in [236,177,315]:
 t={236:'Mannerisms:',177:'Grimacing:',315:'Stereotypy:'}[j];add(j,'W','WHO CDDR 2024, p. 202, catatonia (comparison only)',t+T['W'][220].split(t)[1].split('•')[0])
for j in [60,207]:add(j,'W','WHO CDDR 2024, p. 689 (component only)',who[206][0][2])
for j in [278,263,299]:add(j,'W','WHO CDDR 2024, p. 162 (context only)',T['W'][180].split('Distress may')[1].split('•')[0])
for j in [276,277]:add(j,'E','EPA 2021, Box 4',T['E'][118])
for j in [321,297]:add(j,'E','EPA 2021, Primary and secondary negative symptoms',T['E'][87].split(']. ')[1]+'].')
for j in [94,364,366,157,362,365,367,98,343,47]:add(j,'GL10','Canadian guideline 2017, Diagnosis (context only)',T['GL10'][29].split(' 2 ')[1].split(' 3 ')[0])
for j in [46,164,233,260,375,376,324,240,196,245,403,269,75]:add(j,'D','DSM-5-TR 2022, PDF 225–226 (context only)',T['D'][225].split('Prodromal symptoms often')[1]+' '+T['D'][226][:290])
if __name__=='__main__':
 print([(j,v[0][1][:50]) for j,v in who.items() if len(v[0][2])>440])
 print([(j,I[j][9]) for j in J if j not in who and all(x[11].startswith('Missing') for x in R[j])])

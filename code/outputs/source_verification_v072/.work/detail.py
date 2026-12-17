from evidence import *
for js,j in [([48,76,77,188,189,379,400,9,313],47),([96,100,106,138,159,258,272,273,354],95),([274,275,382,185],184),([97,194,341],342),([99],136),([61,119,199,218,345,110,228,404],120),([12],59),([22],21),([53,18,19],52),([32],27),([310],363),([104],270)]:
 for b in js:
  k,l,q=who[j][0];add(b,k,l+' (related domain only)',q)
for j in [119,161,120,110,228,218,199,254,404,61,345,363,69,70,124,200,296,359,210,288,287,78]:add(j,'W','WHO CDDR 2024, p. 193 (context only)',T['W'][211].split('Positive symptoms include ')[1].split(' Abnormal')[0])
for j in [247,248,249,250,251,3,32,87,114,12,22,53,276,277,294,298,297,321,139,242]:add(j,'W','WHO CDDR 2024, p. 194 (context only)',S['W-003'][10])
for j in [38,67,16,123,153,154,163,194,340,341,295,310,323,212,278,286]:
 if j==38:add(j,'W','WHO CDDR 2024, p. 687 (component only)',T['W'][705].split('• ')[1].split(' Psychomotor retardation')[0])
 if j==67:add(j,'W','WHO CDDR 2024, p. 688 (comparison only)',T['W'][706].split('• ')[7].split('. ')[0]+'.')
 if j in [194,341]:add(j,'P','PANSS Rating Criteria, PDF 8, G1 (comparison only)',who[340][0][2])
 if j==310:add(j,'W','WHO CDDR 2024, p. 681 (comparison only)',T['W'][699].split('• ')[1].split('. ')[0]+'.')
for j in [48,76,77,379,400,188,189,398,399,47]:add(j,'FR','Townsend & De Giorgi 2019, p. 338, Table 1 (context only)',open('fr1').read().split('TABLE 1')[1].split('Thought withdrawal')[0][:340])
for j in [356,355,10]:add(j,'P','PANSS Rating Criteria, PDF 13, G16 (comparison only)',who[10][0][2])
for j in [104,96,9,185,313,354,99,100,106,159,189,188,76,77,48,382,97,272,273,274,275]:
 if j in (272,274):add(j,'W','WHO CDDR 2024, p. 162 (criterion context only)',T['W'][180].split('Essential (required) features')[1].split('6A20')[0])
for j in [205,280,326,311,6,306,267,13,85,224,369,290,15,315,329,71,195]:
 if j==290:continue
for j in [12,22,32,53]:
 u={12:8,22:13,32:22,53:17}[j];r=S['AS12-%03d'%u];add(j,'AS12','DIGS manual 1999, '+r[14]+' (comparison only)',r[10])
for j in [17,197,322,5,212,286]:add(j,'H','ICD-10 CDDG 1992, F20.5, p. 94 (context only)',T['H'][107].split('(a) prominent')[1].split('(b)')[0])
for j in [139,242]:add(j,'C','CAINS v1.0, 2012, p. 3 (context only)',ca[3].split('Negative symptoms include')[1].split(' Negative symptoms are distinct')[0])
def classification(r):
 i,k,role,loc=r[1],r[18],r[12],r[14];u=int(i.split('-')[1])
 if r[15]:return 'Official ICD heading • '+r[15]
 if k=='D':
  if u in [37,38,39,40,41,48,49,86]:return 'Explicit negative manifestation'
  if u==47:return 'Negative umbrella, criterion A5'
  return 'DSM '+role.lower()+'. No explicit polarity at this location.'
 if k=='W':
  if u in range(44,54):return 'Explicit positive dimension'
  if u in [*range(21,28),*range(58,64)]:return 'Explicit negative dimension'
  if u==77:return 'Listed with childhood disorganization'
  return role+'. No polarity assigned here.'
 if k=='H':
  if u in [43,44,45,68,69,80,81,*range(93,100),113,114]:return 'Explicit historical negative feature'
  if u==46:return 'Consequence of negative symptoms'
  if u in [*range(18,36),*range(52,64)]:return 'Historical diagnostic sign or example. No explicit polarity.'
  return 'Historical clinical description. No explicit polarity.'
 if k=='GL10':
  if 21<=u<=26:return 'Explicit positive assessment target'
  if 15<=u<=20 or 27<=u<=32 or u==5:return 'Explicit negative assessment target'
  if 6<=u<=14:return 'First-rank psychotic sign. No explicit polarity.'
  return role+'. No explicit polarity.'
 if k=='E':
  if u<=7:return 'Explicit negative domain or component'
  if u in [32,34]:return 'Cognitive interpretation (N5)' if u==32 else 'Thought disorganization association (N7)'
  if 35<=u<=44:return 'Negative membership disputed'+(' • disorganization loading' if u in [38,39,40] else '')
  if u==50:return 'Contested negative indicator'
  if u in [45,46,47,48,49]:return 'Secondary mechanism or example, not general endorsement'
  if u in [14,15]:return 'Deficit syndrome criterion. No matched consensus domain in Box 3.'
  if 28<=u<=34 or u>=51:return 'Recommended negative assessment component'
  return 'Negative construct • '+role
 if k=='CON10':return 'Alternative explanation' if u==4 else 'Negative symptom consensus or factor discussion'
 if k in ['AS11','AS12']:return ('SANS negative assessment' if 'U.' in loc else 'SAPS positive assessment')+' • placement only'
 if k=='AS21':return role+' subscale • placement only'
 if k=='AS30':return 'Disorganization association, excluded from BNSS' if u==21 else 'BNSS negative symptom assessment • '+role
 if k=='AS40':return 'Negative assessment • CAINS '+role.lower()
 if k=='AS50':return 'Negative dimension or component' if u in [5,9,10] else 'Separate APA dimension, no explicit polarity'
 if k=='AS10':return 'Positive example' if u in [4,5] else 'Negative example'
 return 'Instrument grouping or assessment target. No polarity inferred.'
def typ(r):
 k,i=r[18],r[1];u=int(i.split('-')[1]);b=r[11]
 if k=='AS21' or k=='AS30' and u<=5 or k=='AS40' and u<=13 or k in ['AS10','AS20','AS60','AS61'] or k=='AS50' and u!=5:return 'Mention only'
 if k=='AS30' and u in range(6,19):return 'Operational definition' if u==9 else 'Mention only'
 if k in ['AS12','AS11']:return 'Operational definition'
 if k=='E':
  if u in [1,2,3,4,5,6,7,8,9,12,14,16,18,20,22]:return 'Explicit definition'
  if 25<=u<=27:return 'Operational definition'
  if u in [13,15,17,19,21,23,24]:return 'Descriptive definition'
  if 45<=u<=49:return 'Clinical example'
 if k=='D':
  if u in [1,2,3,4,5,6,7,8,10,11,12,13,37,38,39,40,41,86]:return 'Explicit definition'
  if u in [9,25,26,51,52,54,56,83,95,96,97,101,45,84,85]:return 'Clinical example'
  if u in [43,44,46]:return 'Mention only'
  if u in [14,17,18,19,20,21,22,23,24]:return 'Descriptive definition'
 if k=='W':
  if u in [1]:return 'Operational definition'
  if u in [17,52,53,61,62,63]:return 'Explicit definition'
  if u in [2,3,10,16,28,47]:return 'Descriptive definition'
  if u in [6,7,8,12,13,14,15,29,49,50,51,75,76,77]:return 'Clinical example'
 if k=='H':
  if u<=8:return 'Descriptive definition'
  if u in [9,10]:return 'Mention only'
  if u in [*range(52,64),28,72,73,74,75,76,77]:return 'Clinical example'
  if u in [24,25,26,32,78,83,98]:return 'Descriptive definition'
 if k=='GL10' and u in [5,15,16,17,18,19]:return 'Explicit definition'
 if k=='CON10' and u in [1,18]:return 'Explicit definition'
 if k=='AS40' and u>=14:return 'Descriptive definition'
 return 'Contextual description'
def direct(j,l):
 return 'only)' not in l and 'related example' not in l
def kind(j):
 k=result(j)[0]
 if j in org:return org[j][0]
 if j in [47,95,118,119,120,161,184,11,20,21,22,23,27,28,29,30,39,40,41,42,50,51,52,53,59,113]:return 'Specific symptom domain'
 if j in [9,48,57,76,77,96,97,98,99,100,101,102,103,104,105,106,133,138,159,175,185,186,188,189,257,258,262,270,272,273,274,275,312,313,342,343,344,354,379,381,382,398,399,400,35,81]:return 'Subtype or content variant'
 return dict(A='Positive manifestation',B='Negative manifestation',C='Positive indicator',D='Negative indicator',E='Uncertain clinical finding',F='Other clinical finding',G='Measurement attribute')[k]
conflicts={
58:('Assessment conventions','Resolved','The SANS interview elicits interrupted thought. EPA rejects a negative reading. WHO defines blocking and P2 gives it as an example. Keep a signal of thought disruption.'),
112:('Assessment conventions','Resolved','PANSS N5 assesses symbolic reasoning. The EPA cognitive reading fits the operational definition despite its negative subscale address.'),
114:('Different clinical definitions','Unresolved','The subjective range criterion includes a broader mix of pleasure and dysphoria in the SDS comparison. No single consensus domain covers it.'),
179:('Assessment conventions','Unresolved','SANS observes hygiene decline. EPA reports weak negative loading. WHO allows inability or unwillingness. Additional evidence of motivation is required.'),
190:('Different clinical contexts','Resolved','DSM describes associated hostility. P7 operationalizes anger and resentment without requiring a psychotic mechanism. Its positive scale address is insufficient.'),
196:('Different clinical contexts','Resolved','DSM cites attenuated personal significance. WHO warns about cultural interpretation and defines referential thinking below delusional intensity. Require contextual assessment.'),
206:('Genuine classification disagreement','Unresolved','SANS rates incongruity, DSM describes an associated finding and EPA reports disorganization loading. WHO separates mismatch from reduction. The appropriate indicator dimension is uncertain.'),
243:('Assessment conventions','Resolved','G7 describes diminished movement and speech. EPA cautions about extrapyramidal and mood causes. No specific motivational deficit is required.'),
268:('Different clinical contexts','Resolved','The childhood paragraph groups sparse speech with disorganization. WHO p. 686 explicitly identifies poverty of speech as negative. Preserve the childhood context as a qualification.'),
282:('Assessment conventions','Resolved','SANS observes conversational gaze. EPA questions its factor loading. DSM still includes reduced gaze in diminished expression. Use only as context-dependent evidence.'),
290:('Genuine classification disagreement','Unresolved','The SANS description separates low information from low output. EPA and BNSS associate information poverty with disorganization. Keep the competing readings visible.'),
334:('Historical terminology and context','Resolved','F20.6 treats withdrawal as observable behavioral change. F20(h) and the EPA example describe consequences. Only withdrawal supporting reduced engagement qualifies as an indicator.'),
348:('Genuine classification disagreement','Unresolved','N7 combines rigidity, repetition and barren thought. EPA relates the item to disorganization. The operational description does not decide which feature is present.')}
assert set(conflicts)==K-J|{j for j in J if I[j][7]=='Yes'}

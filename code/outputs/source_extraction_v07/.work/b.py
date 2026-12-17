from a import *
R['H'][0][2]='PDF 97 (list), 99 (F20 opening)'
R['H'][0][4:6]=['Description',T['H'][99].split('•ami Schizophrenia ')[1].split('. ')[0]+'.']
take('GL10',29,'delusions|hallucinations|disorganized thinking|grossly disorganized or abnormal motor behaviour|negative symptoms|first-rank symptoms|auditory hallucinations|thought withdrawal|insertion|interruption|thought broadcasting|somatic hallucinations|delusional perception|feelings or actions controlled by external agents|affective flattening|diminished emotional expression|avolition|alogia|anhedonia|reduced motivation','Diagnostic discussion','Diagnosis, five features','affective flattening|avolition|alogia|anhedonia')
take('GL10',91,'positive symptoms|hallucinations|conceptual disorganization|delusions|unusual thought content|suspiciousness','Positive','Recommendation 6')
take('GL10',93,'negative symptoms|blunted affect|emotional withdrawal|poor rapport|passive social withdrawal|lack of spontaneity','Negative','Recommendation 6')
take('GL10',94,'depression|drug side effects or interactions|substance use|anxiety|cognitive impairment|neurological disorders','Differential','Recommendation 6')
for n in range(78,83):
 t,q=T['E'][n].split(' : ');put('E',t.replace(' ',''),'Box 1','Negative domain',q)
take('E',79,'consummatory anhedonia|anticipatory anhedonia','Pleasure facet','Box 1','*')
take('E',87,'primary negative symptoms|secondary negative symptoms|social deprivation|substance abuse','Causal distinction','Primary and secondary negative symptoms','primary negative symptoms|secondary negative symptoms')
for n in range(92,98):
 t,q=T['E'][n].split(': ',1);put('E',t,'Box 2','Deficit syndrome',q)
 put('E',t,'Table 3, SDS row '+str(n-91),'SDS comparison',T['E'][n+13])
for n,t,q in [(88,'Deficit Syndrome',89),(115,'persistent negative symptoms',118),(122,'predominant negative symptoms',127),(132,'prominent negative symptoms',133)]:put('E',t,T['E'][n],'Construct',T['E'][q][:380],'Criterion excerpt')
take('E',166,'blunted affect|emotional withdrawal|poor rapport|passive/apathetic social withdrawal|difficulty in abstract thinking|lack of spontaneity and flow of conversation|stereotyped thinking','PANSS discussion','PANSS, N1–N7')
take('E',167,'motor retardation|active social avoidance','Disputed','PANSS, factor discussion')
take('E',170,'deficit of attention|speech content poverty|response latency|inappropriate affect|inattention|blocking|poor eye contact|grooming and hygiene','Disputed','SANS, factor discussion')
take('E',231,'antipsychotic-induced akinesia|amotivation|social withdrawal|delusions of persecution or reference|anhedonia due to depression','Secondary or mimic','Differential, etiological heterogeneity')
take('CON10',44,'primary negative symptoms|depression|drug-induced akinesia|suspicious withdrawal','Causal distinction','Point 5','primary negative symptoms')
take('CON10',43,'secondary negative symptoms|persistent negative symptoms','Trial constructs','Point 5')
take('CON10',56,'blunted affect|alogia|asociality|anhedonia|avolition','Consensus domains','Point 10')
take('CON10',59,'poverty of speech|blunted affect|anhedonia|asociality|avolition','Factor discussion','Point 10, psychometric studies')
for k,i,z in [('AS10',2336066,'affective flattening|alogia|avolition|delusions|hallucinations|anhedonia'),('AS20',3616518,'positive and negative symptoms|general psychopathology'),('AS60',10473315,'auditory hallucinations|delusions')]:
 T[k]={1:re.sub('<.*?>',' ',json.load(open(str(i)+'.json'))['resultList']['result'][0]['abstractText'])}
 take(k,1,z,'Paper abstract','PMID '+str(i)+', abstract')
for n,s in T['AS11'].items():
 for i,t,q in re.findall(r'(\d+)\. (.*?) ((?:The |This |A pattern ).*?) 0 1 2 3 4 5 9',s):put('AS11',t,f'p. {144+n}, V.{i}','Global rating' if 'Global' in t else 'SAPS item',q)
u='Unchanging Facial Expression|Decreased Spontaneous Movements|Paucity of Expressive Gestures|Poor Eye Contact|Affective Nonresponsiveness|Inappropriate Affect|Lack of Vocal Inflections|Global Rating of Affective Flattening|Poverty of Speech|Poverty of Content of Speech|Blocking|Increased Latency of Response|Global Rating of Alogia|Grooming and Hygiene|Impersistence at Work or School|Physical Anergia|Global Rating of Avolition/Apathy|Recreational Interests and Activities|Sexual Interest and Activity|Ability to Feel Intimacy and Closeness|Relationships with Friends and Peers|Global Rating of Anhedonia-Asociality|Social Inattentiveness|Inattentiveness During Mental Status Testing|Global Rating of Attention'.split('|')
v=[r[1].replace('Global Rating of ','Global Rating of Severity of ') if i in (7,20,25) else 'Ideas and Delusions of Reference' if i==14 else r[1] for i,r in enumerate(R['AS11'],1)]
for sec,ts,lo,hi in [('U',u,97,108),('V',v,108,126)]:
 for i,t in enumerate(ts,1):
  for n in range(lo,hi):
   s=T['AS12'][n];m=re.search(r'\b'+str(i)+r'\.? ('+re.escape(t)+r') ',s,re.I)
   if m:
    q=s[m.end():].split(' 0 -')[0].split(' “')[0].split('. ')[0]
    if q.startswith('0 -'):q=q.split(' 3 -')[0]
    if sec=='V' and i==16:q='(question omitted from 3.0 version of DIGS)'
    put('AS12',m[1],f'p. {n}, {sec}.{i}','Global rating' if 'Global' in t else ('SANS item' if sec=='U' else 'SAPS item'),q[:360],'Missing • omitted' if q.startswith('(question') else 'Anchor excerpt' if q.startswith('0 -') else 'Description')
    break
  else:print('missing',sec,i,t)
for p,z in [('P','DELUSIONS|CONCEPTUAL DISORGANIZATION|HALLUCINATORY BEHAVIOR|EXCITEMENT|GRANDIOSITY|SUSPICIOUSNESS / PERSECUTION|HOSTILITY'),('N','BLUNTED AFFECT|EMOTIONAL WITHDRAWAL|POOR RAPPORT|PASSIVE / APATHETIC SOCIAL WITHDRAWAL|DIFFICULTY IN ABSTRACT THINKING|LACK OF SPONTANEITY AND FLOW OF CONVERSATION|STEREOTYPED THINKING'),('G','SOMATIC CONCERN|ANXIETY|GUILT FEELINGS|TENSION|MANNERISMS AND POSTURING|DEPRESSION|MOTOR RETARDATION|UNCOOPERATIVENESS|UNUSUAL THOUGHT CONTENT|DISORIENTATION|POOR ATTENTION|LACK OF JUDGMENT AND INSIGHT|DISTURBANCE OF VOLITION|POOR IMPULSE CONTROL|PREOCCUPATION|ACTIVE SOCIAL AVOIDANCE')]:
 for i,t in enumerate(z.split('|'),1):put('AS21',t,f'PDF 136, Quikscore {p}{i}',{'P':'Positive','N':'Negative','G':'General'}[p])
take('AS30',19,'blunted affect|alogia|asociality|anhedonia|avolition','BNSS domains','Abstract')
for n in range(34,47):
 s=T['AS30'][n];d=['Anhedonia']*3+['Distress']+['Asociality']*2+['Avolition']*2+['Blunted affect']*3+['Alogia']*2
 put('AS30',re.sub('^'+d[n-34]+' ','',s),f'Table 1, row {n-33}'+(' and following paragraph' if n==37 else ''),d[n-34]+' item','which quantifies the absence of distress' if n==37 else '')
for n in range(86,99):
 i,t=T['AS40'][n].split('. ',1);put('AS40',t.rsplit(' ',1)[0],'Table 2, item '+i,'Expression' if n<90 else 'Motivation/pleasure')
take('AS40',83,'expression|motivation/pleasure','Factors','Results, CAINS Structure','*')
take('AS40',82,'vocational past-week pleasure|two vocal expression items','Candidate / redundancy','Results, CAINS Structure')
take('AS40',83,'romantic relationships','Deleted standalone item','Results, CAINS Structure')
for i,t in zip('I II III IV V VI VII VIII'.split(),'hallucinations|delusions|disorganized speech|abnormal psychomotor behavior|negative symptoms|impaired cognition|depression|mania'.split('|')):put('AS50',t,'PDF 4, instructions / '+i,'APA dimension','restricted emotional expression or avolition' if i=='V' else '')
for t in ['restricted emotional expression','avolition']:put('AS50',t,'PDF 4, instructions / V','Negative component')
take('AS61',42,'auditory hallucinations|delusions','Subscale target','Introduction, 17 items')
for n in [*range(81,92),*range(102,108)]:
 i,t=T['AS61'][n].split(' ',1);put('AS61',re.split(r' (?:EMO|PHY|COG|0\.)',t)[0],('Table 2, AHS ' if n<92 else 'Table 3, DS ')+i,('Voice' if n<92 else 'Delusion')+' attribute')
print({k:len(v) for k,v in R.items()})
json.dump(R,open('raw.json','w'))

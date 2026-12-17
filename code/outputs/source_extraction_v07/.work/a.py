import re,json,csv,glob,collections
T={}
for f in glob.glob('*.txt'):
 T[f[:-4]]={int(a):b.strip().replace('- ','-') if f=='D.txt' else b.strip() for l in open(f) if ' ' in l for a,b in [l.split(' ',1)]}
R=collections.defaultdict(list)
def put(k,t,loc,role,q='',status='',code='',note=''):
 R[k].append([k+'-%03d'%(len(R[k])+1),t,loc,role,status or ('Description' if q else 'Missing'),q,code,note])
def take(k,n,terms,role,sec='',defined=''):
 s=T[k][n]
 for z in terms.split('|'):
  m=re.search(r'(?<!\w)'+re.escape(z)+r'(?!\w)',s,re.I)
  if not m:print('miss',k,n,z);continue
  a,b=m.span()
  if k=='D' and n==208 and z=='delusions':a=s.index('Delusions are');b=a+9
  if k=='D' and n==209 and z=='hallucinations':a=s.index('Hallucinations are');b=a+14
  if k=='D' and n==210 and z in ['avolition','diminished emotional expression','alogia','anhedonia','asociality']:a=s.index(z.capitalize()+' ');b=a+len(z)
  if k=='D' and n==209 and z in ['catatonic behavior','grossly disorganized or abnormal motor behavior']:a=s.lower().rindex(z);b=a+len(z)
  if k=='W' and n==180 and z in ['grandiose delusions','delusions of reference','persecutory delusions']:a=s.lower().rindex(z);b=a+len(z)
  i=max(s.rfind('. ',0,a)+2 if '. ' in s[:a] else 0,s.rfind('• ',0,a)+2 if '• ' in s[:a] else 0)
  j=s.find('. ',b)
  q=s[i:j+1 if j!=-1 else None]
  if k=='D' and n==209 and z=='hallucinations':q=s[a:s.index('They may occur')]
  if k=='D' and n==208 and z=='delusions':q=s[a:j+1]
  if k=='W' and n==181:q=re.split(r'(?<=;) [a-g]\) ',s)[sum(x<a for x in [m.start() for m in re.finditer(r'(?<=;) [a-g]\) ',s)])].split('. Note:')[0]
  if k=='H' and n in (100,101,105) and re.search(r'\([a-i]\) ',s[:a]):q=re.split(r'\([a-i]\) ',s[:a])[-1]+re.split(r'\([a-i]\) ',s[a:])[0].split(' Diagnostic guidelines')[0].split(' In uncommunicative')[0]
  if len(q)>480:q=s[max(i,a-145):min(b+210,j+1 if j>b else len(s))]
  if k in ['D','H','W']:sec2=f'PDF {n} '+sec
  else:sec2=sec
  put(k,s[a:b],sec2,role,q.strip(),'Description' if defined=='*' or z in defined.split('|') else 'Missing • context only')
take('D',208,'delusions|persecutory delusions|referential delusions|grandiose delusions|erotomanic delusions|nihilistic delusions|somatic delusions|bizarre delusion|nonbizarre delusion|thought withdrawal|thought insertion|delusions of control','Delusional phenomena','Key features','*')
take('D',209,'hallucinations|auditory hallucinations|hypnagogic|hypnopompic','Perception and sleep boundaries','Key features','*')
take('D',209,'disorganized thinking|formal thought disorder|derailment|loose associations|tangentiality|incoherence|word salad','Thought and speech','Key features','*')
take('D',209,'grossly disorganized or abnormal motor behavior|childlike “silliness”|unpredictable agitation|catatonic behavior|negativism|maintaining a rigid, inappropriate or bizarre posture|mutism|stupor','Motor and behavioral','Key features','catatonic behavior|negativism|grossly disorganized or abnormal motor behavior')
take('D',210,'catatonic excitement|repeated stereotyped movements|staring|grimacing|echoing of speech','Motor and behavioral','Key features','catatonic excitement')
take('D',210,'diminished emotional expression|avolition|alogia|anhedonia|asociality|reduction in the frequency of engaging in pleasurable activity','Negative','Key features','*')
take('D',223,'delusions|hallucinations|disorganized speech|grossly disorganized or catatonic behavior|negative symptoms|diminished emotional expression|avolition','Schizophrenia criterion','Criterion A')
take('D',226,'unusual or odd beliefs|ideas of reference|magical thinking|unusual perceptual experiences|sensing the presence of an unseen person|generally understandable but vague|mumbling in public|withdrawn from previous routines','Prodromal or residual','Diagnostic features')
take('D',226,'inappropriate affect|dysphoric mood|depression|anxiety|anger|disturbed sleep pattern|lack of interest in eating|food refusal|depersonalization|derealization|somatic concerns|phobias|cognitive deficits|declarative memory|working memory|language function|executive functions|slower processing speed|sensory processing|inhibitory capacity|reductions in attention|social cognition deficits|anosognosia|hostility|aggression','Associated','Schizophrenia','inappropriate affect|dysphoric mood|disturbed sleep pattern|anosognosia|social cognition deficits')
for n,c,t in [(179,'6A20','Schizophrenia'),(209,'6A25.0','Positive symptoms'),(209,'6A25.1','Negative symptoms'),(209,'6A25.4','Psychomotor symptoms')]:put('W',t,f'PDF {n}, p. {n-18}','Official ICD label',code=c)
take('W',180,'persistent delusions|grandiose delusions|delusions of reference|persecutory delusions|persistent hallucinations','Narrative criteria','6A20 a–b')
take('W',181,'disorganized thinking|formal thought disorder|tangentiality|loose associations|irrelevant speech|neologisms|word salad|experiences of influence, passivity or control|being placed in one’s mind|withdrawn from one’s mind|thoughts are being broadcast to others','Narrative criteria','6A20 c–d','disorganized thinking|word salad|experiences of influence, passivity or control')
take('W',181,'negative symptoms|affective flattening|alogia|paucity of speech|avolition|asociality|anhedonia','Negative narrative','6A20 e')
take('W',181,'grossly disorganized behaviour|unpredictable or inappropriate emotional responses|psychomotor disturbances|catatonic restlessness or agitation|posturing|waxy flexibility|negativism|mutism|stupor','Narrative criteria','6A20 f–g','grossly disorganized behaviour')
take('W',184,'loss of interest in work or social activities|neglect of personal appearance or hygiene|inversion of the sleep cycle|attenuated psychotic symptoms|anxiety/agitation|depressive symptoms|significant distress','Related narrative','6A20 additional features')
take('W',211,'delusions|hallucinations|verbal auditory hallucinations|disorganized thinking|formal thought disorder|loose associations|thought derailment|incoherence|disorganized behaviour|experiences of passivity and control','Positive narrative','6A25.0','disorganized behaviour|experiences of passivity and control|disorganized thinking')
take('W',211,'abnormal psychomotor behaviour|catatonic restlessness or agitation|waxy flexibility|negativism','Separate motor domain','6A25.0 boundary')
take('W',212,'constricted, blunted or flat affect|alogia|paucity of speech|avolition|asociality|anhedonia','Negative narrative','6A25.1','avolition|asociality|anhedonia')
take('W',212,'depression|understimulating environment|socially isolated due to fear of harm|withdrawal effects|catatonic mutism','Differential narrative','6A25.1 boundary')
for n,c,t in [(99,'F20','Schizophrenia'),(102,'F20.0','Paranoid schizophrenia'),(103,'F20.1','Hebephrenic schizophrenia'),(104,'F20.2','Catatonic schizophrenia'),(105,'F20.3','Undifferentiated schizophrenia'),(106,'F20.4','Post-schizophrenic depression'),(107,'F20.5','Residual schizophrenia'),(108,'F20.6','Simple schizophrenia'),(108,'F20.8','Other schizophrenia'),(108,'F20.9','Schizophrenia, unspecified')]:
 s=T['H'][n];a=s.find(c+' '+t)
 if a<0:print('label',t)
 put('H',t,f'PDF {n}, p. {n-13}','Official ICD label',s[a+len(c+t)+2:].split('. ')[0]+'.' if a>=0 and n!=108 or c=='F20.6' else '',code=c)
for n,c,z in [
(99,'F20','explanatory delusions|colours or sounds may seem unduly vivid or altered in quality|perplexity'),
(100,'F20','ambivalence|disturbance of volition|inertia|catatonia|thought echo|thought insertion|withdrawal|thought broadcasting|delusions of control, influence, or passivity|delusional perception|hallucinatory voices giving a running commentary|discussing the patient among themselves|hallucinatory voices coming from some part of the body|persistent delusions|superhuman powers and abilities|persistent hallucinations|fleeting or half-formed delusions|persistent over-valued ideas|breaks or interpolations in the train of thought|incoherence|irrelevant speech|neologisms'),
(101,'F20','catatonic behaviour|excitement|posturing|waxy flexibility|negativism|mutism|stupor|marked apathy|paucity of speech|blunting or incongruity of emotional responses|social withdrawal|lowering of social performance|loss of interest|aimlessness|idleness|a self-absorbed attitude'),
(102,'F20.0','delusions of persecution|reference|exalted birth|special mission|bodily change|jealousy|hallucinatory voices that threaten the patient|give commands|auditory hallucinations without verbal form|hallucinations of smell or taste|sexual or other bodily sensations|visual hallucinations'),
(103,'F20.0','irritability|sudden anger|fearfulness|suspicion|blunting of affect|impaired volition'),
(103,'F20.1','behaviour irresponsible and unpredictable|mannerisms|giggling|self-absorbed smiling|grimaces|pranks|hypochondriacal complaints|reiterated phrases|speech rambling and incoherent|tendency to remain solitary'),
(104,'F20.1','flattening of affect|loss of volition|thought disorder|aimless and empty of purpose'),
(105,'F20.2','stupor|mutism|excitement|posturing|negativism|rigidity|waxy flexibility|command automatism|perseveration of words and phrases'),
(107,'F20.5','psychomotor slowing|underactivity|blunting of affect|passivity and lack of initiative|poverty of quantity or content of speech|poor nonverbal communication|poor self-care and social performance'),
(108,'F20.6','marked loss of interest|idleness|social withdrawal')]:take('H',n,z,'Historical narrative',c,'stupor|excitement|posturing|negativism|rigidity|waxy flexibility|command automatism' if n==105 else '')

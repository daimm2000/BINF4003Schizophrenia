from b import *
take('D',208,'religious','Delusional theme','Key features')
take('D',224,'odd beliefs|unusual perceptual experiences','Attenuated','Criterion C')
take('D',225,'avolition|mild or subthreshold forms of hallucinations or delusions','Diagnostic discussion','Diagnostic features','avolition')
take('D',227,'neurological soft signs|impairments in motor coordination|sensory integration|motor sequencing of complex movements|left-right confusion|disinhibition of associated movements','Associated signs','Associated features')
take('D',228,'visual hallucinations','Development','Childhood')
take('D',229,'command|abusive|religious','Hallucination content','Culture')
take('D',230,'pseudo-hallucinations|overvalued ideas|suicidal ideation|command hallucinations to harm oneself or others','Boundary or risk','Schizophrenia')
take('W',180,'pseudo-hallucinations|overvalued ideas|dissociative experiences related to trauma|ideas of reference','Cultural differential','General considerations')
take('W',185,'odd behaviour|change in affect|loose associations|illogical thinking|paucity of speech|disorganized thinking','Childhood narrative','6A20 development')
take('H',99,'inappropriate or blunted affect|distortions of thinking and perception','Historical narrative','F20')
take('H',104,'hyperkinesis|automatic obedience|constrained attitudes and postures|violent excitement|dream-like (oneiroid) state|vivid scenic hallucinations','Historical narrative','F20.2')
take('H',108,'oddities of conduct|decline in total performance|blunting of affect|loss of volition|social impoverishment|vagrancy|self-absorbed|idle|aimless','Historical narrative','F20.6')
take('GL10',99,'delusions and hallucinations with content related to suicide','Risk content','Recommendation 7')
take('GL10',107,'aggressive or psychotic ideas','Risk content','Recommendation 8')
take('CON10',36,'cognitive impairments','Distinct domain','Point 2')
take('CON10',39,'negative symptoms','Domain','Point 3','*')
take('AS30',29,'anticipatory and consummatory aspects of anhedonia|internal experience and behavior|poverty of content of speech|attention','Design boundaries','Scale development, principles 5–7')
take('E',190,'lack of “distress”','Disputed BNSS indicator','BNSS discussion')
take('E',146,'Affective Flattening or Blunting|Alogia|Avolition-Apathy|Anhedonia-Asociality','SANS subscale discussion','Summary score recommendation')
for r in R['E']:
 if r[2]=='PANSS, N1–N7':r[-1]='The authors associate N5 with cognition and N7 with thought disorganization.' if r[1] in ['difficulty in abstract thinking','stereotyped thinking'] else 'Listed for a negative symptom summary score.'
for i in [1,2,3]:
 r=R['W'][i];n=[0,211,212,211][i];r[5]=T['W'][n].split(['','Positive symptoms include','Negative symptoms include','Abnormal psychomotor behaviour'][i],1)[1].split('. ')[0]
 r[5]=['','Positive symptoms include','Negative symptoms include','Abnormal psychomotor behaviour'][i]+r[5]+'.';r[2]+=f', PDF {n}';r[4]='Domain description' if i<3 else 'Boundary'
R['W'][0][5]=T['W'][180].split('Essential (required) features ')[1].split(' a)')[0];R['W'][0][2]+=', PDF 180–181';R['W'][0][4]='Criterion excerpt'
R['D'][13][5]=T['D'][209].split('Auditory hallucinations are')[1].split('. ')[0];R['D'][13][5]='Auditory hallucinations are'+R['D'][13][5]+'.'
R['D'][7][5]='Delusions are deemed bizarre'+T['D'][208].split('Delusions are deemed bizarre')[1].split('. ')[0]+'.'
R['GL10'][4][4:6]=['Description','Negative symptoms, although less prominent during the acute phase, reflect reductions in previous levels of behaviour or drive.']
for i in [15,16,17,18,19]:
 r=R['GL10'][i-1];r[5]=T['GL10'][29].split('These include affective')[1].split('. ')[0];r[5]='These include affective'+r[5]+'.';r[4]='Description'
for r in R['AS12']:
 if r[5].startswith('0 -'):r[4]='Anchor excerpt'
for r in R['AS61'][2:]:r[-1]='Rating attribute only.'
for r in R['H']:
 if r[1]=='withdrawal':r[-1]='The shared noun is thought.'
for i in [8,9]:R['GL10'][i][-1]='The shared noun is thought.'
for r in R['W'][4:9]:r[5]=T['W'][180].split('below: a) ')[1].split(' 6A20')[0]
for r in R['AS11']:
 if r[1]=='Delusions of Mind Reading':r[-1]='Present on form. Manual V.16 says the question was omitted.'
json.dump(R,open('raw.json','w'))

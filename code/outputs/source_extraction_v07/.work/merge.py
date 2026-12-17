import json,csv,collections,re
R=json.load(open('raw.json'))
meta={}
for i,r in enumerate(list(csv.reader(open('../../source_terms_v06/source_log.csv')))[1:]):
 for j,url in enumerate(r[3].split(' | ')):
  k=['D','W','H','GL10','E','CON10'][i] if i<6 else r[0]+str(j)
  meta[k]=[r[0],r[2],url.split('#')[0]]
names=['DSM-5-TR, APA 2022','ICD-11 CDDR, WHO 2024','ICD-10 CDDG, WHO 1992','Canadian assessment guideline, 2017','EPA assessment guidance, 2021','NIMH-MATRICS consensus, 2006','Andreasen, 1990','DIGS 3.0 SAPS form, 3 Nov 1999','DIGS 3.0 reference manual, 7 Dec 1999','Kay et al., PANSS 1987','Saudi MOH v1, Dec 2021, PANSS','Kirkpatrick et al., BNSS 2011','Kring et al., CAINS 2013','APA psychosis dimensions, 2018 update','Haddock et al., PSYRATS 1999','PSYRATS multisite study, 2014']
scope=['Key features and schizophrenia. PDF page numbers start at 1. No adjacent diagnoses.','Schizophrenia, positive and negative specifiers and motor boundary. Codes identify CDDR headings.','F20 and historical subtypes. Scan has line breaks and hyphenation. F20 heading checked against block list.','Diagnosis and recommendations 6–8. Risk content separately identified.','JATS body, boxes and comparison tables. Supplementary e-tables not independently verified.','Full article. Consensus points and factor discussion.','Europe PMC abstract truncated at 400 words. No full paper.','V.1–34. Adaptation. Original standalone SAPS edition unverified.','U.1–25 and V.1–34. Separate from form. V.16 records omission. Anchor excerpts where appropriate.','Europe PMC abstract only. No item list there.','Quikscore reproduction, PDF 136. Scan quality limits punctuation. Original PANSS manual unavailable.','Article and Table 1. No separate rating manual verified. Distress measures absence.','Article, Table 2 and deletion discussion. Original table numbering retained. Separate interview form unverified.','Four-page form. Wording from instructions on PDF 4. Item numbers on PDF 2–3.','Europe PMC abstract only. Original questionnaire and full article unverified.','Article and Tables 2–3. Attribute rows describe different targets.']
for k,n,s in zip(meta,names,scope):meta[k][1]=n;meta[k].append(s)
for k,u in zip(['W','H','E'],['https://www.who.int/publications/i/item/9789240077263','https://iris.who.int/handle/10665/37958','https://doi.org/10.1192/j.eurpsy.2021.11']):meta[k][2]=u
rows={r[0]:r for vs in R.values() for r in vs}
for r in rows.values():
 r[2]=r[2].replace('Table 3, SDS','JATS tab3, SDS').replace('Summary score recommendation','JATS tab11')
 r[4]=r[4].replace(' • ', ', ')
 if r[0]=='E-016':r[7]='Box 2 includes information conveyed. The SDS comparison excludes content poverty.'
 if r[0]=='AS30-009':r[7]='Higher symptom burden concerns absent distress.'
 if r[0]=='AS12-041':r[7]='No administered item assumed.'
 if r[0]=='GL10-018':r[7]='The definition refers to thought or its content.'
 if r[0]=='D-097':r[7]='Hallucination content.'
 if r[0]=='D-083':r[7]='Delusional theme.'
 if r[0]=='E-052':r[7]='This row refers to a SANS subscale.'
 if r[0] in ['D-095','D-096','D-097']:r[5]='the specific content of the delusions (e.g., persecutory, grandiose, somatic) and hallucinations (e.g., command, abusive, religious)'
 if r[0]=='AS12-015':r[4]='Examples'
def norm(t):return re.sub(r' */ *','/',t.lower().replace('behaviour','behavior'))
key={i:norm(r[1]) for i,r in rows.items()}
why={}
def group(ids,label,reason):
 for i in ids.split():key[i]=label
 why[label]=reason
group('H-020 GL10-008 D-010 AS11-019 AS12-044 W-019','thought withdrawal','Thoughts are taken from the mind by an outside agent.')
group('GL10-009 D-011 AS11-018 AS12-043 W-018 H-019','thought insertion','Thoughts are experienced as placed into the mind by someone else.')
group('W-020 GL10-011 H-021 AS11-017 AS12-042','thought broadcasting','Thoughts become accessible to others through broadcasting.')
group('D-003 AS11-014 W-007 H-053','delusions of reference','Ordinary events or remarks have personal reference at delusional intensity.')
group('D-002 W-008 AS11-008 AS12-033 H-052','persecutory delusions','Delusional belief that others are targeting the person.')
group('GL10-014 D-012 AS11-015 AS12-040','delusions of control','An outside force controls actions or subjective experience.')
group('D-039 W-023 W-059 W-024 W-060 W-077 H-044 AS12-009 CON10-012 E-017','paucity of speech','Reduced verbal output. The comparison row explicitly excludes poverty of content.')
group('GL10-018','alogia (thought or content)','')
group('E-016','poverty of speech (words and information)','')
group('E-005','alogia (quantity and elaboration)','')
group('E-052','alogia (SANS summary)','')
group('E-002','anhedonia (current and anticipated)','')
group('E-003','asociality (reduced social drive and interaction)','')
group('D-041','asociality (apparent lack of interest)','')
group('W-026 W-062','asociality (engagement and interest)','Same ICD-11 construct in the criterion and dimension.')
group('D-040 GL10-019','anhedonia (reduced pleasure capacity)','Both descriptions specify reduced capacity for pleasure.')
group('W-027 W-063','anhedonia (inability to experience pleasure)','The ICD dimension specifies inability to enjoy normally pleasurable activities.')
group('D-038 D-049 D-086 GL10-017 E-001','avolition (motivated activity)','Less self-initiated goal-directed activity. EPA also describes persistence.')
group('W-025 W-061','avolition (lack of drive)','The ICD dimension specifies drive to pursue goals.')
group('H-037 H-086 D-032','catatonic excitement','Purposeless motor activation in a catatonic context.')
group('H-053 D-003 AS11-014 W-007','delusions of reference','Delusional attribution of personal significance to events.')
group('AS12-039','ideas and delusions of reference','')
group('W-050 D-019 AS11-026 AS12-051','derailment','The train of speech slips from one topic to another.')
group('AS12-010 AS30-021 E-038','poverty of content of speech','Reduced information conveyed despite speech production.')
group('AS11-007 AS12-032','global rating of hallucinations','Corresponding DIGS global rating V.7.')
group('AS11-020 AS12-045','global rating of delusions','Corresponding DIGS global rating V.20.')
group('AS11-025 AS12-050','global rating of bizarre behavior','Corresponding DIGS global rating V.25.')
group('AS12-041','mind reading (omission notice)','')
group('D-083 AS11-012 AS12-037','religious delusions','The religious theme occurs in a delusional context.')
group('D-095 H-059','command hallucinations','Voices issue commands without a specific action required by the label.')
group('D-096','abusive hallucination content','')
group('D-097','religious hallucination content','')
group('H-024 AS11-002 AS12-027','voices commenting','A running commentary on the person’s actions or thoughts.')
group('H-057 AS11-009 AS12-034','delusions of jealousy','Jealousy as the theme of a delusion.')
group('H-091 H-106','automatic obedience','Automatic compliance with instructions.')
group('H-068 H-095 H-113 E-028 AS21-008 GL10-028 AS30-001 CON10-007 CON10-013 E-004','blunted affect','Reduced outward affective expression. Rating thresholds remain source-specific.')
for i,r in rows.items():
 if r[6]:key[i]=r[6]+' '+r[1]
 if i.startswith('AS61') and 'attribute' in r[3]:key[i]=r[3].split()[0].lower()+' / '+key[i]
 if key[i]=='negative symptoms':key[i]+=' ('+i.split('-')[0]+')'
 if key[i] in ['alogia','anhedonia','asociality','avolition']:key[i]+=' (domain label only)'
 if i.startswith('AS21'):key[i]=key[i].replace(' and flow',' and flow')
for i in ['H-106','H-113','W-073','D-032','AS30-021','D-095','D-096','D-097']:print(i,rows[i][1])
g=collections.defaultdict(list)
for i,t in key.items():g[t].append(i)
for t,ids in g.items():
 if len(ids)>1:print(t,','.join(ids))

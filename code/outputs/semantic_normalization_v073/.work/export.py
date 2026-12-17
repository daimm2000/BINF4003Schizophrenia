from data import *
out={}
def sheet(k,title,w,h,rows):
 assert len(w)==len(h.split('|')) and all(len(r)==len(w) for r in rows),k
 out[k]=[title,w,[h.split('|')]+rows]
counts=collections.Counter(x[3] for x in dec)
assert counts==dict(RETAIN=62,RETAIN_INDICATOR=57,MERGE=5,SYNONYM=10,SOURCE_VARIANT=22,SPLIT=11,ATTRIBUTE=18,DEFER=1)
summary=[[k,counts[k],counts[k]/186,counts[k] if k.startswith('RETAIN') else 7 if k=='SPLIT' else 0,n] for k,n in zip(dict.fromkeys(actions.values()),[
'Independent symptom domains, forms and manifestations.',
'Independent indicators, including neutral assessment channels.',
'Equivalent targets with no additional clinical distinction.',
'Alternative terms accepted only in the recorded sense.',
'Definition or assessment differences retained with their sources.',
'Seven new concepts. All other endpoints already have independent entries.',
'Qualifiers add no concepts. C046 has no specific host.',
'C366 remains outside the accepted inventory.'])]
summary.append(['Total',186,1,126,'119 independent entries plus seven new split endpoints.'])
sheet('Summary','Schizophrenia semantic normalization    v0.7.3',[32,16,16,19,73],'Primary decision|Entries|Entry share|Concepts added|Interpretation',summary)
h='Entry ID|Reviewed English term|Prior category|Primary decision|Concept IDs|Concept mapping|Clinical and semantic rationale|Prior definition|Mapped evidence status|Accepted alternative|Qualifier|Original terms|Previous index|Source record IDs|Source locations|Prior limitations|Human reviewer decision'
w=[14,38,14,24,23,44,64,18,39,30,40,37,36,22,83,48,20]
sheet('All 186 Entry Decisions','One primary decision per retained entry',w,h,dec)
ih='Concept ID|Preferred clinical term|Category|Concept type|Original entry IDs|Accepted synonyms and lexical variants|Preferred term provenance|Definition status|Semantic boundary|Normalization rationale|Human reviewer decision|Source terms by record|Original definitions • excerpt IDs|Supplementary definitions • excerpt IDs|Source locations|Evidence limitations or disagreement|Evidence IDs'
iw=[15,39,14,29,27,31,29,34,53,60,22,52,80,78,87,51,31]
for n,t,letters in [('Normalized Concept Inventory','Distinct clinical concepts','ABCD'),('Positive Clinical Phenomena','Positive symptom domains and manifestations','A'),('Negative Clinical Phenomena','Negative symptom domains and manifestations','B'),('Clinical Indicators','Clinical indicators and observation channels','CD')]:
 sheet(n,t,iw,ih,[r for r in inventory if r[2] in letters])
log=[]
for j,(k,ts,reason,syn) in m.items():
 if k not in 'MS':continue
 t=ts[0]
 kind='Exact item label' if j in [144,155] else 'Equivalent observation target' if k=='M' else 'Lexical variant' if j in [158,199,203,318] else 'Scoped clinical synonym'
 log.append([cid(j),R[j][3],actions[k],kind,N[t],terms[t],syn or '—',reason,refs(j),refs(t)])
sheet('Merge and Synonym Log','Equivalences and their scope',[13,35,16,27,15,34,28,59,75,76],'Entry ID|Prior term|Decision|Equivalence type|Concept ID|Preferred term|Accepted wording|Boundary and reason|Incoming citations|Comparison citations',log)
sheet('Compound Concept Splits','Compound review including expressions kept together',[14,40,23,46,64,37,80,30],'Entry ID|Original wording|Primary decision|Endpoints or host|Basis for treatment|Additional qualifier|Citations|Source records',comp)
sheet('Attribute Conversion Log','Primary attribute decisions and secondary qualifiers',[14,45,43,45,24,61,80],'Entry ID|Original wording|Attribute retained|Host or scope|Primary decision|Reason|Citation',attr)
variants=[]
for j,(k,ts,reason,_) in m.items():
 if k!='V' and j not in [11,20,28,40,50,59,98,110,113,136,158,228,257,268,317,383]:continue
 for u in src(j):
  r=S[u];variants.append([cid(j),u,actions[k],labels(route(j,u)),r[3],r[5],r[11],r[9],reason,join(bound.get(t) for t in ts) or 'Interpret within this source only.'])
sheet('Source-Specific Variants','Construct comparisons including independent and synonym comparators',[14,17,23,42,34,54,75,40,59,53],'Entry ID|Record|Decision|Clinical mapping|Verified term|Source citation|Source excerpt|Source classification|Reconciliation|Disagreement or scope',variants)
sheet('Definition Evidence','Full inherited excerpts with concept-specific use restrictions',[14,14,24,34,17,26,26,60,96,23,18],'Evidence ID|Entry ID|Concept IDs|Permitted interpretation|Record or document|Origin|Evidence type|Citation|Verbatim evidence as supplied in v0.7.2|Earlier status|v0.7.2 use',ev)
sheet('Potential Semantic Relations','Potential Semantic Relationships',[14,36,30,14,37,62,37],'Concept 1|Term 1|Relationship candidate|Concept 2|Term 2|Basis and limits|Evidence entry IDs',rel)
un=[]
for x in a['All 277 Entry Reviews']:
 if x[6] not in 'EH' and x[0]!='C366':continue
 un.append([x[0],{'E':'Prior deferral','H':'Organizational reference'}.get(x[6],'New semantic deferral'),x[3],x[6],m[366][2] if x[0]=='C366' else x[9],x[10],x[22],x[1],x[24],x[13],x[16],None])
un.sort(key=lambda r:({'New semantic deferral':0,'Prior deferral':1,'Organizational reference':2}[r[1]],r[0]))
sheet('Unresolved Concepts','One new deferral, 40 previous deferrals and 36 separate organizational references',[14,30,38,14,57,53,33,34,26,77,70,20],'Entry ID|Reference set|Previous name|v0.7.2|Reason or previous review|Limitations|Organizational role|Original wording|Record IDs|Locations|Prior excerpt|Human reviewer decision',un)
sheet('Source Traceability','Record-level routing for the 186 reviewed entries',[14,16,23,22,44,36,36,56,46,80,80,33,15,17,17,49,15,15,15,31,31,25,36],'Entry ID|Record ID|Decision|Mapped IDs|Record-specific targets|v0.7 term|Verified term|Citation|Source interpretation|Verified excerpt|Original v0.7 excerpt|Original locator|ICD code|Source group|Document ID|Document path or URL|v0.7.1 record|v0.7.1 entry|v0.7.2 entry|Context|Stance|Evidence type|Editorial note',trace)
categoryrows=[['Category','Entries','Concepts','Net change','Coverage']]+[[x,sum(v[6]==x for v in R.values()),list(cat.values()).count(x),list(cat.values()).count(x)-sum(v[6]==x for v in R.values()),t] for x,t in zip('ABCD',['Positive symptom phenomena','Negative symptom phenomena','Positive symptom indicators','Negative symptom indicators'])]
notes=[
'186 − 5 merges − 10 synonyms − 22 source variants − 11 split entries − 18 attribute entries − 1 deferral = 119 independent entries. Adding seven distinct new endpoints yields 126.',
'The 11 splits have 23 endpoints before removing repeats. Only command hallucinations, command auditory hallucinations, constricted affect, flat affect, delusion of being controlled, gustatory hallucinations and tactile hallucinations add IDs.',
'The four category counts reflect destination concepts. A split can cross categories. The attribute log also includes five secondary annotations. Do not subtract them again.',
'120 entries had direct evidence and 66 had context only. At concept level, 67 have original or same-document definitions, 22 have supplementary definitions only and 37 have context only.',
'Of the 66, C199, C203, C264 and C318 have scoped synonym links to defined targets. C053, C099 and C231 are variant links only. No source gains a definition from a different instrument.',
'Use Concept ID to follow the inventory into decisions, then Entry ID and Record ID to locate original passages. Definition Evidence contains all 648 supplied evidence rows. Inventory excerpts are selected and may be shortened.',
'The two grade-specific senses of blunting and broader flattening are discussed in the variant log. WHO p. 689 defines three grades. Generic flattening alone does not demonstrate near absence.',
'Preferred wording is distinct from source authority. Clinical source terms also appear in definitions or headings. Normalized forms restore an implied noun or standardize spelling. Research labels are editorial.',
'The relationship sheet records hypotheses only. Its tab name is shortened for the Excel limit. Unresolved Concepts separates C366 from the 40 prior deferrals and 36 organizational records.',
'The scope ledger below retains all 405 IDs. The 143 prior exclusions were not reviewed. Only the 186 retained entries contribute to normalization. No final definitions or hierarchy were constructed.']
notes[6]='WHO p. 689 distinguishes three grades of expression loss. Generic flattening alone does not demonstrate near absence. The variant log records differences between the graded and broad uses of blunting.'
ledger=[['Entry ID','v0.7.2','Scope','Concept IDs','Original index and record IDs']]
for x in c['Inventory']:
 j=int(x[0][1:]);k=R[j][6] if j in R else next((v[6] for v in a['All 277 Entry Reviews'] if v[0]==x[0]),prev[x[0]][2])
 ledger.append([x[0],k,'Reviewed' if j in R else 'Reference' if k in 'EH' else 'Excluded',ids(m[j][1]) if j in R and m[j][1] else '—',x[1]+'\n'+x[4]])
extras={'Category distribution':categoryrows,'Scope ledger':ledger,'Entry concept mapping':[['Entry ID','Primary decision','Concept ID','Preferred term','Category','Source IDs','Reason']]+mapping,'Review notes':[['Note']]+[[x] for x in notes],'Prior deferrals':[out['Unresolved Concepts'][2][0]]+un[1:41],'Organizational references':[out['Unresolved Concepts'][2][0]]+un[41:],'Source register':[['Document','Group','Edition','Reference','Coverage']]+[x[:5] for x in a['Source References'][:19]]}
json.dump([out,categoryrows,ledger,notes],open('data.json','w'))
tables={k.replace('Potential Semantic Relations','Potential Semantic Relationships'):v[2] for k,v in out.items()}|extras
root=Path('..');csvdir=root/'csv';csvdir.mkdir(exist_ok=True)
result={}
for i,(k,arr) in enumerate(tables.items(),1):
 result[k]=[dict(zip(arr[0],x)) for x in arr[1:]]
 with open(csvdir/(f'{i:02}_'+k.replace(' ','_')+'.csv'),'w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(arr)
json.dump(result,open(root/'Schizophrenia_v073.json','w'),ensure_ascii=False,indent=2)
with zipfile.ZipFile(root/'Schizophrenia_v073_CSV.zip','w',zipfile.ZIP_DEFLATED) as z:
 for path in sorted(csvdir.glob('*.csv')):z.write(path,path.name)
print(categoryrows, sum(len(m[j][1]) for j in m if m[j][0]=='X'))
print([(n,len(v[2])-1) for n,v in out.items()])

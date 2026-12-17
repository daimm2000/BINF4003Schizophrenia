from make import *
out={}
def sheet(k,title,w,h,a):
 a=[h.split('|')]+a
 assert all(len(x)==len(w) for x in a),k
 out[k]=[title,w,a]
catnames=['Positive phenomena','Negative phenomena','Positive indicators','Negative indicators','Further review','Other clinical phenomena','Non-symptom information','Organizational concepts']
summary=[]
for x,t in zip('ABCDEFGH',catnames):
 a=sum(r[5]==x for r in allrev);b=sum(r[6]==x for r in allrev);c=sum(r[3]==x for r in track)
 summary.append([x,t,a,b,b/277,c,c/405,c-b])
summary.append(['Total','All categories',277,277,1,405,1,128])
sheet('Summary','Schizophrenia candidate review    v0.7.2',[16,37,16,16,16,17,16,18],'Category|Clinical scope|Prior 277|Revised 277|Share of 277|Revised 405|Share of 405|Outside 277',summary)
h='Entry ID|Original source terms|Previous editorial name|Recommended clinical name|Naming decision|Prior|Revised|Recommendation|Clinical concept type|Clinical justification|Evidence limitations|Human reviewer decision|Verified wording by record|Verified source locations|Clinical context and use|Original source classification|Original evidence excerpt (selected record)|Excerpt evidence type|Same-document definition and citation|Supplementary definition and citation|Additional context references|Naming rationale|Organizational use|Conflict status|Source row IDs'
w=[14,35,34,37,17,11,12,20,27,61,50,23,46,82,62,72,79,26,78,85,56,44,34,21,31]
def view(k,title,a):sheet(k,title,w,h,a)
view('All 277 Entry Reviews','Clinical review of the 277 selected entries',allrev)
sheet('Original Source Verification','Original wording and context    449 review records and 6 conflict-only records',[14,15,34,34,28,52,27,32,31,43,26,83,34,80,27,13,17,17,16,15,18,36,51],'Entry ID|Record ID|Prior source term|Verified wording|Verification result|Verified citation|Form|Source stance|Source context|Source classification|Evidence type|Verified supporting excerpt|Prior locator|Prior excerpt|Prior status|ICD code|Source list ID|Document ID|Prior record category|Project category|Scope|Prior editorial note|Document link',orig)
view('Retained Concept Review','Review of 191 previously retained entries',[a for a in allrev if a[5] in 'ABCD'])
view('Ambiguous Concept Decisions','Decisions for the 53 previously ambiguous entries',[a for a in allrev if a[5]=='E'])
view('Organizational Concept Review','Roles of 33 organizational concepts',[a for a in allrev if a[5]=='H'])
sheet('All 13 Source Conflicts','Conflicts across the original records    8 resolved and 5 open',[14,35,12,12,18,34,63,65,70,78,32,55,18,22],'Entry ID|Original terms|Prior|Project|Status|Nature of difference|Clinical comparison and basis|Source wording and classification|Prior source interpretation|Original locations|Prior source votes|Additional references|Scope|Human reviewer decision',cf)
sheet('Definition Evidence','Original evidence and additional definition checks',[13,16,27,27,55,94,25,20,19],'Entry ID|Record or document|Evidence origin|Evidence type|Precise reference|Original excerpt|Previous status|Use|Scope',de)
sheet('Naming Corrections','Editorial changes    corrections and clarifications shown separately',[13,36,40,19,48,38,54,78,56,22],'Entry ID|Previous name|Recommendation|Action|Naming basis|Original terms|Verified wording|Location|Clinical interpretation|Human reviewer decision',nm)
view('Classification Changes','Changed categories only',[a for a in allrev if a[5]!=a[6]])
view('Unresolved Concepts','Entries awaiting additional clinical evidence',[a for a in allrev if a[6]=='E'])
refs=[]
for k,sid,title,count,access,url in old['Access']:
 gap={'AS21':'Image-only Quikscore p. 136 checked visually. Low resolution leaves spacing and punctuation uncertain.','AS40':'Results and Table 2 verified. The separately retrieved manual uses final numbering.','AS30':'Article and tables verified. Standalone manual unavailable through the supplementary archive.','AS50':'Form and instructions checked in web PDF. Direct local download blocked.','CON10':'Full article, points 3, 5 and 10 and discussion.','E':'Original JATS including Boxes 1–6, tab3 and tab11.','AS12':'U and V items checked in the reference manual. The V.16 omission differs from the form.'}.get(k,access)
 refs.append([k,sid,title,url,gap,sum(r[17]==k and r[20]=='Full review' for r in orig),sum(r[17]==k and r[20]=='Conflict only' for r in orig),count])
for k,t,u,g in [('P','PANSS Rating Criteria, undated reproduction','https://lmscontent.embanet.com/MVU/NURS665/documents/MVU_NURS665_PANSS.pdf','Definitions and rating anchors, PDF 4–13. Separate from the 2021 Quikscore and the 1987 abstract. Publication year not verified.'),('C','Blanchard et al., CAINS v1.0 manual, 2012','https://esilab.berkeley.edu/wp-content/uploads/2017/12/CAINS-manual.pdf','Final 13-item manual. Functional matches are identified by heading and item number. Item 2 includes romantic relationships.'),('FR','Townsend & De Giorgi, BJPsych Advances 2019','https://doi.org/10.1192/bja.2019.51','Table 1, p. 338. First-rank symptom definitions and illustrative phenomena.')]:refs.append([k,'Additional',t,u,g,0,0,0])
sheet('Source References','Document register and 405-entry scope ledger',[15,37,34,53,48,32,36,22],'Document|Source list|Edition or document|Reference|Access and interpretation|Records in 277|Conflict only|All v0.7 records',refs)
# The ledger includes every original ID, including excluded entries.
ledger=[['Entry ID','Previous index wording','Prior category','Project category','Review scope','Original record IDs','Source terms','Prior decision','Current decision','Conflict in v0.7.1']]+track
def pair(label,amt,note):return [label,str(amt),note]
counts=[
pair('Terms and locations',len(J),'All associated records located for each entry. This includes 20 Quikscore rows with scan limitations across both scopes.'),
pair('Original rows checked','449 + 6','449 rows belong to the 277. Six rows cover C112, C190 and C243 for conflict review only.'),
pair('Missing or wrong locator',0,'One supporting excerpt was wrong despite a correct page. D-045 now quotes criterion A3. E-004 had lost an internal space.'),
pair('Original definitions recovered',len(recovered),'Distinct entries with a previously missing record now supported by a definition in that same document.'),
pair('Original definitions available',len(directnow),'Cited or additional same-document definitions. This includes definitions already present in v0.7.'),
pair('Supplementary definitions',len(supp),'Entries with direct support from a separate document. Counts overlap with original evidence.'),
pair('Context or examples only',len(needs),'No independent definition verified. Related concepts and comparisons do not count as definitions.'),
pair('Name corrections / clarifications','19 / 55','203 editorial names retained. Clarifications preserve neutral measurement targets and source-specific usage.'),
pair('Previously retained','184 of 191 remain','2 deferred and 5 excluded as measurement attributes. No other changes among the 191.'),
pair('Previously ambiguous','53 reviewed','2 positive indicators, 38 deferred, 10 other clinical findings and 3 organizational concepts.'),
pair('Organizational decisions','33 reviewed','8 potential groupings, 23 metadata records and 2 outside symptom organization. All remain H.'),
pair('Classification conflicts','8 resolved / 5 open','Project decisions do not erase source-specific interpretations. Three conflict-only exclusions remain F.'),
pair('Updated inventory','186 retained','40 deferred, 143 excluded and 36 separate. The 125 exclusions without conflicts were carried forward unchanged.')]
notes=['Open All 277 Entry Reviews for project decisions. Category review tabs follow the previous category. The ledger below Source References covers all 405 entries.',
'Each record appears in Original Source Verification with its prior evidence. Definition Evidence separates the cited passage, additional evidence in the same document and supplementary sources.',
'Entry views show one representative excerpt. Consult the record IDs for all passages. Blank reviewer cells are reserved for human decisions. Use the master review for entry-level edits.',
'Original wording preserves source fragments. Spacing, line breaks and PDF hyphenation may vary. Excerpts can begin or end within a sentence. Only the excerpt fields contain quoted evidence.',
'Direct evidence includes explicit, descriptive and operational definitions. Related or contextual passages are not treated as definitions. No classification follows solely from scale placement.',
'Coverage is limited to the accessible editions. An abstract confirms terminology only. A clinical finding may lack a standalone definition while remaining meaningful in its cited context.']
json.dump([out,ledger,counts,notes],open('data.json','w'))
print('lengths',[(k,len(x[2])-1) for k,x in out.items()])
print('max',[(a[0],i,len(str(x))) for a in allrev for i,x in enumerate(a) if len(str(x))>1200])

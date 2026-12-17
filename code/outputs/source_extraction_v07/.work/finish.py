from merge import *
s=open('W.txt').readlines()
for i in ['W-004','W-054','W-055','W-056','W-057']:rows[i][5]='Abnormal psychomotor behaviour'+s[210].split('Abnormal psychomotor behaviour')[1].split(' The rating')[0]
for i in range(64,68):rows['W-%03d'%i][5]='To be considered'+s[211].split('To be considered')[1].split(' Catatonia')[0]
for i in ['W-010','W-011','W-012','W-013','W-014','W-015','W-016']:rows[i][5]=rows[i][5].split(' c) ')[-1]
key.update({'H-027':'persistent delusions (impossible and culturally inappropriate)','H-029':'persistent hallucinations (F20 group e)','CON10-006':'persistent negative symptoms (trial selection)','H-053':'delusions of reference','H-054':'delusions of exalted birth','H-055':'delusions of special mission','H-056':'delusions of bodily change','GL10-010':'thought interruption','H-025':'voices discussing the patient','H-062':'hallucinations of sexual or other bodily sensations','D-090':'impaired sensory integration','AS30-009':'absence of distress','W-073':'odd behaviour'})
for i in ['D-089','D-090','D-091']:print(i,rows[i][1])
g=collections.defaultdict(list)
for i,t in key.items():g[t].append(i)
cid={t:f'C{j:03}' for j,t in enumerate(sorted(g,key=str.lower),1)}
flags=collections.defaultdict(list)
pairs=[]
for line in '''D-039 GL10-018 E-005 E-016 CON10-008 E-052 AS12-013|Speech output, thought content, elaboration and global ratings differ.
D-038 W-061 AS50-010 AS30-012 AS30-013 H-081 GL10-020|Drive, behavior and internal motivation may diverge.
D-041 W-062 E-003 CON10-009 H-046 E-022 GL10-031 AS21-011|Desire, opportunity, engagement and withdrawal can vary independently.
D-040 W-063 E-002 AS30-004 E-006 E-007 D-042|Degree, timing and activity frequency change the construct.
D-037 E-004 GL10-015 E-012 W-058 AS50-009|Expression channels and degree of flattening vary.
D-019 D-020|DSM pairs the terms. The ICD dimension lists both.
D-017 D-018 D-045 GL10-023|Inferred thinking, formal disorder and observed speech differ in scope.
D-022 D-023|Word salad denotes a severe presentation.
D-003 D-051 AS12-039|The degree of conviction and combined item differ.
D-012 W-017 W-053 H-022|Influence, passivity and control have different coverage.
H-025 AS11-003|Conversation need not concern the patient.
AS11-016 AS12-041 D-010 GL10-011|Mind reading, withdrawal and broadcasting differ. Manual V.16 is an omission notice.
H-027 W-005|F20 group d adds cultural and impossibility conditions.
H-029 W-009|F20 group e specifies accompanying phenomena or a separate duration condition.
D-032 AS21-004 W-031|Generic excitement and combined agitation lack a unique catatonic interpretation.
D-030 W-068 AS12-009|Catatonic mutism is context-specific. Low speech output can have another cause.
AS30-009 AS61-005 AS61-018 W-044|Distress absence and symptom-specific distress differ in direction and target.
AS11-004 GL10-012 H-062|A combined somatic or tactile item exceeds the scope of a single modality.
AS21-003 D-013|A behavior rating may use different evidence from a perceptual experience.
E-025 CON10-006 E-026 E-027 E-024|Duration, relative prominence, severity and primary origin impose different requirements.
E-039 AS12-012|Response latency alone does not specify direction.
E-041 AS12-023 AS12-024 AS21-025|Social and test contexts differ from general inattention.
AS40-014 AS30-014 AS30-015 AS30-016|An expression factor covers more than one observable channel.
AS30-017 AS30-018 D-039|Output quantity and spontaneous elaboration are separate item targets.
AS61-010 AS61-017|Disruption concerns different psychotic experiences.
D-047 W-003 W-021 GL10-005 CON10-018 AS50-005|Domain lists and eligibility rules differ across references.
D-095 D-101|The latter specifies harmful command content.
D-028 H-089|Resistance to instruction differs from maintenance of a rigid posture.
D-007 H-056|Bodily change is one somatic theme.
E-047 AS21-009 AS21-030|Social behavior, emotional engagement and active avoidance differ.'''.splitlines():
 ids,reason=line.split('|');ids=ids.split()
 if 'Distress absence' in reason:ids=ids[:-1]+['W-043']
 if 'Social behavior' in reason:pass
 cs=list(dict.fromkeys(cid[key[i]] for i in ids))
 for c in cs:flags[c].append(', '.join(x for x in cs if x!=c))
 pairs.append(['Review separately',', '.join(cs),reason,', '.join(ids),'\n'.join(rows[i][1] for i in ids)])
for i in 'GL10-031 AS61-005 AS61-018 AS61-010 AS61-017 D-101 AS30-012 AS30-013 AS30-017 AS30-018'.split():print(i,rows[i][1])
out={}
def add(k,title,width,h,data):out[k]=[title,width,[h.split('|')]+data]
def join(ids,j):return ' / '.join(dict.fromkeys(rows[i][j] for i in ids))
inv=[];log=[]
for t,c in cid.items():
 ids=g[t];terms=join(ids,1);refs=', '.join(ids)
 reason=why.get(t) or ('Same DIGS item and clinical target across form and manual.' if len(ids)==2 and set(i.split('-')[0] for i in ids)=={'AS11','AS12'} else 'Shared domain name only. No equivalence of operational definitions assumed.' if 'label only' in t else 'Same clinical referent in the cited contexts. Differences in evidence or rating rules remain in the source rows.')
 inv.append([c,t,terms,len(ids),refs,'\n'.join(flags[c]) or '—',join(ids,3)])
 if len(ids)>1:log.append(['Merge terms',c,reason,refs,terms])
add('Inventory',f'Schizophrenia terms and related phenomena, v0.7    /    {len(rows)} records, {len(g)} entries',[13,39,41,12,44,32,39],'Entry|Index wording (editorial)|Original wording|Records|Source row IDs|Review with|Contexts',inv)
add('Merge log','Equivalent terms and unresolved overlaps',[23,34,62,43,51],'Decision|Entry IDs|Reason (editorial)|Source row IDs|Compared wording',pairs+log)
add('Access','Source editions, coverage and access limits',[15,14,43,13,62,54],'Sheet|List ID|Edition or publication|Records|Coverage and limitations|Source location',[[k,a,b,len(R[k]),d,c] for k,(a,b,c,d) in meta.items()])
add('Guide','Reading the unfiltered inventory',[28,100],'Field|Interpretation',[
['Scope','The 12 registered source groups yield 16 documents. The seven context-only treatment guidelines were outside this extraction. No source ranking or eligibility filter was applied.'],
['Evidence','Each document has its own table. Source row IDs begin with the tab name. Edition and locator together identify the cited passage. PDF pages count from 1.'],
['Original wording','Terms and excerpts retain source language. Line breaks and typographic spacing are normalized. Some excerpts are fragments, examples or rating anchors. Elliptical terms inherit the noun in the excerpt.'],
['Missing','No separate definition verified in the cited passage. Context may still be available. Missing does not imply that a complete manual lacks a definition.'],
['Coding','Only official WHO heading rows carry ICD codes. A code in a locator identifies the surrounding section. Historical subtype labels provide context.'],
['Equivalence','Each index entry groups a clinical meaning or an identical domain label. Label-only groups record terminology without claiming equivalent instruments. No shared score or diagnostic threshold is implied.'],
['Review','Review groups retain separate entries. IDs link to the cited original rows. Singletons without a proposed overlap appear only in Inventory and their document table.'],
['Boundaries','Risk content, associated findings, alternative explanations, deleted items, global ratings and attributes are retained. Counts refer to records and index entries, not distinct clinical symptoms.']])
for k,(a,b,c,d) in meta.items():
 add(k,b,[16,35,33,26,24,70,15,38,14],'Row ID|Original term or phrase|Locator|Context (editorial)|Evidence status|Source description or context (excerpt)|ICD code|Editorial note|Entry ID',[r+[cid[key[r[0]]]] for r in R[k]])
print(len(g),len(log),len(pairs))
json.dump(out,open('data.json','w'))

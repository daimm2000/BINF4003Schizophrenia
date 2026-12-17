from detail import *
for j,ix in [(20,82),(22,82),(40,80),(307,78),(12,81),(53,78),(144,81),(155,81),(383,81),(346,82),(222,82),(318,81),(264,80)]:
 add(j,'E','EPA 2021, Box 1'+(' (related domain only)' if j not in [20,40] else ''),T['E'][ix][0]+T['E'][ix][2:])
for j in [11,12,158]:
 add(j,'AS12','DIGS 3.0 manual 1999, p. 97, U, Affective Flattening or Blunting','Affective flattening or blunting manifests'+T['AS12'][97].split('Affective flattening or blunting manifests')[1].split('. ')[0]+'.')
for j in [22,23]:add(j,'AS12','DIGS manual 1999, p. 102, U.13'+(' (comparison only)' if j==23 else ''),'The core features of alogia are poverty of speech and poverty of content.')
for j in [48,379]:add(j,'AS12','DIGS 3.0 manual 1999, p. 108, V.1 (comparison only)','The most common auditory hallucinations'+T['AS12'][108].split('The most common auditory hallucinations')[1][:248])
for j in [302,155,144,383]:
 u={302:13,155:10,144:12,383:11}[j];n,s=next((n,s) for n,s in ca.items() if 'ITEM '+str(u)+':' in s)
 add(j,'C',f'CAINS v1.0, 2012, p. {n}, item {u} (parallel assessment, not BNSS anchors)',s.split('ITEM '+str(u)+': ')[1].split('. ')[0][:270])
for j in [233,260,375,376]:
 add(j,'D','DSM-5-TR 2022, PDF 994, schizotypal criteria (comparison only)',ds[994].split('2. Odd beliefs')[1][:295])
for j in [119,164,182,249]:add(j,'D','DSM-5-TR 2022, PDF 223, criterion A (context only)',T['D'][223].split('1 . Delusions.')[1].split(' B .')[0])
for j in [222,346,302]:add(j,'P','PANSS Rating Criteria, PDF 8, N6 (comparison only)',who[223][0][2])
for j in [264,360]:add(j,'P','PANSS Rating Criteria, PDF 7, N4 (comparison only)',who[265][0][2])
for j in [38,373]:add(j,'P','PANSS Rating Criteria, PDF 5, P4 (comparison only)',who[134][0][2])
for j in [8,225]:add(j,'AS30','BNSS 2011, Table 1 and following paragraph',V['AS30-009'][3])
for j in [248,247,249,250,251]:add(j,'CON10','NIMH-MATRICS 2006, point 3',T['CON10'][39])
for j in [288]:add(j,'W','WHO CDDR 2024, p. 193, 6A25.0',S['W-002'][10])
for j in [225,8,318,31,307,25,203,231,158,53]:
 if j in [203,231,53,307,25]:add(j,'D','DSM-5-TR 2022, PDF 225, avolition (comparison only)',S['D-086'][10])
for j in [119,345]:
 add(j,'D','DSM-5-TR 2022, PDF 209, Disorganized Thinking (Speech) (context only)',T['D'][209].split('Disorganized Thinking (Speech) ')[1][:310])
for j in [19,198,286,229,239,230,266,371]:add(j,'H','ICD-10 CDDG 1992, p. 91, F20.1 (context only)',T['H'][104].split('Drive and determination')[1].split(' A superficial')[0])
for j in [43,44,54,55]:
 add(j,'E','EPA 2021, BNSS discussion (context only)',T['E'][190].split('. ')[0]+'.')
for j in [157]:add(j,'FR','Townsend & De Giorgi 2019, p. 338, Table 1 (context only)',open('fr1').read().split('TABLE 1')[1][:160])
for j in [400,399,398,364]:
 if j==364:continue
 add(j,'AS12','DIGS 3.0 manual 1999, V.2–3, pp. 108–109 (comparison only)',V['AS12-028' if j!=398 else 'AS12-027'][3])
for j in [248,8]:
 who[j]=list(dict.fromkeys(who[j]))
for j in who:
 who[j]=list(dict.fromkeys(who[j]))
for j in [1,145,146,147,148,149,150,151,152,153,154]:
 for r in R[j]:
  if j>145:assert r[15]+' '+r[2] in T['H'][int(r[14].split()[1].strip(','))]

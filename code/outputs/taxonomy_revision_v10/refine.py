from semantic import *
# Domain reranking supplements the unrestricted search. Scores are for retrieval only.
focus={'N029':'illogical reasoning, disconnected logic, disorganized discourse, conclusions do not follow from stated premises','N054':'clinical poverty of speech, low verbal productivity, paucity of spontaneous spoken words and little elaboration','N068':'poverty of speech, reduced speech output, speaking few words despite opportunities to speak','N037':'fixed persecutory belief that others intend harm, delusion of persecution','N092':'lack of goal directed activity, purposeless behavior without direction or aim'}
subset=[i for i,k in enumerate(keys) if {'HP:0011446','HP:0002167','HP:0000708'} & set(h[k]['ancestors']+[k]) or re.search('speech|conversation|thought|behavior|language|judgment|social|emotion|motor activity',h[k]['label'],re.I)]
w=embed([focus.get(i,n[i]['Harmonized Definition']) for i in m])
combined=0.5*(w@b.T)+0.25*u+0.25*v
with open('Domain_candidates.csv','w',encoding='utf-8-sig') as f:
 wr=csv.writer(f);wr.writerow(['Local','Rank','HPO','Name','Similarity','Definition'])
 for i,c in enumerate(m):
  best=sorted(subset,key=lambda t:-combined[i,t])[:15]
  for rank,k in enumerate(best,1):
   t=h[keys[k]];wr.writerow([c,rank,keys[k],t['label'],round(float(combined[i,k]),5),t['definition']])
  if c in focus:print(c,[h[keys[k]]['label'] for k in best[:9]])
print(len(subset))

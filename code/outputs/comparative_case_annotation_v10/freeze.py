from inspect_cases import *
import hashlib,pathlib
def save(name,obj):open(name+'.json','w').write(json.dumps(obj,ensure_ascii=False,indent=2))
labels=dict(csv.reader(open('observations.tsv'),delimiter='\t'))
extract=json.load(open('source_excerpt.json'))
for k,(sec,t) in extract.items():
 a,b,c=k.split('.');sent[k]=({'paragraph_id':'SCZ20-'+a+':Excerpt'+b,'section':sec,'text':' … '.join(v[1] for l,v in extract.items() if l.startswith(a+'.'+b+'.'))},t)
md=open(glob.glob(base+'*v0.2.md')[0]).read()
assert re.findall('^### (SCZ20-..)',md,re.M)==[r['id'] for r in records]
pub={r['id']:{k:r[k] for k in ['id','authors_short','year','title','journal','pmid','pmcid','doi']}|{'url':'https://pmc.ncbi.nlm.nih.gov/articles/'+r['pmcid']+'/','scope':'Web excerpt only' if r['id'][-2:] in ['06','17','18'] else 'Local XML case text'} for r in records}
save('articles',list(pub.values()))
obs=[];src={}
for line in open('review.txt'):
 k,*tags=line.split();p,t=sent[k];pid=p['paragraph_id'];src[pid]=p
 for raw in tags:
  tag=raw
  while tag not in labels and tag[0] in 'hi?!':tag=tag[1:]
  pre=raw[:-len(tag)];status='absent' if '!' in pre else 'uncertain' if '?' in pre else 'present'
  who='report narrative'
  if k in ['01.11.3','01.12.2','12.4.9','16.4.8','16.8.3']:who='collateral'
  elif k=='01.11.0':who='patient denial' if status=='absent' else 'examiner'
  elif k=='12.16.7':who='patient denial' if status=='absent' else 'observed'
  elif re.search('denied|she stated|she reported|he reported|patient reported|patient confirmed|he claimed|he disclosed',t,re.I):who='patient report'
  if k=='01.8.11':who='patient via mother' if tag=='reverse' else 'report inference'
  if tag in ['self','dream','possession','watch','pseudo','bizarre','study','few','reverse','percept','disorder','persist','tone','tangent','vol','hypo','markedloss','prejudice','influence']:flag='Review scope or coding'
  else:flag=''
  obs.append(dict(id='O%03d'%(len(obs)+1),article=pid[:8],patient=pid[:8]+'-P1',paragraph=pid,locator=k,section=p['section'],pmid=pub[pid[:8]]['pmid'],finding={'19.17.1':'Reported instructions attributed to jinn, modality unclear','02.14.0':'Social isolation','01.8.2':'Little speech at interview','07.2.22':'Booing and radio-like auditory hallucinations','01.8.11':labels[tag]}.get(k,labels[tag]),key=tag,assertion=status,time='history' if 'h' in pre else 'improving' if 'i' in pre else 'at described encounter',source=who,evidence=t,review=flag))
assert set(x['key'] for x in obs)==set(labels)
save('shared_observations',obs);save('source_paragraphs',src)
print(len(obs),len(src))

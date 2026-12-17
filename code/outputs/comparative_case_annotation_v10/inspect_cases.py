import glob,json,re,csv
records=json.load(open(glob.glob('../case_report_selection_20/*20*json')[0]))['records']
base='../case_report_selection_20/case_mapping_pilot/'
paras=[p for f in sorted(glob.glob(base+'*paragraphs.json')) for p in json.load(open(f))['paragraphs'] if re.search('case|history|intervention|investigation',p['section'],re.I)]
sent={p['paragraph_id'][6:8]+'.'+str(int(p['paragraph_id'][-3:]))+'.'+str(i):(p,t) for p in paras for i,t in enumerate(re.split(r'(?<=[.?!])\s+',p['text']))}
if __name__=='__main__':
 for k,(p,t) in sent.items():
  if re.search('delu|halluc|psychot|heard|hear |voic|belie|thought|speech|affect|flat|blunt|motiv|withdr|isolat|pleasure|interest|apat[h]|avol|anhed|alogia|negativ|positiv|expressi|contact|social|friend|paranoi|persecut|passiv|insert|disorgani|referen|mute|talk|spontan|mimic|initiative|communicat|self.care|hygiene|gestur|emotion|vision|bizarre|incoher|suspici|convers|volition|eye |reality|sensatio|smell|auditor|religi|control|spoke|silence',t,re.I):print(k,t[:220])

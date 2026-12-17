import json
d=json.load(open('input.json')); seen=set()
for k in d:
 if k in ['Inventory','Merge log','Guide','Access']:continue
 for i,t,l,r,b,q,c,n,id in d[k]:
  if q and q not in seen:
   print(i,q[:134],n or '');seen.add(q)

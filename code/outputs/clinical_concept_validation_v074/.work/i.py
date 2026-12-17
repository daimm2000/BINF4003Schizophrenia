import json
a=json.load(open('s/Schizophrenia_v073.json'))
if __name__=='__main__':
 for i,(k,v) in enumerate(a.items()):print(i,k,len(v),str(v[0])[:180])
b=list(a.values()); c=b[2]

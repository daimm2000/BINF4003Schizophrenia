from read import *
def pages(f):
 return {int(x.split()[0]):x.strip().split(' ',1)[1].replace('\ufffe','') for x in open(f) if len(x.split())>1}
ca,pa,ds=map(pages,['C.txt','P.txt','dsmall'])
def ref(r):
 i,t,k,loc=r[1],r[2],r[18],r[14];u=int(i.split('-')[1])
 if k=='AS50':
  return t,loc+' (form PDF 2)', 'Instructions list', 'delusions, hallucinations, disorganized speech, abnormal psychomotor behavior, negative symptoms (i.e., restricted emotional expression or avolition)'
 if k=='AS21':
  return t,loc,'Scan checked, punctuation approximate',t
 if k in ['D','W','H','AS11','AS12']:
  n=int(re.search(r'\d+',loc)[0]);n=n-144 if k=='AS11' else n
  if k=='H' and u==1:n=97
 elif k=='GL10':n=29 if u<=20 else 91 if u<=26 else 93 if u<=32 else 99 if u==39 else 107
 elif k=='CON10':n=44 if u in [1,2,3,4] else 43 if u<=6 else 56 if u<=11 else 59 if u<=16 else 39
 elif k=='AS30':n=19 if u<=5 else u+28 if u<=18 else 29
 elif k=='AS40':n=u+85 if u<=13 else 83
 elif k=='AS61':n=42
 elif k=='E':
  n={1:78,2:79,3:80,4:81,5:82,6:79,7:79,8:87,9:87,24:88,25:115,26:122,27:132,50:190}.get(u,92+(u-12)//2+13*(u%2) if 12<=u<=23 else 166 if u<=34 else 167 if u<=36 else 170 if u<=44 else 231 if u<=49 else 146)
 else:n=1
 s=T[k][n]
 if k=='E':
  if n in range(78,83):s=s[0]+s[2:]
  if u==4:t='Blunted affect'
  if 'tab3' in loc:loc='Box 3, '+loc
  if u in [25,26,27]:loc='Box '+str(u-21)+', '+loc
 if k=='AS11':s=s.split(' '+str(u)+'. ')[-1].split(' 0 1 2 3 4 5 9')[0]
 if k=='AS12':
  z=loc.split()[-1].split('.')[-1];s=re.split(r'\b'+z+r'\. (?='+re.escape(t)+r')',s,flags=re.I)[-1]
 if k=='D' and n==223:s=s[s.index('1 . Delusions.'):]
 if k=='W' and n==180 and u<=9:s=s.split('Essential (required) features')[-1]
 if k=='H' and n==102:s=s.split('F20.0 Paranoid schizophrenia')[-1] if u>10 else s
 if k=='H' and n==103 and u>=70:s=s.split('F20.1 Hebephrenic schizophrenia')[-1]
 if k=='D' and n==229:s=s[s.index('the specific content of the delusions'):]
 if k=='D' and n==210 and u in [37,38,39,40,41]:s=s[s.index(t.capitalize()+' '):]
 if k=='D' and u==14:s=s[s.index('Auditory hallucinations are'):]
 if k=='D' and u in [1,13]:s=s[s.index(t.capitalize()+' are'):]
 if k=='D' and u in [2,3,4]:s=s[s.index(t.capitalize()+' ('):]
 if k=='W' and u==1:s=s[s.index('6A20 Schizophrenia'):]
 if k=='H' and u==1:s=s[s.index('F20 Schizophrenia'):]
 mm=re.search(r'(?<!\w)'+re.escape(t)+r'(?!\w)',s,re.I)
 if not mm:print('FAIL',i,t,n,s[:50]);return t,loc,'Unverified',''
 a,b=mm.span();v=mm[0]
 if k in ['AS11','AS12']:q=s[a:a+350].split(' 0 -')[0].split(' 3 -')[0]
 elif k=='E' and (78<=n<=82 or 92<=n<=110):q=s[:365]
 elif k in ['AS30','AS40'] and 34<=n<=46 or k=='AS40' and 86<=n<=98:q=s
 else:
  start=max(s.rfind('. ',0,a)+2 if '. ' in s[:a] else 0,s.rfind('• ',0,a)+2 if '• ' in s[:a] else 0)
  end=re.search(r'(?<!e\.g)(?<!i\.e)\. ',s[b:])
  q=s[max(start,a-135):min(b+225,b+end.start()+1 if end else len(s))]
 if i in ['W-002','W-003','W-004']:q=r[10]
 if i=='AS30-009':q=T['AS30'][47].split('. ')[1]+'.'
 if k=='H' and u<=8:q=r[10] or q
 if k=='D' and u==8:q=r[10]
 if k=='E' and u in [24,25,26,27]:q=r[10]
 if k=='W' and u==1:q=r[10]
 return v,loc,'Correct spacing' if i=='E-004' else 'Matched',q.strip()
V={r[1]:ref(r) for rs in R.values() for r in rs}
if __name__=='__main__':
 print([(i,v[0],S[i][2]) for i,v in V.items() if v[0]!=S[i][2]])
 print([(i,q[:60]) for i,(v,l,z,q) in V.items() if len(q)<15][:20])

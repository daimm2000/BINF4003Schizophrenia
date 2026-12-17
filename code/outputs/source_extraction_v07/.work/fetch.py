import csv,subprocess,concurrent.futures
d={}
for r in list(csv.reader(open('../source_terms_v06/source_log.csv')))[1:]:
 for i,u in enumerate(r[3].split(' | ')):
  if u.startswith('http'):d[r[0]+str(i)]=u
def get(k):
 subprocess.run(['curl','-LsS','--max-time','45',d[k],'-o',k])
with concurrent.futures.ThreadPoolExecutor(12) as e:list(e.map(get,d))

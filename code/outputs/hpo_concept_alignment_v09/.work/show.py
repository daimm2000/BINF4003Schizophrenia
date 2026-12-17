from source import *
import sys
for i,x in A.items():
 if re.search(sys.argv[1],x['label']+' '+' '.join(sum(x['synonyms'].values(),[])),re.I):
  print(code(i),x['label'],'/'.join(str(code(p)) for p in x['parents']), (x['definition'] or '-')[:int(sys.argv[2])])

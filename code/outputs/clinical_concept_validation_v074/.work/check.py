from i import *
import glob,openpyxl,re,hashlib
for f in glob.glob('../../*v07*/*.xlsx'):
 if '074' in f:continue
 w=openpyxl.load_workbook(f,read_only=True,data_only=True)
 print(f,[(s.title,s.max_row) for s in w][:5])
 d=set(str(v) for s in w for row in s.values for v in row if v)
 print(len(d),sum(x['Record ID'] in d for x in b[13]),sum(x['Entry ID'] in d for x in b[1]),sum(x['Preferred clinical term'] in d for x in c))

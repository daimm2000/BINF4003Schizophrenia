import openpyxl,json,collections,re,hashlib,os,csv
f='../../clinical_concept_validation_v074/Schizophrenia_v074.xlsx'
w=openpyxl.load_workbook(f,data_only=True,read_only=True)
def read(k):
 it=w[k].iter_rows(min_row=5,min_col=2,values_only=True);h=next(it)
 return [dict(zip(h,r)) for r in it if r[0]]
d={k:read(k) for k in w.sheetnames}
c={int(x['Final Concept ID'][1:]):x for x in d['Final Clinical Inventory']}

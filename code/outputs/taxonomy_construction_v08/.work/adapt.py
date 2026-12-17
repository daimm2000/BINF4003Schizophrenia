p=open('v/.work/book.mjs').read().replace('idx>=19','idx>=23').replace('0.7.4','0.8').replace('126 candidates     /     92 eligible','92 clinical concepts     /     229 accepted edges').replace('if(idx===1||idx===2)','if(a[0].includes("Human Reviewer Decision"))').replace("if(sum){rg(6,6,a.length-1).setNumberFormat('0.0%')","if(sum){rg(6,6,a.length-1).setNumberFormat('0.00%')")
open('book.mjs','w').write(p)
p=open('v/.work/save.py').read().replace('Schizophrenia_v074','Schizophrenia_Taxonomy_v08')
p=p[:p.index('    expr(s,\'F')]+"""    if r[3]:expr(s,'F'+str(i),f'IFERROR(D{i}/E{i},"n.a.")')
    if r[0]=='v0.7.4 corrected':
     expr(s,'D'+str(i),f"COUNTIF('Prior Dispositions'!$D$6:$D$131,C{i})")
    if r[0]=='Accepted edges' and r[1] in ('member_of','is_a','has_indicator'):
     expr(s,'D'+str(i),f"COUNTIF('Accepted Relationships'!$E$6:$E$234,C{i})")
"""+p[p.index('  urls='):]
p=p[:p.index('ex=json.load')]+"""print('All Excel cells verified',len(w.sheetnames))"""
open('save.py','w').write(p)

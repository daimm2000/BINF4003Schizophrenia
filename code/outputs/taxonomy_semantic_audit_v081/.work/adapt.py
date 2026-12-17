from pathlib import Path
b=Path('b/Reproduction')
p=(b/'figures.py').read_text().replace('Taxonomy_v08.json','Taxonomy_v081.json').replace('VERSION  0.8','VERSION  0.8.1').replace("style={'Root'","style={'Related finding':('#F1ECF6','#6C417E'),'Root'").replace("('Grouping',625)","('Grouping',625),('Related finding',814)").replace("{'Intermediate':'Organizational class'","{'Related finding':'Related finding','Intermediate':'Organizational class'").replace("'Indicator':'Clinical indicator'","'Indicator':'Conditional indicator'").replace('54 phenomena and 38 indicators share a single class hierarchy.','53 phenomena, 28 conditional indicators and 11 related findings.').replace("('Indicator','indicators')","('Indicator','indicators'),('Related finding','related findings')").replace('27 links','28 links').replace('82 leaves','83 leaves').replace('All 38 indicator memberships require clinical context. Only 27 direct evidence links were accepted.','28 conditional indicators have evidence links. Eleven related findings have dimensional relevance only.').replace("nodes[u]['Node Type']!='Phenomenon'","['Phenomenon','Indicator','Related finding'].index(nodes[u]['Node Type'])").replace('y=210+j*48','y=210+j*46').replace('Left and center columns show all member_of links to the heading above.','Left and center show member_of links by role. Only teal findings have direct membership.')
Path('figures.py').write_text(p)
p=(b/'book.mjs').read_text().replace('0.8','0.8.1').replace('229 accepted','230 accepted').replace("rg(6,6,a.length-1).setNumberFormat('0.00%');","").replace('idx>=23','idx>=26')
Path('book.mjs').write_text(p)
p=(b/'save.py').read_text().replace('Taxonomy_v08.xlsx','Taxonomy_v081.xlsx')
p=p[:p.index('  if j==1:')]+p[p.index('  urls='):]
Path('save.py').write_text(p)

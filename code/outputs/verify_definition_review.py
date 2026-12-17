from pathlib import Path
import json, hashlib, zipfile, xml.etree.ElementTree as ET
from openpyxl import load_workbook
B=Path(__file__).resolve().parent/'hierarchy_definition_review_v04'
a=json.loads((B/'definition_audit_data.json').read_text())
p=B/'Schizophrenia_Hierarchy_Definitions_v0.4.xlsx'
# Add external hyperlink relationships to the artifact-authored source-link cells.
# Cell contents and formulas are unchanged; this is a packaging-only OOXML step.
ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'; relns='http://schemas.openxmlformats.org/package/2006/relationships'; office='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
ET.register_namespace('',ns);ET.register_namespace('r',office)
with zipfile.ZipFile(p) as z:files={x:z.read(x) for x in z.namelist()}
root=ET.fromstring(files['xl/worksheets/sheet3.xml'])
links=root.find('{'+ns+'}hyperlinks')
if links is not None:root.remove(links)
links=ET.Element('{'+ns+'}hyperlinks');rels=ET.Element('Relationships',xmlns=relns)
row=7
for r in a['records']:
 for s in r['sources']:
  url=a['sources'][s['source_id']].get('url')
  if url:
   rid='rIdSource'+str(row)
   ET.SubElement(links,'{'+ns+'}hyperlink',{'ref':f'K{row}','{'+office+'}id':rid})
   ET.SubElement(rels,'Relationship',{'Id':rid,'Type':office+'/hyperlink','Target':url,'TargetMode':'External'})
  row+=1
# ECMA ordering: hyperlinks follow dataValidations and precede printing elements.
precede={'printOptions','pageMargins','pageSetup','headerFooter','rowBreaks','colBreaks','drawing','legacyDrawing','extLst'}
insert=next((i for i,e in enumerate(root) if e.tag.split('}')[-1] in precede),len(root));root.insert(insert,links)
files['xl/worksheets/sheet3.xml']=ET.tostring(root,encoding='utf-8',xml_declaration=True)
files['xl/worksheets/_rels/sheet3.xml.rels']=ET.tostring(rels,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
 for n,b in files.items():z.writestr(n,b)
new=json.loads((B/'Schizophrenia_Hierarchy_Definitions_v0.4.json').read_text());old=json.loads(Path(a['provenance']['original_json']).read_text())
wb=load_workbook(p,data_only=False);cached=load_workbook(p,data_only=True)
rows=list(wb['Definitions'].iter_rows(min_row=7,max_row=84,values_only=True)); ids=[x[1] for x in rows]
checks={
 '78_unique_node_ids':len(ids)==len(set(ids))==78,
 '78_distinct_nonempty_definitions':len({x[4] for x in rows if x[4]})==78,
 'excel_json_node_order_equal':ids==[x['concept_id'] for x in new['stage3']['nodes']],
 'all_definitions_have_provenance':all(r['sources'] for r in a['records']),
 'original_node_ids_labels_kinds_preserved':[(n['concept_id'],n['label'],n['kind']) for n in new['stage3']['nodes']]==[(n['concept_id'],n['label'],n['kind']) for n in old['stage3']['nodes']],
 'all_105_edge_records_unchanged':new['stage3']['edge_reviews']==old['stage3']['edge_reviews'] and len(new['stage3']['edge_reviews'])==105,
 'original_hpo_alignment_objects_preserved':all(n.get('hpo_alignment')==o.get('hpo_alignment') for n,o in zip(new['stage3']['nodes'],old['stage3']['nodes'])),
 'original_files_unmodified':all(hashlib.sha256(Path(a['provenance'][key]).read_bytes()).hexdigest()==a['provenance'][key+'_sha256'] for key in ['original_json','original_xlsx']),
 'human_definition_reviews_blank':all(x[15] is None for x in rows),
 'summary_cached_counts_correct':cached['Summary']['D7'].value==78 and cached['Summary']['D16'].value==78 and [cached['Summary'][f'D{i}'].value for i in range(10,16)]==list(a['counts'].values()),
 'native_source_links_present':len(links)==sum(bool(a['sources'][s['source_id']].get('url')) for r in a['records'] for s in r['sources']),
 'no_excel_error_cells':not any(c.data_type=='e' for sh in cached for row in sh for c in row),
 'each_external_cached_source_exists':all((B/s['cache']).exists() for s in a['sources'].values() if s.get('cache'))
}
report={'checks':checks,'pass':all(checks.values()),'source_evidence_rows':row-7,'native_source_links':len(links),'node_counts_by_definition_type':a['counts'],'original_file_checksums':a['provenance'],'scope':'Structural and source-location checks, not independent clinical validation or judge evaluation.'}
(B/'verification_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['pass']

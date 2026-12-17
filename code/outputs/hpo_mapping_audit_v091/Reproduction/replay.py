from pathlib import Path
import tempfile,shutil,subprocess,sys,json,hashlib
files='source.py scan.py build.py figures.py book.mjs save.py verify.py replay.py initial decisions constraints conflict syn clusters extras'.split()
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as t:
  t=Path(t)
  for name in ['taxonomy_semantic_audit_v081','hpo_concept_alignment_v09']:(t/name).symlink_to((Path('../..')/name).resolve())
  r=t/'rebuilt'/'Reproduction';r.mkdir(parents=True)
  for f in files:shutil.copy(f,r)
  for s in ['scan.py','build.py']:subprocess.run([sys.executable,s],cwd=r,check=True,stdout=subprocess.DEVNULL)
  rr={}
  for p in sorted(r.parent.glob('*.*')):
   assert p.read_bytes()==(Path('..')/p.name).read_bytes(),p
   rr[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
  assert len(rr)==34
  Path('../Replay_Verification.json').write_text(json.dumps({'result':'PASS','method':'Fresh analysis build with frozen judgments. Byte equality for all analytical CSV and JSON files.','digests':rr},indent=2))
  print(len(rr))

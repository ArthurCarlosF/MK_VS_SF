"""Native model-view fixture for pictures skipped by Turbo, not timing evidence."""
from pathlib import Path
import sys,os,json,subprocess,hashlib
W=Path(__file__).resolve().parent
if len(sys.argv)==1:
 audit=json.loads((W/'evidencias/basicos-43-20261206/relogio-aereo-sf.json').read_text())['audit'];groups={}
 for row in audit:
  if row.get('poses'):groups.setdefault(row['id'],set()).update(row['poses'])
 for ident,poses in groups.items():
  if (W/'basicos-poses-sf-20261207'/ident/'manifesto.json').exists():continue
  env={**os.environ,'MKVSF_COMBAT_REVISION':'basicos-poses-sf-20261207'}
  result=subprocess.run([sys.executable,str(Path(__file__).resolve()),ident,*sorted(poses)],cwd=W,env=env,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS,timeout=120)
  if result.returncode:raise SystemExit(result.returncode)
 raise SystemExit(0)
ident=sys.argv[1];poses=sys.argv[2:];sys.argv=[str(W/'capturar-combate-sf.py'),ident]
source=(W/'capturar-combate-sf.py').read_text('utf-8').split("buttons=[('lp',0)",1)[0]
source=source.replace("'pose':current['pose']", "'pose':ctx['actors'][port]['pose']")
exec(compile(source,str(W/'capturar-combate-sf.py'),'exec'))
result={}
try:
 for text in poses:
  pose=int(text,16);assert 0<pose<len(DATA)-24
  restore(baseline);best=None
  for i in range(8):
   snapshot=state();snapshot=putmem(snapshot,0xff844e+0x1a,pose.to_bytes(4,'big'));snapshot=putmem(snapshot,0xff844e+0x18,(0x7fff).to_bytes(2,'big'));snapshot=putmem(snapshot,0xff844e+0x14,DATA[pose+2:pose+4]);restore(snapshot);pre=state();ticks([],1);after=state();contexts=[('before',context(pre,actors(pre))),('after',context(after,actors(after)))];candidate=visual(contexts,np.array(latest.convert('RGB')),0)
   if candidate and candidate['pose']==text and (best is None or candidate['match']>best['match']):best=candidate
  assert best and best['match']>.98,(ident,text,best)
  result[text]=best;latest.save(OUTDIR/(text[2:]+'.png'));print('POSE',ident,text,best['match'],flush=True)
 (OUTDIR/'manifesto.json').write_text(json.dumps({'id':ident,'poses':result,'assets':assets,'romModified':False,'scope':'Native picture fixture only. Frame pointer and timer held as in the original model-view technique; no attack timing or collision inference from these held frames.','romSha256':hashlib.sha256(DATA).hexdigest()},indent=2))
finally:lib.retro_unload_game();lib.retro_deinit()

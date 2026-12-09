"""Export only missing own-character airborne windup poses in serial cores."""
from pathlib import Path
import json,os,sys,subprocess
W=Path(__file__).resolve().parent
if len(sys.argv)>1:
 ident=sys.argv[1];sys.argv=[str(W/'capturar-combate-sf.py'),ident];source=(W/'capturar-combate-sf.py').read_text('utf-8')
 source=source.replace("baseline=state();assert not (OUTDIR/'manifesto.json').exists()", "baseline=(WORK/'recursos-nativos'/ident/'baseline.state').read_bytes();assert not (OUTDIR/'manifesto.json').exists()")
 source=source.replace("'pose':current['pose']", "'pose':ctx['actors'][port]['pose']")
 exec(compile(source,str(W/'capturar-combate-sf.py'),'exec'))
else:
 audit=json.loads((W/'evidencias/basicos-43-20261206/relogio-aereo-sf.json').read_text())['audit'];groups={}
 for row in audit:
  if row.get('poses'):groups.setdefault(row['id'],[]).append(row['move'])
 for ident,cases in groups.items():
  folder=W/'basicos-aereos-nativos-20261207'/ident
  if (folder/'manifesto.json').exists():continue
  env={**os.environ,'MKVSF_COMBAT_REVISION':'basicos-aereos-nativos-20261207','MKVSF_COMBAT_CASES':','.join(cases)}
  result=subprocess.run([sys.executable,str(Path(__file__).resolve()),ident],cwd=W,env=env,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS,timeout=300)
  if result.returncode:raise SystemExit(result.returncode)

"""Measure every initial Turbo phase, retaining failures and successes alike."""
from pathlib import Path
import sys,subprocess,os
W=Path(__file__).resolve().parent
if len(sys.argv)>1:
 phase=int(sys.argv[1]);assert 0<=phase<8
 source=(W/'capturar-basicos-sf-20261206.py').read_text('utf-8')
 source=source.replace("[f'sf-{n}' for n in range(16)]+['akuma']", "['sf-2','sf-4','sf-14']")
 source=source.replace("W/'basicos-sf-nativos-20261206'/ident", "W/'basicos-variacao-sf-20261207'/str(PHASE)/ident".replace('PHASE',str(phase)))
 source=source.replace("started=time.monotonic();frames=0", "specs=[s for s in specs if s[0] in ['air_directional_mp','air_directional_mk','crouch_guard_high_hp']];E=W/'evidencias/basicos-43-20261206';started=time.monotonic();frames=0")
 source=source.replace("initial=actors(state());rows=[]", f"ticks([],{phase});initial=actors(state());rows=[]")
 exec(compile(source,str(W/'capturar-basicos-sf-20261206.py'),'exec'))
else:
 for phase in range(8):
  result=subprocess.run([sys.executable,str(Path(__file__).resolve()),str(phase)],cwd=W,timeout=120,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
  if result.returncode:raise SystemExit(result.returncode)

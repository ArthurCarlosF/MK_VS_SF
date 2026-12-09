from pathlib import Path
W=Path(__file__).resolve().parent;p=W/'capturar-basicos-sf-20261206.py';s=p.read_text('utf-8')
s=s.replace("'basicos-sf-nativos-20261206'","'basicos-sf-agarramento-20261206'")
s=s.replace("for ident in [f'sf-{n}' for n in range(16)]+['akuma']:","for ident in ['sf-10']:")
s=s.replace("started=time.monotonic();frames=0;status=", "specs=[(name,setup,sequence+[([5],500)]) for name,setup,sequence in specs if name in ['crouch_hit_mp','crouch_hit_hp']]\nstarted=time.monotonic();frames=0;status=")
exec(compile(s,str(p),'exec'))

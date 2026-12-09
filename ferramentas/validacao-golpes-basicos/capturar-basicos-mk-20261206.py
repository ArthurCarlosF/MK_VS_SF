"""Resume exact native mirrors in one serial core; fresh basic-attack witnesses."""
from pathlib import Path
import json,sys,subprocess,os,time
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';E.mkdir(parents=True,exist_ok=True)
if len(sys.argv)==1:
 status={'status':'RUNNING','completed':[],'failed':[],'active':None}
 for ident in [*[f'mk-{n}' for n in range(22)],'human-smoke']:
  folder=W/'basicos-nativos-frescos-20261206'/ident
  if (folder/'manifesto.json').exists():status['completed'].append(ident);continue
  status['active']=ident;(E/'captura-mk.json').write_text(json.dumps(status,indent=2))
  with (E/('captura-'+ident+'.log')).open('w',encoding='utf-8') as log:
   r=subprocess.run([sys.executable,str(__file__),ident],stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
  if r.returncode:status['failed'].append({'id':ident,'exitCode':r.returncode})
  else:status['completed'].append(ident)
  print(ident,r.returncode,flush=True)
 status['active']=None;status['status']='CAPTURED' if not status['failed'] else 'FAILED';(E/'captura-mk.json').write_text(json.dumps(status,indent=2));sys.exit(bool(status['failed']))
ident=sys.argv[1]
baseline=next((W/folder/ident/'baseline.state' for folder in ['combate-mk-elenco-r3','combate-mk-elenco-r1','combate-mk-elenco-rapido','recursos-nativos'] if (W/folder/ident/'baseline.state').exists()))
source=(W/'capturar-combate-mk.py').read_text('utf-8')
# The old diagnostic admits only two short probes. This explicitly bounded
# batch captures 65 cases, serially, with its separate 14,000-frame watchdog.
source=source.replace('<=300, \'Select at most 300 raw diagnostic frames\'',"<=8500, 'Basic-attack batch exceeds 8500 recorded frames'")
source=source.replace('raw_stream.flush()','# Raw stream is flushed at close; JSON traces remain per case.')
source=source.replace(" base_actors=[actor(baseline,p) for p in (0,1)]", " @VIDEO\n def discard_video(data,w,h,pitch):pass\n lib.retro_set_video_refresh(discard_video)\n base_actors=[actor(baseline,p) for p in (0,1)]")
old="exec(compile(prefix,str(W/'capturar-elenco.py'),'exec'))"
inject="""selection=prefix.index("if game=='ssf2tu':\\n    ui=")
selection_end=prefix.index('baseline=state();initial=getdata(baseline)',selection)
prefix=prefix[:selection]+"expected="+str(expected)+"\\nticks([],10);restore(Path("+repr(str(native_baseline))+ ").read_bytes());ticks([],3)\\n"+prefix[selection_end:]
exec(compile(prefix,str(W/'capturar-elenco.py'),'exec'))
"""
assert source.count(old)==1
# TMS34010 process pointers are not portable across native core processes.
# Enter every match from the arcade selector in this same core session.
# Omit Python image conversion, not emulated video hardware or timing.
source=source.replace("native_frames=0;started=time.monotonic()", "native_frames=0;started=time.monotonic()")
native_baseline=baseline
cases=['idle']+[prefix+'_'+label for label in ['lp','hp','hk','lk'] for prefix in ['stand_far','stand_close','stand_mid','stand_guard','stand_guard_low','crouch_far','crouch_close','crouch_guard','air_far','air_close','stand_reach','stand_reach_guard','stand_reach_guard_low','stand_back','air_directional_far','air_vertical_close']]
sys.argv=[str(W/'capturar-combate-mk.py'),ident,'--revision','basicos-nativos-frescos-20261206','--raw-only','--extra-contact-probes','--cases',','.join(cases),'--native-frame-limit','25000']
exec(compile(source,str(W/'capturar-combate-mk.py'),'exec'))

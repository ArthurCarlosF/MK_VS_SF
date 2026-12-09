from pathlib import Path
import json,time,sys,subprocess,os
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';deadline=time.monotonic()+5400
while time.monotonic()<deadline:
 try:state=json.loads((E/'captura-mk.json').read_text())
 except (OSError,json.JSONDecodeError):time.sleep(5);continue
 if state['status']=='CAPTURED':break
 if state['status']=='FAILED':raise RuntimeError('MK source capture needs repair before starting the next core')
 time.sleep(5)
else:raise TimeoutError('Serial source capture deadline')
with (E/'captura-sf.log').open('w',encoding='utf-8') as log:
 result=subprocess.run([sys.executable,str(W/'capturar-basicos-sf-20261206.py')],stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
sys.exit(result.returncode)

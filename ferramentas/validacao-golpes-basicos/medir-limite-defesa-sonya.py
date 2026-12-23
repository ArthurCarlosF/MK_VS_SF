import ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
"""Extended original-opponent input fixtures. One isolated native core at a time."""
from pathlib import Path
import sys,json,hashlib
W=Path(__file__).resolve().parent
prefix=(W/'capturar-validacao-scorpion.py').read_text('utf8').split('cases=[]\n',1)[0]
prefix=prefix.replace('validacao-scorpion-20261120/original','validacao-sonya-limite-20261222/original')
exec(compile(prefix,str(W/'capturar-validacao-scorpion.py'),'exec'))
cases=[];buttons=[('punch',0),('punch2',1),('kick',9),('kick2',8)]
postures={'standing':[],'guard':[10],'crouch':[5],'crouchGuard':[5,10],'air':[]}
def pair(a,b,owner):return [a,b] if owner==0 else [b,a]
def case(name,group,stance,posture,button,pad,owner=0,special=None,recipe=None,gap=85,crouchSetup=12,jumpDelay=21):
 restore(baseline);ticks([],3)
 for i in range(90):
  a=observe(state())
  if a[1]['x']-a[0]['x']<=gap:break
  ticks([7],1)
 initial=observe(state());steps=[]
 def add(a,b,n,phase):
  keys=pair(a,b,owner)
  for _ in range(n):
   if len(steps)==42:
    saved=state();obj=struct.unpack_from('<I',saved,off(0x10609d0))[0];address=off(obj)+20;rootY=struct.unpack_from('<i',saved,address)[0];probes=[]
    for n in range(33):
     delta=n/4;modified=bytearray(saved);struct.pack_into('<i',modified,address,rootY+round(delta*65536));restore(bytes(modified));before=observe(state());ticks(keys[0],1,second=keys[1]);after=observe(state());probes.append({'deltaY':delta,'before':before,'after':after,'contact':after[1]['health']<before[1]['health']})
    restore(saved);(OUTDIR/'limite-altura.json').write_text(json.dumps({'kind':'same-core RAM-only attacker-root fixture; ROM unchanged','rows':probes},indent=2),encoding='utf-8');print('BOUNDARY',[(r['deltaY'],r['contact']) for r in probes],flush=True)
   before=observe(state());ticks(keys[0],1,second=keys[1]);after=observe(state());steps.append({'phase':phase,'raw':keys,'before':before,'after':after})
 held=postures[posture]
 add([5] if stance=='crouch' else [],held,crouchSetup if stance=='crouch' else 5,'setup')
 if stance in ['airVertical','airForward'] or posture=='air':
  add(([4,7 if owner==0 else 6] if stance=='airForward' else [4]) if stance.startswith('air') else [],[4] if posture=='air' else held,3,'setup')
  add([],held,jumpDelay,'setup')
 if recipe:
  for segment in recipe:add(segment.get('owner',[]),held,segment['frames'],'attack')
 elif special:
  if special=='spear':seq=[([6 if owner==0 else 7],2),([],2),([6 if owner==0 else 7],2),([],2),([0],2)]
  elif special=='teleport':seq=[([5],2),([],2),([6 if owner==0 else 7],2),([],2),([1],2)]
  else:seq=[([10],2)]
  for keys,n in seq:add(keys,held,n,'attack')
 else:
  direction=[6 if owner==0 else 7] if stance=='back' else [5] if stance=='crouch' else []
  add(direction+[pad],held,2,'attack')
 add([5] if stance=='crouch' else [],held,170 if special else 110,'tail')
 for i in sorted(set([0,5,12,24,len(steps)-1])):
  pass # Per-frame state is retained; existing first-revision screenshots cover calibration.
 cases.append({'id':name,'group':group,'owner':owner,'stance':stance,'posture':posture,'button':button,'special':special,'initial':initial,'samples':steps})
 (OUTDIR/'progresso.json').write_text(json.dumps({'completed':len(cases),'last':name}),encoding='utf8')
 print('CASE',victim,name,[a['health'] for a in steps[-1]['after']],flush=True)
case('guard-boundary','basics','airVertical','guard','kick',9,gap=85,jumpDelay=21)
report={'character':'scorpion','victim':victim,'charIds':[initial['char_p1'],initial['char_p2']],'fps':av.timing.fps,'baselineSha256':hashlib.sha256(baseline).hexdigest(),'romModified':False,'cases':cases}
(OUTDIR/'trace.json').write_text(json.dumps(report,separators=(',',':')),encoding='utf8')
lib.retro_unload_game();lib.retro_deinit();print('DONE',victim,len(cases),flush=True)

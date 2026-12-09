"""Fresh metadata-only native basics; one core and bounded sample counts."""
from pathlib import Path
import sys,json,os,struct,time,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';E.mkdir(exist_ok=True,parents=True)
bootstrap=(W/'sondar-velocidades-sf.py').read_text('utf-8').split('rows=[];start=',1)[0]
exec(compile(bootstrap,str(W/'sondar-velocidades-sf.py'),'exec'))
DATA=Path('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/entradas/ssf2tu-68k-data-be.bin').read_bytes()
definitions=(W/'capturar-especiais-ryu.py').read_text('utf-8');a=definitions.index('def readmem(');b=definitions.index('# Character descriptors');exec(compile(definitions[a:b],str(W/'capturar-especiais-ryu.py'),'exec'))
@VIDEO
def discard_video(data,w,h,pitch):pass
lib.retro_set_video_refresh(discard_video)
source=(W/'capturar-combate-sf.py').read_text('utf-8');a=source.index("buttons=[('lp',0)");b=source.index('selected=set(',a);exec(compile(source[a:b],str(W/'capturar-combate-sf.py'),'exec'))
specs=[s for s in specs if s[0] not in ['forward','backward','jump','jumpForward','jumpBackward']]
started=time.monotonic();frames=0;status={'status':'RUNNING','active':None,'completed':[],'failed':[]}
try:
 ticks([],12)
 for ident in [f'sf-{n}' for n in range(16)]+['akuma']:
  folder=W/'basicos-sf-nativos-20261206'/ident;folder.mkdir(exist_ok=True,parents=True)
  if (folder/'manifesto.json').exists():status['completed'].append(ident);continue
  status['active']=ident;(E/'captura-sf.json').write_text(json.dumps(status,indent=2));base=(W/'recursos-nativos'/ident/'baseline.state').read_bytes();cases={}
  restore(base);ticks([],3);expected=actors(state());native=sfdata(state());slot=0 if ident=='akuma' else [0,1,2,3,13,14,10,9,4,5,6,7,12,15,11,8][int(ident.split('-')[1])]
  assert native['char_p1']==native['char_p2']==slot,(ident,'Wrong native mirror')
  assert expected[0]['logicalHealth']>0 and expected[1]['logicalHealth']>0
  before_counter=readmem(state(),0xff801d,1);ticks([],4);assert before_counter!=readmem(state(),0xff801d,1),'Native CPU did not advance'
  if ident=='akuma':assert readmem(base,0xff880b,1)==readmem(base,0xff8c0b,1)==b'\x01','Original Akuma flags missing'
  for name,setup,sequence in specs:
   if time.monotonic()-started>1200 or frames>160000:raise TimeoutError('Native SF batch bound')
   restore(base);ticks([],3)
   if 'gap' in setup:
    for _ in range(150):
     pair=actors(state())
     if pair[1]['x']-pair[0]['x']<=setup['gap']:break
     ticks([],1,second=[6])
    ticks([],6)
   if setup.get('victimHeightFixture'):
    snapshot=state();y=actors(snapshot)[1]['y']+setup['victimHeightFixture'];restore(putmem(snapshot,0xff8858,(y<<16).to_bytes(4,'big')))
   initial=actors(state());rows=[]
   for keys,count in sequence:
    for _ in range(count):
     before=state();pre=actors(before);index=len(rows);second=[]
     if setup.get('guard'):second=[7 if pre[1]['facing']<0 else 6]+([5] if setup['guard']=='low' else [])
     if setup.get('victimJump') and index<3:second=[4]
     ticks(keys,1,second=second);after=state();post=actors(after);frames+=1
     rows.append({'sample':index,'keys':keys,'secondKeys':second,'actorBefore':pre,'actors':post,'logicCounter':readmem(after,0xff801d,1)[0]})
   file=folder/(name+'.json');file.write_text(json.dumps({'id':name,'meta':setup,'initial':initial,'samples':rows,'romModified':False},separators=(',',':')))
   cases[name]={'file':file.name,'samples':len(rows),'damageObserved':initial[1]['logicalHealth']-rows[-1]['actors'][1]['logicalHealth']}
  (folder/'manifesto.json').write_text(json.dumps({'id':ident,'game':'ssf2tu','fps':av.timing.fps,'romModified':False,'baselineSha256':hashlib.sha256(base).hexdigest(),'cases':cases,'scope':'Independent native mechanics metadata, no new sprite export or source equivalence assertion.'},indent=2))
  status['completed'].append(ident);(E/'captura-sf.json').write_text(json.dumps(status,indent=2));print('SF',ident,len(cases),'frames',frames,flush=True)
 status['active']=None;status['status']='CAPTURED';(E/'captura-sf.json').write_text(json.dumps(status,indent=2))
finally:lib.retro_unload_game();lib.retro_deinit()

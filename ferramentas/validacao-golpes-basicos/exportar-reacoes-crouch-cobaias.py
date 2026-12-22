"""Native mirror captures train crouching reactions; R2/R3 pairs are held out."""
from pathlib import Path
import json,struct,sys,copy,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/validacao-rigorosa-basicos-20261209';T=Path('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/ferramentas')
sys.path.insert(0,str(T));import decodificar_mk_sprites as decoder
code=(T/'decodificar_mk_sprites.py').read_text('utf-8');exec(code[code.index('def decode_frame(addr):'):code.index("if __name__=='__main__':")].replace('assert 0xffc00000<=a<0xfffff000','assert BASE<=a<0xfffff000'),decoder.__dict__)
model=json.loads((E/'modelo-antes-reacoes-cobaias.json').read_text('utf-8'));rom=decoder.ROM
ptr=lambda a:struct.unpack_from('<I',rom,(a-decoder.BASE)//8)[0]
def sequence(slot,k):
 a=ptr(ptr(0xffb02b90+slot*32)+(30 if k==130 else k)*32)
 if k==130:
  for i in range(30):
   if ptr(a+i*32)==0:a+=(i+1)*32;break
 out=[]
 for i in range(20):
  p=ptr(a+i*32)
  if not decoder.BASE<=p<0xfffff000:break
  out.append(hex(p))
 return out
families=[4,6,7,12,28,29,30,130,33];sequences={slot:{k:sequence(slot,k) for k in families} for slot in [1,4,18]};packs={};audit=[]
def setup_palette(id):
 folder=W/'basicos-nativos-frescos-20261206'/('mk-18' if id=='scorpion' else id);m=json.loads((folder/'manifesto.json').read_text('utf-8'));idle=json.loads((folder/m['cases']['idle']['file']).read_text('utf-8'));raw=(folder/'baseline.state').read_bytes();a=idle['initial'][0];words=struct.unpack_from('<64H',raw,0x8ec19+a['paletteSlot']*512)
 decoder.PALETTE=[(decoder.expand(v>>10&31),decoder.expand(v>>5&31),decoder.expand(v&31),255 if i else 0) for i,v in enumerate(words)];decoder.CACHE.clear()
 return a['groundY']-5-a['y']
for id,slot in [('mk-4',4),('mk-1',1)]:
 folder=W/'basicos-nativos-frescos-20261206'/id;manifest=json.loads((folder/'manifesto.json').read_text('utf-8'));definition=model['definitions'][id];pack={'banks':{},'profiles':{},'moves':{}};packs[id]=pack
 def clip_for(target,name,poses):
  floor=setup_palette(target);bank=pack['banks'].setdefault(target,{'assets':{},'clips':{}});dest=W/'arena/assets/reacoes-crouch-cobaias'/target;dest.mkdir(parents=True,exist_ok=True);frames=[]
  for pose in poses:
   asset='crouch-reaction-'+pose[2:]
   if asset not in bank['assets']:
    image,meta=decoder.decode_frame(int(pose,16));image.save(dest/(asset+'.png'));bank['assets'][asset]={'file':f'assets/reacoes-crouch-cobaias/{target}/{asset}.png','width':image.width,'height':image.height,'anchor':meta['origin_in_png'],'sha256_pixels':hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()}
   x,y=bank['assets'][asset]['anchor'];frames.append({'asset':asset,'x':-x,'y':-y-floor,'sourceFacing':1,'native_pose_pointer':pose})
  bank['clips'][name]={'frames':frames,'loop':False,'sampleAligned':True}
 def mapped_poses(poses,guarded,low):
  own=sequences[slot];target=sequences[18];out=[]
  for pose in poses:
   family=next((k for k in families if pose in own[k]),None)
   if family is None:
    out.append(model['characters']['scorpion']['clips']['idle']['frames'][0]['native_pose_pointer']);continue
   ordinal=own[family].index(pose);dest=family
   if guarded and family in [6,12]:dest=6 if low else 12
   if not guarded and family in [7,28,29]:dest=7 if low else (29 if family==7 else family)
   out.append(target[dest][min(ordinal,len(target[dest])-1)])
  return out
 for button,label in [('punch','lp'),('punch2','hp'),('kick','hk'),('kick2','lk')]:
  move=definition['normalControls'][button]['crouch'];binding=pack['moves'].setdefault(move,{})
  for guarded,case in [(False,'crouch_close_'+label),(True,'crouch_guard_'+label)]:
   file=folder/manifest['cases'][case]['file'];trace=json.loads(file.read_text('utf-8'));rows=trace['samples'];hits=[i for i,r in enumerate(rows) if r['actorsBefore'][1]['health']>r['actors'][1]['health']]
   if not hits:continue
   start=hits[0];ground=trace['initial'][1]['y'];knockdown=not guarded and any(r['actors'][1]['y']<ground-1 for r in rows[start:]);ready=next((i for i in range(start+1,len(rows)) if rows[i]['actors'][1]['actionCode']==(0 if guarded else 0x303)),None)
   if ready is None:continue
   end=min(len(rows),ready+(0 if knockdown else 1));selected=rows[start:end];origin=selected[0]['actors'][1];direction=1 if origin['x']>=selected[0]['actors'][0]['x'] else -1;ownerX=selected[0]['actors'][0]['x'];heights=[max(0,ground-r['actors'][1]['y']) for r in selected];land=next((i for i in range(heights.index(max(heights))+1,len(heights)) if heights[i]==0),0) if knockdown else 0;getup=next((i for i in range(land,len(selected)) if selected[i]['actors'][1]['actionCode']==0),len(selected));samples=[];phases={}
   for i,r in enumerate(selected):
    a=r['actors'][1];phase='block' if guarded else ('hit' if i==0 else 'air' if i<land else 'down' if i<getup else 'getup') if knockdown else 'hit';p=phases.setdefault(phase,{'start':i,'end':i,'active':[],'activeCount':0});age=p['activeCount'];p['end']=i+1;p['active'].append(i);p['activeCount']+=1;samples.append({'x':(a['x']-origin['x'])*direction,'y':heights[i],'ownerX':(r['actors'][0]['x']-ownerX)*direction,'frame':i,'facing':a['facing']*direction,'phase':phase,'phaseAge':age,'paused':False,'vulnerable':not knockdown,'bodyPush':not knockdown,'hurt':[]})
   key='nativeCrouch_'+id+'_'+label+('_block' if guarded else '_hit');poses=[r['actors'][1]['pose'] for r in selected];clip_for(id,key,poses);profile=copy.deepcopy(model['profiles']['scorpion_crouch_contact_lp_None']);profile.pop('upEscape',None);profile.update({'id':key,'character':id,'clip':key,'source':str(file.relative_to(W)),'sourceSha256':hashlib.sha256(file.read_bytes()).hexdigest(),'sourceCase':case,'startSample':start,'endSample':end,'fps':manifest['fps'],'family':'block' if guarded else 'fall' if knockdown else 'standingHit','guarded':guarded,'knockdown':knockdown,'controlSamples':len(samples),'duration':len(samples)/manifest['fps'],'samples':samples,'phases':phases,'initialHeight':0,'landSample':land,'getupSample':getup,'ownerPauseSeconds':0,'earlyInputSamples':0});pack['profiles'][key]=profile
   for low in [False,True]:
    display=key+('_low' if low else '_high');ownPoses=mapped_poses(poses,guarded,low)
    if knockdown:
     own=model['characters']['scorpion']['clips']['nativeOrdinaryUppercutReaction']['frames'];ownPoses=[own[min(i,len(own)-1)]['native_pose_pointer'] for i in range(len(poses))]
    clip_for('scorpion',display,ownPoses);visual=copy.deepcopy(profile);visual.update({'id':display,'character':'scorpion','clip':display,'visualOnly':True});pack['profiles'][display]=visual
   outcome='block' if guarded else 'hit';binding[outcome]=key
   ownerEnd=next((i for i in range(start+1,len(rows)) if rows[i]['actors'][0]['actionCode'] in [0x302,0x303]),None)
   if ownerEnd is not None:
    ownerClip=key+'_owner';clip_for(id,ownerClip,[r['actors'][0]['pose'] for r in rows[start:ownerEnd]]);binding[outcome+'Return']={'clip':ownerClip,'frames':ownerEnd-start}
   audit.append({'character':id,'move':move,'outcome':outcome,'profile':key,'samples':len(samples),'source':profile['source'],'sourceSha256':profile['sourceSha256']})
js="""/* Crouching attacks use native mirror reactions, independently checked on pair replays. */
(function(s){const packs=PACK;for(const p of Object.values(packs)){for(const[id,b]of Object.entries(p.banks)){Object.assign(s.ARENA_ASSETS.characters[id].assets,b.assets);Object.assign(s.ARENA_ASSETS.characters[id].clips,b.clips);}Object.assign(s.FIGHT_DATA.reactions,p.profiles);}
const R=s.FightReactions,select=R.select,start=R.start,frame=R.frame;
R.select=function(g,a,p,m,guarded){const b=packs[a.id]?.moves[a.action?.name];if(b&&(p.id===a.id||p.id==='scorpion')&&!p.airborne){const id=b[guarded?'block':'hit'];if(id)return R.profile(g,id);}return select(g,a,p,m,guarded);};
R.start=function(g,p,a,profile,options){const prior={state:p.state,frame:p.frame,low:!!p.input.down};const ok=start(g,p,a,profile,options);if(ok&&p.id==='scorpion'&&profile.id.startsWith('nativeCrouch_')){p.reaction.nativeCrouchVisual=profile.id+(prior.low?'_low':'_high');R.apply(g,p,0);}return ok;};
R.frame=function(g,p,profile,row,index){const id=p.reaction?.nativeCrouchVisual;if(id&&profile.id.startsWith('nativeCrouch_'))return {profile:R.profile(g,id),index};return frame(g,p,profile,row,index);};
const Base=s.FightArena;s.FightArena=class NativeCrouchPairArena extends Base{hit(a,b,m,name){const action=a.action,ok=super.hit(a,b,m,name),binding=packs[a.id]?.moves[action?.name];if(ok&&binding&&a.action===action&&!action.nativeCrouchReturn){const outcome=action.contactResult==='block'?'block':'hit',spec=binding[outcome+'Return'];if(spec)action.nativeCrouchReturn={...spec,at:this.elapsed};}return ok;}updatePlayer(a,dt){super.updatePlayer(a,dt);const r=a.action?.nativeCrouchReturn;if(r&&!a.reaction){this.state(a,r.clip);a.frame=Math.min(r.frames-1,Math.max(0,Math.floor((this.elapsed-r.at+1e-9)*this.bank[a.id].fps)));a.clock=0;}}};
s.NATIVE_CROUCH_PAIR_STATUS={references:AUDIT,independentValidationComplete:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACK',json.dumps(packs,separators=(',',':'))).replace('AUDIT',json.dumps(audit,separators=(',',':')))
(W/'arena/basicos-reacoes-crouch-cobaias.js').write_text(js,encoding='utf-8');(E/'reacoes-crouch-cobaias-exportadas.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;text=p.read_text('utf-8')
 if rel.endswith('.cjs'):text=text.replace("'basicos-retorno-contato-scorpion']","'basicos-retorno-contato-scorpion','basicos-reacoes-crouch-cobaias']")
 elif 'src="basicos-reacoes-crouch-cobaias.js' not in text:text=text.replace('<script src="sf-special-help.js','<script src="basicos-reacoes-crouch-cobaias.js?v=crouch-pair-1"></script><script src="sf-special-help.js')
 p.write_text(text,encoding='utf-8')
print('Native crouch profiles:',len(audit))

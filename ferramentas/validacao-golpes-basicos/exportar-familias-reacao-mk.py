"""Map native high/low/guard animation entries across own MK ROM masters."""
from pathlib import Path
import json,struct,sys,copy,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/validacao-rigorosa-basicos-20261209';T=Path('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/ferramentas');sys.path.insert(0,str(T));import decodificar_mk_sprites as decoder
code=(T/'decodificar_mk_sprites.py').read_text('utf-8');exec(code[code.index('def decode_frame(addr):'):code.index("if __name__=='__main__':")].replace('assert 0xffc00000<=a<0xfffff000','assert BASE<=a<0xfffff000'),decoder.__dict__)
rom=decoder.ROM;off=lambda a:(a-decoder.BASE)//8;ptr=lambda a:struct.unpack_from('<I',rom,off(a))[0];model=json.loads((E/'modelo-antes-hit-familias.json').read_text('utf-8'));sourceBank=model['characters']['scorpion']['bank'];sourceMaster=ptr(0xffb02b90+18*32)
def sequence(master,index):
 address=ptr(master+(30 if index==130 else index)*32);out=[]
 if index==130:
  for k in range(30):
   if ptr(address+k*32)==0:address+=(k+1)*32;break
 for i in range(20):
  pose=ptr(address+i*32)
  if pose==0:break
  if pose<decoder.BASE:return []
  out.append(hex(pose))
 return out
families={i:sequence(sourceMaster,i) for i in [28,29,12,6,4,7,30,130,33]};sourceIdle={f.get('native_pose_pointer') for f in sourceBank['clips']['idle']['frames']};packs={};proof=[];pending=[]
for id,slot in [('mk-4',4),('mk-1',1)]:
 ownMaster=ptr(0xffb02b90+slot*32);ownFamilies={i:sequence(ownMaster,i) for i in families};mapping={}
 for family,poses in families.items():
  if not ownFamilies[family] or (len(poses)!=len(ownFamilies[family]) and family not in [30,33]):continue
  for i,pose in enumerate(poses):mapping[pose]={'pose':ownFamilies[family][min(i,len(ownFamilies[family])-1)],'family':family}
 fresh=W/'basicos-nativos-frescos-20261206'/id;manifest=json.loads((fresh/'manifesto.json').read_text('utf-8'));idle=json.loads((fresh/manifest['cases']['idle']['file']).read_text('utf-8'));raw=(fresh/'baseline.state').read_bytes();slotPalette=idle['initial'][0]['paletteSlot'];words=struct.unpack_from('<64H',raw,0x8ec19+slotPalette*512);decoder.PALETTE=[(decoder.expand(v>>10&31),decoder.expand(v>>5&31),decoder.expand(v&31),255 if i else 0) for i,v in enumerate(words)];decoder.CACHE.clear();floor=idle['initial'][0]['groundY']-5-idle['initial'][0]['y'];dest=W/'arena/assets/reacoes-familias-mk'/id;dest.mkdir(parents=True,exist_ok=True);pack={'assets':{},'clips':{},'profiles':{},'bindings':{}}
 for key,profile in model['profiles'].items():
  if profile['character']!='scorpion' or profile.get('visualOnly'):continue
  clip=sourceBank['clips'].get(profile['clip'])
  if not clip:continue
  poses=[f.get('native_pose_pointer') for f in clip['frames']]
  if not any(p in mapping for p in poses):continue
  leading=next((i for i,p in enumerate(poses) if p not in sourceIdle),len(poses))
  if any(p not in mapping and not (i<leading and p in sourceIdle) for i,p in enumerate(poses)):pending.append({'target':id,'profile':key,'reason':'Non-hit/guard or missing native pose'});continue
  frames=[];priorFrames=[];familyKinds=set()
  for i,pose in enumerate(poses):
   if pose not in mapping:
    priorFrames.append(i);frames.append(copy.deepcopy(model['characters'][id]['bank']['clips']['idle']['frames'][0]));continue
   mapped=mapping[pose];familyKinds.add(mapped['family']);ownPose=mapped['pose'];asset='family-'+ownPose[2:]
   if asset not in pack['assets']:
    image,meta=decoder.decode_frame(int(ownPose,16));image.save(dest/(asset+'.png'));pack['assets'][asset]={'file':f'assets/reacoes-familias-mk/{id}/{asset}.png','width':image.width,'height':image.height,'anchor':meta['origin_in_png'],'sha256_pixels':hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()}
   x,y=pack['assets'][asset]['anchor'];frames.append({'asset':asset,'x':-x,'y':-y-floor,'sourceFacing':1,'native_pose_pointer':ownPose})
  name='nativeFamily_'+key;pack['clips'][name]={'frames':frames,'loop':False,'sampleAligned':True};display=copy.deepcopy(profile);display.update({'id':id+'_'+name,'character':id,'clip':name,'visualOnly':True,'nativeRomReactionFamilies':sorted(familyKinds)});pack['profiles'][display['id']]=display;binding={'display':display['id'],'priorFrames':priorFrames};pack['bindings'][key]=binding
  if profile.get('guarded') and familyKinds.intersection({12,6}):
   lowFrames=copy.deepcopy(frames)
   for frame in lowFrames:
    pose=frame.get('native_pose_pointer')
    if pose not in ownFamilies[12]:continue
    lowPose=ownFamilies[6][ownFamilies[12].index(pose)];asset='family-'+lowPose[2:]
    if asset not in pack['assets']:
     image,meta=decoder.decode_frame(int(lowPose,16));image.save(dest/(asset+'.png'));pack['assets'][asset]={'file':f'assets/reacoes-familias-mk/{id}/{asset}.png','width':image.width,'height':image.height,'anchor':meta['origin_in_png'],'sha256_pixels':hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()}
    x,y=pack['assets'][asset]['anchor'];frame.update({'asset':asset,'x':-x,'y':-y-floor,'native_pose_pointer':lowPose})
   guardFrames=[copy.deepcopy(f) for f in lowFrames if f.get('native_pose_pointer') in ownFamilies[6][1:]]
   if guardFrames and guardFrames[0].get('native_pose_pointer')==ownFamilies[6][-1]:guardFrames=guardFrames[1:]
   if guardFrames:lowFrames=(guardFrames+[copy.deepcopy(guardFrames[-1])]*len(frames))[:len(frames)]
   lowName=name+'_preparedLow';pack['clips'][lowName]={'frames':lowFrames,'loop':False,'sampleAligned':True};low=copy.deepcopy(display);low.update({'id':id+'_'+lowName,'clip':lowName});pack['profiles'][low['id']]=low;binding['preparedLowDisplay']=low['id']
  if '_crouch_contact_' in key and not profile.get('guarded') and not profile.get('knockdown') and familyKinds.intersection({28,29}):
   duckFrames=copy.deepcopy(frames)
   for frame in duckFrames:
    pose=frame.get('native_pose_pointer');kind=next((k for k in [28,29] if pose in ownFamilies[k]),None)
    if kind is None:continue
    ownPose=ownFamilies[7][ownFamilies[kind].index(pose)];asset='family-'+ownPose[2:]
    if asset not in pack['assets']:
     image,meta=decoder.decode_frame(int(ownPose,16));image.save(dest/(asset+'.png'));pack['assets'][asset]={'file':f'assets/reacoes-familias-mk/{id}/{asset}.png','width':image.width,'height':image.height,'anchor':meta['origin_in_png'],'sha256_pixels':hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()}
    x,y=pack['assets'][asset]['anchor'];frame.update({'asset':asset,'x':-x,'y':-y-floor,'native_pose_pointer':ownPose})
   if id=='mk-1' and key in ['scorpion_crouch_contact_lp_None','scorpion_crouch_contact_hk_None']:
    femaleName=name+'_nativeFemaleLow';pack['clips'][femaleName]={'frames':copy.deepcopy(duckFrames),'loop':False,'sampleAligned':True};female=copy.deepcopy(display);female.update({'id':id+'_'+femaleName,'clip':femaleName});pack['profiles'][female['id']]=female;binding['femaleLowDisplay']=female['id']
   crouchFrame=copy.deepcopy(model['characters'][id]['bank']['clips']['crouch']['frames'][-1]);duckFrames=duckFrames[1:]+[crouchFrame]
   duckName=name+'_preparedDuck';pack['clips'][duckName]={'frames':duckFrames,'loop':False,'sampleAligned':True};duck=copy.deepcopy(display);duck.update({'id':id+'_'+duckName,'clip':duckName});pack['profiles'][duck['id']]=duck;binding['preparedDuckDisplay']=duck['id']
  proof.append({'target':id,'sourceProfile':key,'families':sorted(familyKinds),'frames':len(frames),'priorFrames':priorFrames})
 packs[id]=pack
js="""/* Preserve original MK impact family and per-frame timing in victim-owned art. */
(function(s){const packs=PACKS;for(const[id,p]of Object.entries(packs)){Object.assign(s.ARENA_ASSETS.characters[id].assets,p.assets);Object.assign(s.ARENA_ASSETS.characters[id].clips,p.clips);Object.assign(s.FIGHT_DATA.reactions,p.profiles);}
const R=s.FightReactions,start=R.start,frame=R.frame,update=R.update;
R.start=function(g,p,a,profile,options){const prior={state:p.state,frame:p.frame,preparedCrouch:!!p.input.down&&['crouch','crouchGuard'].includes(p.state),preparedLow:!!p.input.down&&['crouch','crouchGuard'].includes(p.state)&&p.nativeBasicBlockCrouched!==false},ok=start(g,p,a,profile,options);if(ok&&packs[p.id]?.bindings[profile.id]){const id='nativePrior_'+p.id+'_'+prior.state,clip=g.clip(p,prior.state);g.data.reactions[id]??={...profile,id,character:p.id,clip:prior.state,samples:Array.from({length:clip.frames.length},()=>profile.samples[0])};p.reaction.nativePriorVisual={...prior,profile:id};R.apply(g,p,0);}return ok;};
R.frame=function(g,p,profile,row,index){const rt=p.reaction,binding=packs[p.id]?.bindings[profile.id];if(binding&&!rt.nativeBasicVisual){if(binding.priorFrames.includes(index)&&rt.nativePriorVisual&&!(rt.nativePriorVisual.preparedLow&&binding.preparedLowDisplay)&&!(rt.nativePriorVisual.preparedCrouch&&binding.preparedDuckDisplay)){const own=rt.nativePriorVisual,clip=g.clip(p,own.state);return {profile:R.profile(g,own.profile),index:Math.min(own.frame,clip.frames.length-1)};}const display=R.profile(g,rt.nativePriorVisual?.preparedLow&&binding.preparedLowDisplay?binding.preparedLowDisplay:rt.nativePriorVisual?.preparedCrouch&&binding.preparedDuckDisplay?binding.preparedDuckDisplay:binding.femaleLowDisplay||binding.display);return {profile:display,index:Math.min(index,display.samples.length-1)};}return frame(g,p,profile,row,index);};
R.update=function(g,p,dt){const rt=p.reaction,profile=rt&&R.profile(g,rt.profile);if(profile&&packs[p.id]&&rt.nativePriorVisual?.preparedCrouch&&p.input.down){const next=Math.floor((rt.time+dt+1e-9)*profile.fps),row=profile.samples[Math.min(next,profile.samples.length-1)];if((profile.id==='scorpion_airForward_hk'&&row.phase==='getup')||(['scorpion_air_airVertical_lp_late__hit','scorpion_airForward_hp'].includes(profile.id)&&next>=profile.samples.length-1)){R.finish(g,p);return false;}}return update(g,p,dt);};
s.NATIVE_MK_REACTION_FAMILY_STATUS={romSha256:SHA,bindings:PROOF,pending:PENDING,independentValidationComplete:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACKS',json.dumps(packs,separators=(',',':'))).replace('SHA',json.dumps(hashlib.sha256(rom).hexdigest())).replace('PROOF',json.dumps(proof,separators=(',',':'))).replace('PENDING',json.dumps(pending,separators=(',',':')))
(W/'arena/basicos-reacoes-familias-mk.js').write_text(js,encoding='utf-8');(E/'familias-reacao-exportadas.json').write_text(json.dumps({'bindings':proof,'pending':pending,'romSha256':hashlib.sha256(rom).hexdigest()},indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;s=p.read_text('utf-8')
 if rel.endswith('.cjs'):s=s.replace("'basicos-janelas-scorpion']","'basicos-janelas-scorpion','basicos-reacoes-familias-mk']")
 elif 'src="basicos-reacoes-familias-mk.js' not in s:s=s.replace('<script src="sf-special-help.js','<script src="basicos-reacoes-familias-mk.js?v=familias-1"></script><script src="sf-special-help.js')
 p.write_text(s,encoding='utf-8')
print('ROM family mappings',len(proof),'pending',len(pending))

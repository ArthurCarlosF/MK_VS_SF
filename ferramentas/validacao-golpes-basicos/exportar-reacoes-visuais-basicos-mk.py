"""Own victim poses for a measured basic contact; keep physical reaction separate."""
from pathlib import Path
import json,struct,sys,copy,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/validacao-rigorosa-basicos-20261209';T=Path('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/ferramentas');sys.path.insert(0,str(T));import decodificar_mk_sprites as decoder
source=(T/'decodificar_mk_sprites.py').read_text('utf-8');exec(source[source.index('def decode_frame(addr):'):source.index("if __name__=='__main__':")].replace('assert 0xffc00000<=a<0xfffff000','assert BASE<=a<0xfffff000'),decoder.__dict__)
model=json.loads((E/'modelo-reacoes-antes.json').read_text('utf-8'));audit=json.loads((E/'validacao-scorpion-r2-20261120-reacoes-mk.json').read_text('utf-8'));packs={};bindings={};proof=[];conflicts=[]
for result in audit['results']:
 if not result.get('contact') or result['side']!=1 or len(result.get('bindings',[]))!=1:continue
 binding=result['bindings'][0];original=model['profiles'].get(binding.get('profile'))
 if not original or original['knockdown']:continue # Full falls/getups need their own phase audit.
 id=binding['target'];native='mk-18' if id=='scorpion' else id;baseline=(W/'recursos-nativos'/native/'baseline.state').read_bytes();off=lambda a:0x2c19+(a-0x1000000)//8;obj=struct.unpack_from('<I',baseline,off(0x10609d0))[0];objOffset=off(obj);slot=struct.unpack_from('<H',baseline,objOffset+28)[0] if False else None
 # Palette words are preserved in the existing independent native mirror.
 fresh=W/'basicos-nativos-frescos-20261206'/native;manifest=json.loads((fresh/'manifesto.json').read_text('utf-8'));idle=json.loads((fresh/manifest['cases']['idle']['file']).read_text('utf-8'));slot=idle['initial'][0]['paletteSlot'];baseline=(fresh/'baseline.state').read_bytes();words=struct.unpack_from('<64H',baseline,0x8ec19+slot*512);decoder.PALETTE=[(decoder.expand(v>>10&31),decoder.expand(v>>5&31),decoder.expand(v&31),255 if i else 0) for i,v in enumerate(words)];decoder.CACHE.clear();floor=idle['initial'][0]['groundY']-5-idle['initial'][0]['y']
 sourceFile=W/'evidencias/validacao-scorpion-r2-20261120/original'/result['rival']/'trace.json';capture=json.loads(sourceFile.read_text('utf-8'));case=next(c for c in capture['cases'] if c['id']==result['case']);port=1-case['owner'];start=result['firstContact'];nativeRows=case['samples'][start:start+len(original['samples'])]
 if len(nativeRows)!=len(original['samples']):continue
 poses=[r['after'][port]['pose'] for r in nativeRows];key=binding['key'];signature=hashlib.sha256(json.dumps(poses).encode()).hexdigest()
 if key in bindings:
  if bindings[key]['signature']!=signature:conflicts.append({'key':key,'case':case['id']})
  continue
 pack=packs.setdefault(id,{'assets':{},'clips':{},'profiles':{}});dest=W/'arena/assets/reacoes-basicos-medidas-20261209'/id;dest.mkdir(parents=True,exist_ok=True);frames=[]
 for pose in poses:
  asset='reaction-basic-'+pose[2:]
  if asset not in pack['assets']:
   image,meta=decoder.decode_frame(int(pose,16));image.save(dest/(asset+'.png'));pack['assets'][asset]={'file':f'assets/reacoes-basicos-medidas-20261209/{id}/{asset}.png','width':image.width,'height':image.height,'anchor':meta['origin_in_png'],'sha256_pixels':hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()}
  x,y=pack['assets'][asset]['anchor'];frames.append({'asset':asset,'x':-x,'y':-y-floor,'sourceFacing':1,'native_pose_pointer':pose})
 name='nativeBasicVisual_'+str(len(proof));pack['clips'][name]={'frames':frames,'loop':False,'sampleAligned':True};display=copy.deepcopy(original);display.update({'id':name,'character':id,'clip':name,'visualOnly':True,'sourceCase':case['id'],'sourceSha256':hashlib.sha256(sourceFile.read_bytes()).hexdigest()});pack['profiles'][name]=display;bindings[key]={'display':name,'signature':signature,'physicalProfile':original['id']};proof.append({'key':key,'display':name,'physicalProfile':original['id'],'frames':len(frames),'sourceCase':case['id'],'sourceFile':str(sourceFile.relative_to(W)),'sourceSha256':display['sourceSha256'],'independentValidationPending':True})
for conflict in conflicts:bindings.pop(conflict['key'],None)
approvalFile=E/'reacoes-visuais-aprovadas.json'
approval=json.loads(approvalFile.read_text('utf-8')) if approvalFile.exists() else {'keys':[]}
bindings={key:row for key,row in bindings.items() if key in approval['keys']}
enabledDisplays={b['display'] for b in bindings.values()}
for pack in packs.values():
 pack['profiles']={key:p for key,p in pack['profiles'].items() if key in enabledDisplays};pack['clips']={key:c for key,c in pack['clips'].items() if key in enabledDisplays};used={f['asset'] for c in pack['clips'].values() for f in c['frames']};pack['assets']={key:a for key,a in pack['assets'].items() if key in used}
packs={id:pack for id,pack in packs.items() if pack['profiles']}
js="""/* Measured victim-owned basic reaction visuals; physical paths stay separate. */
(function(s){const packs=PACKS,bindings=BINDINGS;for(const[id,p]of Object.entries(packs)){Object.assign(s.ARENA_ASSETS.characters[id].assets,p.assets);Object.assign(s.ARENA_ASSETS.characters[id].clips,p.clips);Object.assign(s.FIGHT_DATA.reactions,p.profiles);}
const R=s.FightReactions,start=R.start,frame=R.frame;
R.start=function(g,p,a,profile,options={}){const guarded=options.guarded??profile?.guarded,key=[a.id,p.id,a.action?.name||'',a.airborne?a.jumpKind:'ground',p.airborne?'air':p.input.down?'crouch':'standing',guarded?'block':'hit'].join('|'),binding=bindings[key],ok=start(g,p,a,profile,options);if(ok&&binding&&profile.id===binding.physicalProfile){p.reaction.nativeBasicVisual=binding.display;R.apply(g,p,0);}return ok;};
R.frame=function(g,p,profile,row,index){if(p.reaction?.nativeBasicVisual){const display=R.profile(g,p.reaction.nativeBasicVisual);if(display)return {profile:display,index:Math.min(index,display.samples.length-1)};}return frame(g,p,profile,row,index);};
s.NATIVE_BASIC_REACTION_VISUAL_STATUS={bindings:PROOF,conflicts:CONFLICTS,independentlyValidatedKeys:APPROVED,scope:'Victim visual sequence only; full basic attack validation remains pending.'};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACKS',json.dumps(packs,separators=(',',':'))).replace('BINDINGS',json.dumps(bindings,separators=(',',':'))).replace('PROOF',json.dumps(proof,separators=(',',':'))).replace('CONFLICTS',json.dumps(conflicts,separators=(',',':'))).replace('APPROVED',json.dumps(sorted(bindings),separators=(',',':')))
(W/'arena/basicos-reacoes-visuais-mk.js').write_text(js,encoding='utf-8');(E/'reacoes-visuais-exportadas.json').write_text(json.dumps({'bindings':proof,'conflicts':conflicts,'enabled':len(bindings),'independentValidationComplete':False},indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;text=p.read_text('utf-8')
 if rel.endswith('.cjs'):text=text.replace("'basicos-recuperacao-sem-contato-mk']","'basicos-recuperacao-sem-contato-mk','basicos-reacoes-visuais-mk']")
 elif 'src="basicos-reacoes-visuais-mk.js' not in text:text=text.replace('<script src="sf-special-help.js','<script src="basicos-reacoes-visuais-mk.js?v=reacoes-20261209-1"></script><script src="sf-special-help.js')
 p.write_text(text,encoding='utf-8')
print('Measured basic reaction visual bindings:',len(bindings),'; conflicting bindings withheld:',len(conflicts),'; independent comparison pending')

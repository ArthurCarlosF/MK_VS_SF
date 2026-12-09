"""Slot 23 uses the exact slot-18 animation master, with its own palette/strikes."""
from pathlib import Path
import json,struct,sys,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';T=Path('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/ferramentas');sys.path.insert(0,str(T));import decodificar_mk_sprites as decoder
source=(T/'decodificar_mk_sprites.py').read_text();exec(source[source.index('def decode_frame(addr):'):source.index("if __name__=='__main__':")].replace('assert 0xffc00000<=a<0xfffff000','assert BASE<=a<0xfffff000'),decoder.__dict__)
rom=decoder.ROM;off=lambda a:(a-decoder.BASE)//8;ptr=lambda a:struct.unpack_from('<I',rom,off(a))[0];master18=ptr(0xffb02b90+18*32);master23=ptr(0xffb02b90+23*32);assert master18==master23
pal=ptr(0xffb04c20+23*32);n=struct.unpack_from('<H',rom,off(pal))[0];words=struct.unpack_from('<'+str(n)+'H',rom,off(pal)+2);decoder.PALETTE=[(decoder.expand(v>>10&31),decoder.expand(v>>5&31),decoder.expand(v&31),255 if i else 0) for i,v in enumerate(words)];decoder.CACHE.clear()
s=json.loads((E/'noob-comum-estado.json').read_text());bank=s['scorpion']['bank'];scorpion=s['scorpion']['definition'];noob=s['noob-saibot']['definition'];mapping={};packs={'assets':{},'clips':{},'moves':{},'ranges':{}};audit=[];pending=[]
for button in ['punch','punch2','kick','kick2']:
 a=noob['normalControls'][button];b=scorpion['normalControls'][button]
 for variant in ['crouch','airVertical','airDirectional','back']:
  if a.get(variant) and b.get(variant):mapping.setdefault(a[variant],b[variant])
 mapping[a['standing']['far']]=b['standing']['far']
 if button!='punch':mapping[a['standing']['near']]=b['standing']['near'];packs['ranges'][button]=b['standing']['nearRange']
mapping['crouch_hp']=scorpion['normalControls']['punch2']['crouch']
allowed=['startup','active','recovery','sampleRate','activeRanges','holdContactUntilLanding','nativeLandingContact','contactResponse','hitstop','blockHitstop','hitstun','blockstun','push','rootMotion','sourceSamples','nativePoseTimeline','timing']
dest=W/'arena/assets/basicos-noob-compartilhados-20261207';dest.mkdir(parents=True,exist_ok=True)
for name,original in mapping.items():
 m=scorpion['moves'][original];sourceFrames=bank['clips'][m['clip']]['frames'];timeline=m.get('nativePoseTimeline',[]);poses=[f.get('native_pose_pointer') or (timeline[i] if i<len(timeline) else None) for i,f in enumerate(sourceFrames)]
 if not all(poses):pending.append({'move':name,'source':original,'reason':'Missing native pose metadata'});continue
 frames=[]
 for pose in poses:
  address=int(pose,16);key='shared-'+pose[2:]
  if key not in packs['assets']:
   image,meta=decoder.decode_frame(address);image.save(dest/(key+'.png'));packs['assets'][key]={'file':f'assets/basicos-noob-compartilhados-20261207/{key}.png','width':image.width,'height':image.height,'anchor':meta['origin_in_png'],'sha256_pixels':hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()}
  anchor=packs['assets'][key]['anchor'];frames.append({'asset':key,'x':-anchor[0],'y':-anchor[1]-134,'sourceFacing':1,'native_pose_pointer':pose})
 clip='nativeSharedBasic_'+name;packs['clips'][clip]={'frames':frames,'loop':False,'sampleAligned':True};patch={k:m[k] for k in allowed if k in m};patch['clip']=clip;patch['sharedNativeBasicEvidence']={'animationMaster':hex(master23),'originalSlot':18,'ownSlot':23,'ownPalette':hex(pal),'referenceMove':original,'scope':'Exact shared native animation master; retain slot-23 strike geometry/damage and the existing Noob-specific commands and sequence rules.'};packs['moves'][name]=patch;audit.append({'move':name,'referenceMove':original,'frames':len(frames)})
js="""/* Original shared ninja animations, with Noob's own native palette/strikes. */
(function(s){const p=PACK,b=s.ARENA_ASSETS.characters['noob-saibot'],d=s.FIGHT_DATA.characters['noob-saibot'];Object.assign(b.assets,p.assets);Object.assign(b.clips,p.clips);for(const[name,patch]of Object.entries(p.moves)){Object.assign(d.moves[name],patch);if(!patch.activeRanges)delete d.moves[name].activeRanges;}for(const[button,range]of Object.entries(p.ranges))d.normalControls[button].standing.nearRange=range;s.NATIVE_NOOB_SHARED_BASIC_STATUS={moves:AUDIT,pending:PENDING,animationMaster:MASTER,ownPalette:PALETTE,completeFidelityValidated:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACK',json.dumps(packs,separators=(',',':'))).replace('AUDIT',json.dumps(audit,separators=(',',':'))).replace('PENDING',json.dumps(pending,separators=(',',':'))).replace('MASTER',json.dumps(hex(master23))).replace('PALETTE',json.dumps(hex(pal)))
(W/'arena/basicos-noob-compartilhados.js').write_text(js,encoding='utf-8');(E/'noob-basicos-compartilhados.json').write_text(json.dumps({'moves':audit,'pending':pending,'animationMaster18':hex(master18),'animationMaster23':hex(master23),'palette23':hex(pal),'romSha256':hashlib.sha256(rom).hexdigest()},indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;text=p.read_text('utf-8')
 if rel.endswith('.cjs'):text=text.replace("'basicos-chefes-medidos']","'basicos-chefes-medidos','basicos-noob-compartilhados']")
 elif 'src="basicos-noob-compartilhados.js' not in text:text=text.replace('<script src="sf-special-help.js','<script src="basicos-noob-compartilhados.js?v=basicos-20261207-1"></script><script src="sf-special-help.js')
 p.write_text(text,encoding='utf-8')
print('Shared native Noob basics:',len(audit),'moves;',len(pending),'pending')

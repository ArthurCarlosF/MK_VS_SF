"""Read CPS2 normal rectangles directly from each displayed native pose."""
from pathlib import Path
import json,struct,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';snapshot=json.loads((E/'sf-estado-atual.json').read_text());rom=Path('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/entradas/ssf2tu-68k-data-be.bin').read_bytes();names=json.loads((E/'dano-sf-extraido.json').read_text())['characters'];packs={};audit=[];push={}
for id,s in snapshot.items():
 if id=='ryu':continue # Independently calibrated Ryu timing stays separate.
 folder=W/'basicos-sf-nativos-20261206'/id;initial=json.loads((folder/'idle.json').read_text())['initial'][0];table=struct.unpack_from('>I',bytes.fromhex(initial['runtime']),0x34)[0];moves={}
 push[id]={}
 for clip in s['bank']['clips'].values():
  for frame in clip['frames']:
   pose=int(frame.get('native_pose_pointer','0'),16) if frame else 0
   if not 0<pose<len(rom)-16:continue
   index=rom[pose+13]
   if index:
    address=table+struct.unpack_from('>h',rom,table+8)[0]+index*4;x,y,rx,ry=struct.unpack_from('>bbBB',rom,address);push[id][hex(pose)]={'x':(-x-rx)*1.25,'y':(y-ry)*1.25,'w':rx*2*1.25,'h':ry*2*1.25}
 for name in names[id]:
  move=s['definition']['moves'][name];frames=s['bank']['clips'][move['clip']]['frames'];attack=[];damage=[];known=0
  for i,f in enumerate(frames):
   pose=int(f.get('native_pose_pointer','0'),16) if f else 0
   if not 0<pose<len(rom)-16:
    attack.append(move.get('attackTimeline',[[]]*len(frames))[i] if i<len(move.get('attackTimeline',[])) else []);damage.append(move.get('nativeSFBasicDamage',[])[i] if i<len(move.get('nativeSFBasicDamage',[])) else None);continue
   known+=1;index=rom[pose+12]
   if not index:attack.append([]);damage.append(None);continue
   address=table+struct.unpack_from('>h',rom,table+6)[0]+index*16;x,y,rx,ry=struct.unpack_from('>bbBB',rom,address)
   if rom[address+5]>=128:x=-rom[address+5]
   attack.append([{'x':(-x-rx)*1.25,'y':(y-ry)*1.25,'w':rx*2*1.25,'h':ry*2*1.25}]);damage.append({'class':rom[address+4]&63,'rngHigh':rom[address+9],'rngLow':rom[address+10],'address':hex(address)})
  moves[name]={'attackTimeline':attack,'nativeSFBasicDamage':damage,'nativeSfInclusiveContact':True,'nativePoseGeometry':True}
  caseName=name.replace('stand_near_whiff_','stand_near_hit_');sourceFile=folder/(caseName+'.json')
  if sourceFile.exists() and not move['air']:
   t=json.loads(sourceFile.read_text());edge=6 if name.startswith('crouch_') else 0;commit=next((r['sample'] for r in t['samples'][edge:] if r['actors'][0]['state'][1]==10),None)
   if commit is not None:moves[name]['guardThreatDelay']=max(0,commit-edge+1)/move['sampleRate']
  audit.append({'id':id,'move':name,'knownPoseFrames':known,'frames':len(frames),'table':hex(table)})
 packs[id]=moves
vegaFile=W/'basicos-sf-nativos-20261206/sf-14/crouch_whiff_hk.json';vega=json.loads(vegaFile.read_text());trajectory=[];started=False
for row in vega['samples'][6:]:
 actor=row['actorBefore'][0]
 if actor['state'][1]==10:started=True
 elif started:break
 if bytes.fromhex(actor['runtime'])[0x47]:continue
 trajectory.append((row['actors'][0]['x']-vega['initial'][0]['x'])*1.25)
packs['sf-14']['crouch_whiff_hk']['rootMotion']=trajectory
packs['sf-14']['crouch_whiff_hk']['rootMotionEvidence']={'file':str(vegaFile.relative_to(W)),'sha256':hashlib.sha256(vegaFile.read_bytes()).hexdigest(),'nativeHitstopRemoved':True}
js="""/* Native CPS2 rectangle descriptors bound to the displayed normal pose. */
(function(s){const packs=PACKS;for(const[id,moves]of Object.entries(packs))for(const[name,patch]of Object.entries(moves)){const m=s.FIGHT_DATA.characters[id].moves[name];Object.assign(m,patch);delete m.activeRanges;}
// The native comparison uses BHI: exactly touching edges count as contact.
const overlap=s.FightCollision.overlap;s.FightCollision.overlap=(a,b)=>a.nativeSfInclusiveContact||b.nativeSfInclusiveContact?a.left<=b.right&&a.right>=b.left&&a.bottom<=b.top&&a.top>=b.bottom:overlap(a,b);
const Base=s.FightArena;s.FightArena=class NativeSfNormalGeometryArena extends Base{
 activeBox(p,action=p.action){const box=super.activeBox(p,action);if(box&&action&&this.definition(p).moves[action.name]?.nativeSfInclusiveContact)box.nativeSfInclusiveContact=true;return box;}
};
// Dee Jay's grounded close HK hits standing guard, but crouching guard stops it
// in both isolated original input captures. Preserve that native low property.
s.FIGHT_DATA.characters['sf-13'].moves.stand_near_whiff_hk.level='low';
s.NATIVE_SF_NORMAL_GEOMETRY_STATUS={romSha256:SHA,bindings:AUDIT,fullFidelityValidated:false};
// CPS2 changes the push rectangle with the current pose. In particular a
// crouching Hawk is wider than an idle Hawk; keep that physical distinction.
const push=PUSH,resolve=s.FightMovement.resolve;s.FightMovement.resolve=function(g){
 const ordered=[...g.players].sort((a,b)=>a.x-b.x),[a,b]=ordered;
 const eligible=g.players.length===2&&[a,b].every(p=>push[p.id]&&!p.airborne&&p.y===0&&(!p.reaction||p.reaction.bodyPush)&&(!g.bodyCollidable||g.bodyCollidable(p)));
 const boxes=eligible?[a,b].map(p=>{const pose=g.clip(p,p.state).frames[p.frame]?.native_pose_pointer,box=push[p.id]?.[pose];return box?s.FightCollision.box(p,box):null;}):null;
 if(!boxes?.every(Boolean))return resolve(g);
 const collidable=g.bodyCollidable;g.bodyCollidable=()=>false;try{resolve(g);}finally{if(collidable)g.bodyCollidable=collidable;else delete g.bodyCollidable;}
 const [left,right]=boxes,overlap=left.right-right.left,tick=Math.floor(g.elapsed*s.ARENA_ASSETS.characters[a.id].fps+1e-8);
 if(overlap>0&&left.bottom<right.top&&left.top>right.bottom&&g._sfBasicPushTick!==tick){g._sfBasicPushTick=tick;const shift=Math.min(overlap/2,2.5);a.x-=shift;b.x+=shift;const edge=s.ARENA_RULES.edge,max=s.ARENA_RULES.width-edge;if(a.x<edge){b.x+=edge-a.x;a.x=edge;}if(b.x>max){a.x-=b.x-max;b.x=max;}}
};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACKS',json.dumps(packs,separators=(',',':'))).replace('AUDIT',json.dumps(audit,separators=(',',':'))).replace('SHA',json.dumps(hashlib.sha256(rom).hexdigest())).replace('PUSH',json.dumps(push,separators=(',',':')))
(W/'arena/basicos-geometria-quadros-sf.js').write_text(js,encoding='utf-8');(E/'geometria-quadros-sf.json').write_text(json.dumps({'romSha256':hashlib.sha256(rom).hexdigest(),'bindings':audit,'scope':'Original attack descriptors on displayed normal poses; inclusive rectangle edges verified against original BF5AE collision routine.'},indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;text=p.read_text('utf-8')
 if rel.endswith('.cjs'):text=text.replace("'basicos-proximos-sf']","'basicos-proximos-sf','basicos-geometria-quadros-sf']")
 elif 'src="basicos-geometria-quadros-sf.js' not in text:text=text.replace('<script src="sf-special-help.js','<script src="basicos-geometria-quadros-sf.js?v=basicos-20261207-1"></script><script src="sf-special-help.js')
 p.write_text(text,encoding='utf-8')
print('Native pose attack geometry:',len(audit),'SF normal variants')

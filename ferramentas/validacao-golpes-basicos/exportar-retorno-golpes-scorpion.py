"""Native attacker return poses after contact, timed from the actual contact."""
from pathlib import Path
import json,struct,sys,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/validacao-rigorosa-basicos-20261209';T=Path('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/ferramentas');sys.path.insert(0,str(T));import decodificar_mk_sprites as decoder
code=(T/'decodificar_mk_sprites.py').read_text('utf-8');exec(code[code.index('def decode_frame(addr):'):code.index("if __name__=='__main__':")].replace('assert 0xffc00000<=a<0xfffff000','assert BASE<=a<0xfffff000'),decoder.__dict__)
model=json.loads((E/'modelo-antes-poses-atacante.json').read_text('utf-8'));folder=W/'basicos-nativos-frescos-20261206/mk-18';manifest=json.loads((folder/'manifesto.json').read_text('utf-8'));idle=json.loads((folder/manifest['cases']['idle']['file']).read_text('utf-8'));raw=(folder/'baseline.state').read_bytes();slot=idle['initial'][0]['paletteSlot'];words=struct.unpack_from('<64H',raw,0x8ec19+slot*512);decoder.PALETTE=[(decoder.expand(v>>10&31),decoder.expand(v>>5&31),decoder.expand(v&31),255 if i else 0) for i,v in enumerate(words)];decoder.CACHE.clear();floor=idle['initial'][0]['groundY']-5-idle['initial'][0]['y'];assets={};clips={};moves={};audit=[]
dest=W/'arena/assets/scorpion-retorno-basicos';dest.mkdir(parents=True,exist_ok=True)
for button,label in [('punch','lp'),('punch2','hp'),('kick','hk'),('kick2','lk')]:
 c=model['definition']['normalControls'][button]
 for variant,hitCase,blockCase in [('far','stand_reach_'+label,'stand_reach_guard_'+label),('near','stand_close_'+label,'stand_guard_'+label),('crouch','crouch_close_'+label,'crouch_guard_'+label),('airVertical','air_vertical_close_'+label,None),('airDirectional','air_close_'+label,None),('back','stand_back_'+label,None)]:
  name=c['standing'][variant] if variant in ['far','near'] else c.get(variant)
  if not name or model['definition']['moves'][name].get('grapple'):continue
  m=model['definition']['moves'][name];mapping=moves.setdefault(name,{})
  for outcome,case in [('hit',hitCase),('block',blockCase or hitCase)]:
   file=folder/manifest['cases'][case]['file'];trace=json.loads(file.read_text('utf-8'));rows=trace['samples'];hits=[i for i,r in enumerate(rows) if r['actorsBefore'][1]['health']>r['actors'][1]['health']]
   if not hits:continue
   start=hits[0];nativeAction=rows[max(0,start-1)]['actors'][0]['actionCode']
   if variant=='far' and nativeAction in [0x109,0x10a]:continue
   if variant=='near' and nativeAction not in [0x109,0x10a]:continue
   if variant=='back' and nativeAction not in [0x105,0x10d]:continue
   end=next((i for i in range(start+1,len(rows)) if rows[i]['actors'][0]['actionCode'] in [0x302,0x303]),None)
   if end is None:continue
   clip='nativeContactReturn_'+name+'_'+outcome;frames=[]
   for r in rows[start:end]:
    a=r['actors'][0];pose=a['pose'];asset='return-'+pose[2:]
    if asset not in assets:
     image,meta=decoder.decode_frame(int(pose,16));image.save(dest/(asset+'.png'));assets[asset]={'file':'assets/scorpion-retorno-basicos/'+asset+'.png','width':image.width,'height':image.height,'anchor':meta['origin_in_png'],'sha256_pixels':hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()}
    x,y=assets[asset]['anchor'];frames.append({'asset':asset,'x':-x,'y':-y-floor,'sourceFacing':1,'native_pose_pointer':pose})
   airReturn=None
   if variant=='airVertical':
    transition=next((i for i in range(start+1,end) if rows[i]['actors'][0]['pose']!=rows[start]['actors'][0]['pose']),None)
    landing=next((i for i in range(start+1,end) if rows[i]['actors'][0]['y']>=trace['initial'][0]['y']),None)
    # Independent early/late native witnesses cross height 64 after the owner pause.
    if transition is not None:
     airReturn={'threshold':64,'transition':transition-start,'lastAirFrame':max(transition-start,(landing if landing is not None else end)-start-1),'minimumPause':8}
   clips[clip]={'frames':frames,'loop':False,'sampleAligned':True};mapping[outcome]={'clip':clip,'frames':len(frames),'source':str(file.relative_to(W)),'sourceSha256':hashlib.sha256(file.read_bytes()).hexdigest(),'airReturn':airReturn,'sourceContact':start,'sourceReady':end,'blockUsesHitPoseReference':outcome=='block' and blockCase is None};audit.append({'move':name,'outcome':outcome,**mapping[outcome]})
js="""/* Contact-return display follows native wall time, including owner pause. */
(function(s){const p=PACK,b=s.ARENA_ASSETS.characters.scorpion;Object.assign(b.assets,p.assets);Object.assign(b.clips,p.clips);const Base=s.FightArena;s.FightArena=class NativeBasicContactReturnArena extends Base{
 hit(a,b,m,name){const action=a.action,ok=super.hit(a,b,m,name);if(ok&&a.id==='scorpion'&&a.action===action&&action&&p.moves[action.name]&&!action.nativeBasicContactReturn){const outcome=action.contactResult==='block'?'block':'hit',spec=p.moves[action.name][outcome];if(spec)action.nativeBasicContactReturn={...spec,at:this.elapsed};}return ok;}
 updatePlayer(a,dt){super.updatePlayer(a,dt);const action=a.action,spec=action?.nativeBasicContactReturn;if(spec&&a.id==='scorpion'&&!a.reaction){const fps=s.ARENA_ASSETS.characters.scorpion.fps;let frame=Math.min(spec.frames-1,Math.max(0,Math.floor((this.elapsed-spec.at+1e-9)*fps)));if(spec.airReturn&&a.airborne){const r=spec.airReturn;if(spec.returnAt===undefined&&frame>=r.minimumPause&&a.y<=r.threshold&&a.motion?.contactFall?.velocity>0)spec.returnAt=this.elapsed;frame=spec.returnAt===undefined?0:Math.min(r.lastAirFrame,r.transition+Math.max(0,Math.floor((this.elapsed-spec.returnAt+1e-9)*fps)));}this.state(a,spec.clip);a.frame=frame;a.clock=0;}}
};s.NATIVE_BASIC_CONTACT_RETURN_STATUS={references:AUDIT,independentValidationComplete:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACK',json.dumps({'assets':assets,'clips':clips,'moves':moves},separators=(',',':'))).replace('AUDIT',json.dumps(audit,separators=(',',':')))
(W/'arena/basicos-retorno-contato-scorpion.js').write_text(js,encoding='utf-8');(E/'retorno-contato-exportado.json').write_text(json.dumps({'references':audit,'complete':False},indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 path=W/rel;text=path.read_text('utf-8')
 if rel.endswith('.cjs'):text=text.replace("'basicos-reacoes-familias-mk']","'basicos-reacoes-familias-mk','basicos-retorno-contato-scorpion']")
 elif 'src="basicos-retorno-contato-scorpion.js' not in text:text=text.replace('<script src="sf-special-help.js','<script src="basicos-retorno-contato-scorpion.js?v=return-1"></script><script src="sf-special-help.js')
 path.write_text(text,encoding='utf-8')
print('Native return pose references:',len(audit),'for',len(moves),'moves')

"""Replace provisional back-kick clips/recovery using each own native trace."""
from pathlib import Path
import json,sys,struct,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';T=Path('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/ferramentas');sys.path.insert(0,str(T));import decodificar_mk_sprites as decoder
source=(T/'decodificar_mk_sprites.py').read_text('utf-8');exec(source[source.index('def decode_frame(addr):'):source.index("if __name__=='__main__':")].replace('assert 0xffc00000<=a<0xfffff000','assert BASE<=a<0xfffff000'),decoder.__dict__)
inventory={r['id']:r for r in json.loads((E/'inventario.json').read_text('utf-8'))['rows']};packs={};audit=[]
for folder in sorted((W/'basicos-nativos-frescos-20261206').iterdir()):
 if folder.name=='mk-18' or not (folder/'manifesto.json').exists():continue
 id=folder.name;manifest=json.loads((folder/'manifesto.json').read_text('utf-8'));raw=(folder/'baseline.state').read_bytes();pack={'assets':{},'clips':{},'moves':{}};dest=W/'arena/assets/basicos-medidos-20261206'/id;dest.mkdir(parents=True,exist_ok=True)
 for label,button in [('hk','kick'),('lk','kick2')]:
  case='stand_back_'+label
  if case not in manifest['cases']:continue
  tracefile=folder/manifest['cases'][case]['file'];trace=json.loads(tracefile.read_text('utf-8'));rows=trace['samples'];hits=[i for i,r in enumerate(rows) if r['actorsBefore'][1]['health']>r['actors'][1]['health']]
  if len(hits)!=1:continue
  # Close back+LK may select a knee, not a sweep. Never assign that clip to
  # the back sweep merely because the input contains back+LK.
  expected=0x105 if label=='hk' else 0x10d
  if not any(r['actors'][0]['actionCode']==expected for r in rows[:14]):continue
  begin=hits[0];end=next((i for i in range(begin+1,len(rows)) if rows[i]['actors'][0]['actionCode']==0x303),None)
  if end is None:continue
  candidate=next((m for m in inventory[id]['moves'] if {'button':button,'variant':'back'} in m['bindings']),None)
  if not candidate:continue
  name=candidate['name'];origin=trace['initial'][0];floor=origin['groundY']-5-origin['y'];slot=origin['paletteSlot'];words=struct.unpack_from('<64H',raw,0x8ec19+slot*512);decoder.PALETTE=[(decoder.expand(v>>10&31),decoder.expand(v>>5&31),decoder.expand(v&31),255 if i else 0) for i,v in enumerate(words)];decoder.CACHE.clear();frames=[]
  for row in rows[:end]:
   actor=row['actors'][0];pose=int(actor['pose'],16);key='basic-'+hex(pose)[2:]
   if key not in pack['assets']:
    image,meta=decoder.decode_frame(pose);image.save(dest/(key+'.png'));pack['assets'][key]={'file':f'assets/basicos-medidos-20261206/{id}/{key}.png','width':image.width,'height':image.height,'anchor':meta['origin_in_png'],'sha256_pixels':hashlib.sha256(str(image.size).encode()+image.tobytes()).hexdigest()}
   asset=pack['assets'][key];x,y=asset['anchor'];frames.append({'asset':key,'x':-x,'y':-y-floor,'sourceFacing':actor['facing'],'native_pose_pointer':actor['pose']})
  clip='nativeMeasured_'+name;pack['clips'][clip]={'frames':frames,'loop':False,'sampleAligned':True};active=min(4,end-begin)
  pack['moves'][name]={'clip':clip,'startup':begin/manifest['fps'],'active':active/manifest['fps'],'recovery':(end-begin-active)/manifest['fps'],'sampleRate':manifest['fps'],'rootMotion':[(r['actors'][0]['x']-origin['x'])*origin['facing'] for r in rows[:end]],'basicTimingEvidence':{'file':str(tracefile.relative_to(W)),'sha256':hashlib.sha256(tracefile.read_bytes()).hexdigest(),'firstNativeContact':begin,'nativeReturnToIdle':end,'limits':'Full pose order and return measured; first contact does not certify every active sample or every delayed-hit condition.'}}
  audit.append({'id':id,'move':name,'contact':begin,'duration':end,'frames':len(frames)})
 if pack['moves']:packs[id]=pack
js='''/* Character-owned measured back-kick animation and return. */
(function(s){const packs=PACKS;for(const[id,p]of Object.entries(packs)){const b=s.ARENA_ASSETS.characters[id],d=s.FIGHT_DATA.characters[id];Object.assign(b.assets,p.assets);Object.assign(b.clips,p.clips);for(const[name,patch]of Object.entries(p.moves))if(d.moves[name]){Object.assign(d.moves[name],patch);delete d.moves[name].activeRanges;}}
})(typeof window==='undefined'?globalThis:window);
'''.replace('PACKS',json.dumps(packs,separators=(',',':')))
(W/'arena/basicos-recuperacao-mk.js').write_text(js,encoding='utf-8');(E/'recuperacao-medida.json').write_text(json.dumps({'moves':audit,'completeFidelityValidated':False},indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;s=p.read_text('utf-8')
 if rel.endswith('.cjs'):s=s.replace("'basicos-vinculos-mk']","'basicos-vinculos-mk','basicos-recuperacao-mk']")
 elif 'src="basicos-recuperacao-mk.js' not in s:s=s.replace('<script src="sf-special-help.js','<script src="basicos-recuperacao-mk.js?v=basicos-20261206-1"></script><script src="sf-special-help.js')
 p.write_text(s,encoding='utf-8')
print('Measured',len(audit),'back-kick variants for',len(packs),'fighters')

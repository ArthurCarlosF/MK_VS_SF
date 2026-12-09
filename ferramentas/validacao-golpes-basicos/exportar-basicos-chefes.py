"""Own ROM art/strike geometry for the three remaining basic-move packs.

Windows remain provisional. Bosses expose their actual ground repertoire;
unsupported crouch/air variants are not invented.
"""
from pathlib import Path
import json,struct,sys,shutil
W=Path(__file__).resolve().parent
T=Path('D:/projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/ferramentas')
sys.path.insert(0,str(T))
import decodificar_mk_sprites as decoder
source=(T/'decodificar_mk_sprites.py').read_text()
exec(source[source.index('def decode_frame(addr):'):source.index("if __name__=='__main__':")].replace('assert 0xffc00000<=a<0xfffff000','assert BASE<=a<0xfffff000'),decoder.__dict__)
offset=lambda a:(a-decoder.BASE)//8
geometry=json.loads((W/'finalizacoes-trabalho/geometria-ataques-umk3.json').read_text())
tables={c['nativeCharacterId']:c for c in geometry['additionalUnassignedSlots']}
data={};audit=[]
for ident,slot,floor in [('motaro',24,174),('shao-kahn',25,164),('noob-saibot',23,134)]:
 palptr=struct.unpack_from('<I',decoder.ROM,offset(0xffb04c20)+slot*4)[0]
 n=struct.unpack_from('<H',decoder.ROM,offset(palptr))[0]
 words=struct.unpack_from('<'+str(n)+'H',decoder.ROM,offset(palptr)+2)
 decoder.PALETTE=[(decoder.expand(v>>10&31),decoder.expand(v>>5&31),decoder.expand(v&31),255 if i else 0) for i,v in enumerate(words)]
 decoder.CACHE.clear()
 master=struct.unpack_from('<I',decoder.ROM,offset(0xffb02b90)+slot*4)[0]
 dest=W/'arena/assets/basicos-chefes'/ident;dest.mkdir(parents=True,exist_ok=True)
 pack={'assets':{},'clips':{},'moves':{},'controls':{},'highGuardOnly':slot!=23}
 def frame(pose):
  im,meta=decoder.decode_frame(pose);key=hex(pose)[2:];im.save(dest/(key+'.png'))
  pack['assets'][key]={'file':f'assets/basicos-chefes/{ident}/{key}.png','width':im.width,'height':im.height}
  return {'asset':key,'x':-meta['origin_in_png'][0],'y':-meta['origin_in_png'][1]-floor,'sourceFacing':1}
 def guard_clip(index):
  sequence=struct.unpack_from('<I',decoder.ROM,offset(master)+index*4)[0]
  frames=[]
  for i in range(8):
   pose=struct.unpack_from('<I',decoder.ROM,offset(sequence)+i*4)[0]
   if pose==0:break
   frames.extend([frame(pose)]*3)
  assert frames and pose==0,(ident,index)
  return {'frames':frames,'loop':False}
 pack['clips']['guard']=guard_clip(12)
 pack['clips']['crouchGuard']=pack['clips']['guard'] if pack['highGuardOnly'] else guard_clip(6)
 def move(name,frames,strike_index,start,active,air=False):
  strike=tables[slot]['records'][strike_index];fps=53.20494842529297
  active=min(active,len(frames)-start);assert active>0
  pack['clips'][name]={'frames':frames,'loop':False,'sampleAligned':True}
  pack['moves'][name]={'kind':'strike','clip':name,'air':air,'sampleRate':fps,
   'startup':start/fps,'active':active/fps,'recovery':(len(frames)-start-active)/fps,
   'box':{'x':strike['xOffset']-strike['width'],'y':floor-strike['yOffset']-strike['height'],'w':strike['width'],'h':strike['height']},
   'level':'overhead' if air else 'low' if strike['flags']&2 else 'mid',
   'damage':strike['baseHitDamage']/166*100,'nativeChip':strike['baseBlockedDamage']/166*100,
   'hitstun':12/fps,'blockstun':10/fps,'hitstop':0,'push':0,
   'fidelityStatus':'Own ROM artwork and strike table. Timing, native HP normalization, reactions and final move binding require validation.'}
  audit.append({'character':ident,'move':name,'strikeIndex':strike_index,'strikeAddress':strike['bitAddress'],'frames':len(frames),'startup':start,'active':active})
 if ident=='noob-saibot':
  native=json.loads((W/'recursos-nativos/mk-18/manifesto.json').read_text())
  for button,label,art,indices in [('punch','LP','lp',[3,5,9]),('punch2','HP','hp',[2,8,9]),('kick','HK','lk',[0,6,10]),('kick2','LK','hk',[1,7,10])]:
   names=[]
   for i,prefix in enumerate(['','crouch_','air_']):
    rows=native['clips'][prefix+art]['samples'];name=prefix+label.lower();frames=[frame(int(r['pose'],16)) for r in rows]
    move(name,frames,indices[i],min(11 if i==0 else 14,len(frames)-6),5,air=i==2);names.append(name)
   pack['controls'][button]={'label':label,'standing':{'near':names[0],'far':names[0],'nearRange':0},'crouch':names[1],'airVertical':names[2],'airDirectional':names[2]}
 else:
  entries=[('punch','HP','punch',14,0,3),('kick','HK','kick',17,1,2)]
  if ident=='shao-kahn':entries.append(('punch2','LP','hammer',26,2,1))
  for button,label,name,index,strike,hold in entries:
   seq=struct.unpack_from('<I',decoder.ROM,offset(master)+index*4)[0];frames=[]
   for i in range(70):
    v=struct.unpack_from('<I',decoder.ROM,offset(seq)+i*4)[0]
    if v==1:break
    if v<decoder.BASE:continue
    try:f=frame(v)
    except (AssertionError,IndexError,struct.error):continue
    frames.extend([f]*hold)
   assert frames,(ident,name)
   # Recovery uses this character's return poses; exact native script gates pending.
   frames+=frames[-1:]*8
   move(name,frames,strike,min(max(1,len(frames)//3),len(frames)-5),4)
   pack['controls'][button]={'label':label,'standing':{'near':name,'far':name,'nearRange':0},'crouch':name,'airVertical':name,'airDirectional':name}
 data[ident]=pack
js='/* Native basics and guard artwork; calibration pending. */\n(function(s){const p='+json.dumps(data,separators=(',',':'))+';for(const [id,c] of Object.entries(p)){const b=s.ARENA_ASSETS.characters[id],d=s.FIGHT_DATA.characters[id];Object.assign(b.assets,c.assets);Object.assign(b.clips,c.clips);Object.assign(d.moves,c.moves);d.guard="button";d.highGuardOnly=c.highGuardOnly;d.normalControls=c.controls;s.NORMAL_REPERTOIRE.characters[id]={controls:c.controls};}})(window);'
(W/'arena/basicos-chefes.js').write_text(js,encoding='utf-8')
(W/'evidencias/basicos-chefes-integracao.json').write_text(json.dumps({'status':'IMPLEMENTED_CALIBRATION_PENDING','moves':audit,'limits':['Boss air/crouch normals are not invented; ground buttons only.','Noob shares native ninja frame descriptors; own slot23 palette/strike table used.','Native active windows, reactions, recovery, damage normalization and full repertoire must be compared.']},indent=2),encoding='utf-8')
print(json.dumps({'characters':list(data),'moves':len(audit),'assets':sum(len(c['assets']) for c in data.values())}))

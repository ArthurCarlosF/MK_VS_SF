"""Ordinary uppercut arc from an independent native mirror, without stage lift."""
from pathlib import Path
import json,copy,struct,sys,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/validacao-rigorosa-basicos-20261209';T=Path('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/ferramentas');sys.path.insert(0,str(T));import decodificar_mk_sprites as decoder
code=(T/'decodificar_mk_sprites.py').read_text('utf-8');exec(code[code.index('def decode_frame(addr):'):code.index("if __name__=='__main__':")].replace('assert 0xffc00000<=a<0xfffff000','assert BASE<=a<0xfffff000'),decoder.__dict__)
model=json.loads((E/'modelo-antes-hit-familias.json').read_text('utf-8'));folder=W/'basicos-nativos-frescos-20261206/mk-18';m=json.loads((folder/'manifesto.json').read_text('utf-8'));file=folder/m['cases']['crouch_close_hp']['file'];t=json.loads(file.read_text('utf-8'));start=next(i for i,r in enumerate(t['samples']) if r['actorsBefore'][1]['health']>r['actors'][1]['health']);end=next(i for i in range(start+1,len(t['samples'])) if t['samples'][i]['actors'][1]['actionCode']==0x303);rows=t['samples'][start:end];ground=t['initial'][1]['y'];origin=rows[0]['actors'][1];direction=1 if origin['x']>=rows[0]['actors'][0]['x'] else -1
raw=(folder/'baseline.state').read_bytes();slot=t['initial'][0]['paletteSlot'];words=struct.unpack_from('<64H',raw,0x8ec19+slot*512);decoder.PALETTE=[(decoder.expand(v>>10&31),decoder.expand(v>>5&31),decoder.expand(v&31),255 if i else 0) for i,v in enumerate(words)];decoder.CACHE.clear();floor=t['initial'][0]['groundY']-5-t['initial'][0]['y'];assets={};clips={};profiles={};dest=W/'arena/assets/scorpion-uppercut-comum';dest.mkdir(parents=True,exist_ok=True)
def frame(pose):
 key='uppercut-'+pose[2:]
 if key not in assets:
  im,meta=decoder.decode_frame(int(pose,16));im.save(dest/(key+'.png'));assets[key]={'file':'assets/scorpion-uppercut-comum/'+key+'.png','width':im.width,'height':im.height,'anchor':meta['origin_in_png'],'sha256_pixels':hashlib.sha256(str(im.size).encode()+im.tobytes()).hexdigest()}
 x,y=assets[key]['anchor'];return {'asset':key,'x':-x,'y':-y-floor,'sourceFacing':1,'native_pose_pointer':pose}
heights=[max(0,ground-r['actors'][1]['y']) for r in rows];land=next(i for i in range(heights.index(max(heights))+1,len(rows)) if heights[i]==0);getup=next(i for i in range(land,len(rows)) if rows[i]['actors'][1]['actionCode']==0);samples=[]
for i,r in enumerate(rows):
 a=r['actors'][1];phase='hit' if i==0 else 'air' if i<land else 'down' if i<getup else 'getup';samples.append({'x':(a['x']-origin['x'])*direction,'y':heights[i],'ownerX':0,'frame':i,'facing':a['facing']*direction,'phase':phase,'phaseAge':0,'paused':False,'vulnerable':False,'bodyPush':False,'hurt':[]})
def phase_table(samples):
 phases={}
 for i,row in enumerate(samples):
  p=phases.setdefault(row['phase'],{'start':i,'end':i,'active':[],'activeCount':0});row['phaseAge']=p['activeCount'];p['end']=i+1;p['active'].append(i);p['activeCount']+=1
 return phases
name='scorpion_crouch_contact_hp_None';old=model['profiles'][name];profile=copy.deepcopy(old);profile.update({'id':name,'clip':'nativeOrdinaryUppercutReaction','samples':samples,'phases':phase_table(samples),'fps':m['fps'],'controlSamples':len(samples),'duration':len(samples)/m['fps'],'initialHeight':0,'landSample':land,'getupSample':getup,'ownerPauseSeconds':0,'stageElevationRemoved':0,'source':str(file.relative_to(W)),'sourceSha256':hashlib.sha256(file.read_bytes()).hexdigest(),'evidence':'Complete ordinary native uppercut; previous profile removed 346 units of stage elevation and retained the wrong arc. Own animation pointers and raw native root trajectory used.'});profiles[name]=profile;clips[profile['clip']]={'frames':[frame(r['actors'][1]['pose']) for r in rows],'loop':False,'sampleAligned':True}
quickId=old.get('upEscape')
if quickId and quickId in model['profiles']:
 quick=copy.deepcopy(model['profiles'][quickId]);oldLand=quick['landSample'];oldSamples=quick['samples'];tail=copy.deepcopy(oldSamples[oldLand:]);oldX=oldSamples[oldLand]['x'];newX=samples[land]['x']
 for row in tail:row['x']=newX+row['x']-oldX;row['y']=0;row['ownerX']=0
 qs=copy.deepcopy(samples[:land])+tail;quickFrames=model['characters']['scorpion']['bank']['clips'][quick['clip']]['frames'];poses=[r['actors'][1]['pose'] for r in rows[:land]]+[f['native_pose_pointer'] for f in quickFrames[oldLand:]];assert len(qs)==len(poses)
 quick.update({'clip':'nativeOrdinaryUppercutQuickRecovery','samples':qs,'phases':phase_table(qs),'duration':len(qs)/quick['fps'],'controlSamples':max(0,quick['controlSamples']-oldLand+land),'landSample':land,'getupSample':next((i for i,r in enumerate(qs) if r['phase']=='getup'),len(qs)),'stageElevationRemoved':0,'ordinaryUppercutPrefixSource':profile['source'],'quickBranchIndependentValidationPending':True});profiles[quickId]=quick;clips[quick['clip']]={'frames':[frame(pose) for pose in poses],'loop':False,'sampleAligned':True}
js="""/* Ordinary uppercut uses the measured native arc; stage lift is separate. */
(function(s){const p=PACK;Object.assign(s.ARENA_ASSETS.characters.scorpion.assets,p.assets);Object.assign(s.ARENA_ASSETS.characters.scorpion.clips,p.clips);Object.assign(s.FIGHT_DATA.reactions,p.profiles);s.NATIVE_ORDINARY_UPPERCUT_STATUS={source:SOURCE,samples:COUNT,maximumHeight:HEIGHT,independentValidationComplete:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACK',json.dumps({'assets':assets,'clips':clips,'profiles':profiles},separators=(',',':'))).replace('SOURCE',json.dumps(profile['source'])).replace('COUNT',str(len(samples))).replace('HEIGHT',str(max(heights)))
(W/'arena/basicos-uppercut-comum-scorpion.js').write_text(js,encoding='utf-8');(E/'uppercut-comum-exportado.json').write_text(json.dumps({'source':profile['source'],'sourceSha256':profile['sourceSha256'],'start':start,'end':end,'samples':len(samples),'land':land,'getup':getup,'maximumHeight':max(heights),'quickBranchIndependentValidationPending':True},indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;s=p.read_text('utf-8')
 if rel.endswith('.cjs'):s=s.replace("'basicos-defesa-aerea-scorpion','basicos-reacoes-familias-mk']","'basicos-defesa-aerea-scorpion','basicos-uppercut-comum-scorpion','basicos-reacoes-familias-mk']")
 elif 'src="basicos-uppercut-comum-scorpion.js' not in s:s=s.replace('<script src="basicos-reacoes-familias-mk.js','<script src="basicos-uppercut-comum-scorpion.js?v=uppercut-1"></script><script src="basicos-reacoes-familias-mk.js')
 p.write_text(s,encoding='utf-8')
print('Ordinary uppercut:',len(samples),'samples; height',max(heights),'land',land,'getup',getup)

"""Own-character crouching bite, independently captured through both recoveries."""
from pathlib import Path
import json,copy,shutil,hashlib
W=Path(__file__).resolve().parent; E=W/'evidencias/basicos-43-20261206'
source=W/'basicos-sf-agarramento-20261206/sf-10/crouch_hit_mp.json'
t=json.loads(source.read_text()); rows=t['samples']; bank=json.loads((E/'zangief-arte.json').read_text())
oldroot=W/'combate-elenco-r2/sf-10'; manifest=json.loads((oldroot/'manifesto.json').read_text()); old=json.loads((oldroot/'provas/crouch_hit_mp/trace.json').read_text())
fps=manifest['fps']; edge=6; release=194; ready=220; scale=1.25; assets={}; clips={}; poses={}
for clip in bank['clips'].values():
 for f in clip['frames']:
  if f.get('native_pose_pointer'):poses.setdefault(f['native_pose_pointer'],f)
dest=W/'arena/assets/basicos-zangief-20261206';dest.mkdir(parents=True,exist_ok=True)
for r in old['samples']:
 for role in ['owner','victim']:
  f=r.get(role)
  if not f or f['pose'] in poses:continue
  key='crouch-hold-'+f['pose'][2:]; a=copy.deepcopy(manifest['assets'][f['asset']]); src=oldroot/a['file']; target=dest/(key+'.png');shutil.copy2(src,target)
  a['file']='assets/basicos-zangief-20261206/'+target.name;assets[key]=a
  poses[f['pose']]={'asset':key,'x':-f['anchor'][0],'y':-f['anchor'][1],'sourceFacing':f['sourceFacing'],'native_pose_pointer':f['pose']}
def frame(actor):
 assert actor['pose'] in poses,actor['pose']
 return copy.deepcopy(poses[actor['pose']])
name='nativeCrouchBite'; victim=name+'Victim'; reaction=name+'Release'; origin=rows[edge]['actorBefore'][0]['x']
clips[name]={'loop':False,'sampleAligned':True,'frames':[frame(r['actors'][0]) for r in rows[edge:release+1]]}
clips[victim]={'loop':False,'sampleAligned':True,'frames':[frame(r['actors'][1]) for r in rows[edge:release+1]]}
timeline=[{'ownerX':(r['actors'][0]['x']-origin)*scale,'ownerY':(r['actors'][0]['y']-40)*scale,'targetX':(r['actors'][1]['x']-origin)*scale,'targetY':(r['actors'][1]['y']-40)*scale,'ownerFacing':r['actors'][0]['facing'],'targetFacing':r['actors'][1]['facing']} for r in rows[edge:release+1]]
damage=[{'sample':r['sample']-edge,'damage':(r['actorBefore'][1]['logicalHealth']-r['actors'][1]['logicalHealth'])/144*100} for r in rows if r['actorBefore'][1]['logicalHealth']>r['actors'][1]['logicalHealth']]
assert [r['sample'] for r in damage]==[33,77,122,166]
clips[reaction]={'loop':False,'sampleAligned':True,'frames':[frame(r['actors'][1]) for r in rows[release:ready]]}
samples=[]; phases={}; start=rows[release]['actors'][1]
for i,r in enumerate(rows[release:ready]):
 a=r['actors'][1]; phase='air' if a['y']>40 else 'down'; segment=phases.setdefault(phase,{'start':i,'end':i,'active':[],'activeCount':0});age=len(segment['active']);segment['end']=i+1;segment['active'].append(i);segment['activeCount']=len(segment['active'])
 samples.append({'x':(a['x']-start['x'])*scale,'y':max(0,(a['y']-40)*scale),'ownerX':0,'frame':i,'facing':a['facing'],'phase':phase,'phaseAge':age,'paused':False,'vulnerable':bool(a['boxes']),'bodyPush':False,'hurt':[]})
profile={'id':reaction,'character':'sf-10','sourceGame':'ssf2tu','sourceCase':'crouch_hit_mp','fps':fps,'clip':reaction,'family':'sweep','strength':'heavy','guarded':False,'knockdown':True,'controlSamples':len(samples),'duration':len(samples)/fps,'initialHeight':samples[0]['y'],'landSample':next(i for i,r in enumerate(samples) if r['y']==0),'getupSample':len(samples),'ownerPauseSeconds':0,'earlyInputSamples':0,'phases':phases,'samples':samples,'evidence':{'file':str(source.relative_to(W)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'ownerReadySample':release,'victimReadySample':ready}}
move={'clip':name,'kind':'throw','level':'throw','air':False,'damage':sum(r['damage'] for r in damage),'sampleRate':fps,'startup':1/fps,'active':(release-edge-1)/fps,'recovery':0,'grapple':{'range':75,'heightRange':85,'grabSample':1,'damageSample':33,'timeline':timeline,'victimClip':victim,'phasedDamage':damage,'releaseReaction':reaction,'sfRangeForBodies':True,'sfHold':True,'automaticPhases':True,'sfTechable':False,'fallbackToNormal':True}}
pack={'assets':assets,'clips':clips,'move':move,'profile':profile}
js="""/* Native Zangief neutral-down MP/HP bite. Physical capture and own art. */
(function(s){const p=PACK,b=s.ARENA_ASSETS.characters['sf-10'],d=s.FIGHT_DATA.characters['sf-10'];Object.assign(b.assets,p.assets);Object.assign(b.clips,p.clips);d.moves.nativeCrouchBite=p.move;s.FIGHT_DATA.reactions[p.profile.id]=p.profile;
const Base=s.FightArena;s.FightArena=class NativeCrouchingBiteArena extends Base{
 requestAction(actor,request){const button=request.event?.button,c=this.definition(actor).normalControls?.[button];if(actor.id==='sf-10'&&!actor.airborne&&actor.input.down&&!actor.input.x&&!request.event?.release&&['punch2','punch3'].includes(button)&&request.move===c?.crouch&&this.canStart(actor,'nativeCrouchBite'))return super.requestAction(actor,{...request,move:'nativeCrouchBite'});return super.requestAction(actor,request);}
};s.NATIVE_CROUCH_BITE_STATUS={implemented:true,sourceSha256:SOURCE,fullFidelityValidated:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACK',json.dumps(pack,separators=(',',':'))).replace('SOURCE',json.dumps(hashlib.sha256(source.read_bytes()).hexdigest()))
(W/'arena/basicos-zangief-abaixado.js').write_text(js,encoding='utf-8')
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;text=p.read_text('utf-8')
 if rel.endswith('.cjs'):text=text.replace("'basicos-dano-sf']","'basicos-dano-sf','basicos-zangief-abaixado']")
 elif 'src="basicos-zangief-abaixado.js' not in text:text=text.replace('<script src="sf-special-help.js','<script src="basicos-zangief-abaixado.js?v=basicos-20261206-1"></script><script src="sf-special-help.js')
 p.write_text(text,encoding='utf-8')
print('Registered crouching bite: MP/HP, four damage phases, owner/victim recovery,',len(assets),'missing own poses')

"""Sonya passive bounds and native vertical-kick reaction from held-out captures."""
from pathlib import Path
import json,copy,hashlib
from PIL import Image
W=Path(__file__).resolve().parent;E=W/'evidencias/validacao-rigorosa-basicos-20261209'
model=json.loads((E/'modelo-antes-reacoes-cobaias.json').read_text('utf-8'));bank=model['characters']['mk-1'];heights={};frames={}
for clip in bank['clips'].values():
 for f in clip['frames']:
  if f.get('native_pose_pointer'):frames.setdefault(f['native_pose_pointer'],f)
for state in ['idle','guard']:
 for f in bank['clips'][state]['frames']:
  pose=f.get('native_pose_pointer')
  if not pose:continue
  with Image.open(W/'arena'/bank['assets'][f['asset']]['file']) as image:
   bounds=image.getbbox();heights[pose]=-f['y']-bounds[1]
source=W/'evidencias/validacao-sonya-oito-20261222/original/mk-1/trace.json';capture=json.loads(source.read_text('utf-8'))
case=next(c for c in capture['cases'] if c['id']=='airVertical-standing-kick-d18');rows=case['samples'];start=next(i for i,r in enumerate(rows) if r['after'][1]['health']<r['before'][1]['health']);idle={f['native_pose_pointer'] for f in bank['clips']['idle']['frames']};end=next(i for i in range(start+1,len(rows)) if rows[i]['after'][1]['pose'] in idle);selected=rows[start:end];origin=selected[0]['after'][1];owner=selected[0]['after'][0];direction=1 if origin['x']>owner['x'] else -1;clip='nativeSonyaVerticalKickHit';profile=copy.deepcopy(model['profiles']['scorpion_air_airVertical_hk_late__hit']);samples=[]
for i,r in enumerate(selected):
 a=r['after'][1];samples.append({'x':(a['x']-origin['x'])*direction,'y':max(0,case['initial'][1]['y']-a['y']),'ownerX':0,'frame':i,'facing':a['facing']*direction,'phase':'hit','phaseAge':i,'paused':False,'vulnerable':True,'bodyPush':True,'hurt':[]})
profile.update({'id':clip,'character':'mk-1','clip':clip,'source':str(source.relative_to(W)),'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'sourceCase':case['id'],'startSample':start,'endSample':end,'fullEndSample':end,'fps':capture['fps'],'controlSamples':len(samples),'duration':len(samples)/capture['fps'],'samples':samples,'phases':{'hit':{'start':0,'end':len(samples),'active':list(range(len(samples))),'activeCount':len(samples)}},'family':'standingHit','guarded':False,'knockdown':False,'ownerPauseSeconds':0,'earlyInputSamples':0})
pack={'heights':heights,'clip':{'frames':[copy.deepcopy(frames[r['after'][1]['pose']]) for r in selected],'loop':False,'sampleAligned':True},'profile':profile}
js="""/* Native Sonya passive pose bounds and root-coordinate precision. */
(function(s){const p=PACK,b=s.ARENA_ASSETS.characters['mk-1'];b.clips[p.profile.clip]=p.clip;s.FIGHT_DATA.reactions[p.profile.id]=p.profile;
for(const name of ['airKick','normal_airVertical_lk']){const move=s.FIGHT_DATA.characters.scorpion.moves[name],fps=s.ARENA_ASSETS.characters.scorpion.fps;move.startup=9/fps;move.activeRanges=[[9,25]];move.active=16/fps;move.nativeWindowEvidence={...move.nativeWindowEvidence,startSamples:9,activeSamples:16,source:'validacao-sonya-oito-20261222; late attack edges at jump delay 27',fullWindowCertified:false};}
const Base=s.FightArena;s.FightArena=class NativeSonyaPassiveContactArena extends Base{
 strikeHurtBoxes(target,attacker,move){const boxes=super.strikeHurtBoxes(target,attacker,move);
  if(target.id!=='mk-1'||target.airborne||target.action||target.reaction||target.input.down||!['idle','guard'].includes(target.state)||!move.nativeStrike||this.bank[attacker.id].universe!=='mk')return boxes;
  const pose=this.clip(target,target.state).frames[target.frame]?.native_pose_pointer,height=p.heights[pose];if(height===undefined)return boxes;
  // Native collision reads the integer root coordinate, not the fractional
  // display position. In an upward-positive arena this is ceil(height).
  const shift=move.air?Math.ceil(attacker.y-1e-9)-attacker.y:0;
  return boxes.map(box=>({...box,bottom:box.bottom-shift,top:target.y+height-shift}));
 }
};
const R=s.FightReactions,select=R.select;R.select=function(g,a,target,m,guarded){if(a.id==='scorpion'&&target.id==='mk-1'&&!guarded&&!target.airborne&&!target.input.down&&!target.action&&['airKick','normal_airVertical_lk'].includes(a.action?.name)&&a.jumpKind==='jump')return R.profile(g,p.profile.id);return select(g,a,target,m,guarded);};
s.NATIVE_SONYA_PASSIVE_CONTACT_STATUS={source:p.profile.source,sourceCase:p.profile.sourceCase,reactionSamples:p.profile.samples.length,targetedCasesValidated:true,fullCharacterValidationComplete:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACK',json.dumps(pack,separators=(',',':')))
(W/'arena/basicos-contato-sonya.js').write_text(js,encoding='utf-8');(E/'contato-sonya-exportado.json').write_text(json.dumps({'source':profile['source'],'sourceCase':profile['sourceCase'],'sourceSha256':profile['sourceSha256'],'start':start,'end':end,'samples':len(samples),'passivePoseHeights':heights,'independentValidationComplete':False},indent=2),encoding='utf-8')
for rel in ['rede/server.cjs','arena/index.html']:
 path=W/rel;text=path.read_text('utf-8')
 if rel.endswith('.cjs'):text=text.replace("'basicos-corpos-contato-aereo-mk']","'basicos-corpos-contato-aereo-mk','basicos-contato-sonya']")
 elif 'src="basicos-contato-sonya.js' not in text:text=text.replace('<script src="sf-special-help.js','<script src="basicos-contato-sonya.js?v=sonya-contact-1"></script><script src="sf-special-help.js')
 path.write_text(text,encoding='utf-8')
print('Sonya:',len(heights),'passive poses;',len(samples),'native reaction samples')

from pathlib import Path
import json,hashlib,struct
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';G=W/'finalizacoes-trabalho/geometria-ataques-umk3.json';geo=json.loads(G.read_text('utf-8'));tables={r['nativeCharacterId']:r for group in ['characters','additionalUnassignedSlots'] for r in geo[group]};inventory=json.loads((E/'inventario.json').read_text())['rows'];packs={};proximity={}
for bank in inventory:
 id=bank['id']
 if bank['universe']!='mk' or id in ['motaro','shao-kahn']:continue
 slot=18 if id=='scorpion' else 22 if id=='human-smoke' else 23 if id=='noob-saibot' else int(id.split('-')[1]);records=tables[slot]['records'];moves={}
 base=W/'recursos-nativos'/id/'baseline.state'
 if not base.exists() and id=='noob-saibot':base=W/'evidencias/caminhada-chefes-20261122/noob-saibot/baseline.state'
 floor=134
 if base.exists():
  raw=base.read_bytes();ram=lambda address:0x2c19+(address-0x1000000)//8
  obj=struct.unpack_from('<I',raw,ram(0x10609d0))[0];floor=struct.unpack_from('<h',raw,ram(0x105f460))[0]-5-struct.unpack_from('<i',raw,ram(obj)+20)[0]/65536
 indices={'stand_lp':3,'stand_hp':2,'stand_hk':0,'stand_lk':1,'crouch_lp':5,'crouch_hp':8,'crouch_hk':6,'crouch_lk':7,'air_lp':9,'air_hp':9,'air_hk':10,'air_lk':10,'near_hp':15,'near_hk':14,'near_lk':14,'nativeDirectionalKick':11,'nativeDirectionalPunch':12,'nativeSweep':4,'nativeUppercut':8,'nativeNearHP':15,'nativeNearKnee':14,'nativeRoundhouse':13,'back_hk':13,'sweep':4}
 if id=='noob-saibot':indices.update({'lp':3,'hp':2,'hk':0,'lk':1})
 if id=='scorpion':indices={}
 for name,index in indices.items():
  record=records[index]
  moves[name]={'damage':record['baseHitDamage']/166*100,'nativeChip':record['baseBlockedDamage']/166*100,'box':{'x':record['xOffset']-record['width'],'y':floor-record['yOffset']-record['height'],'w':record['width'],'h':record['height']},'nativeStrike':{'index':index,'flags':record['flags'],'bitAddress':record['bitAddress']},'level':'low' if record['flags']&2 else 'mid','basicStrikeEvidence':{'romStrikeIndex':index,'bitAddress':record['bitAddress'],'romSha256':geo['romSha256'],'scope':'Original geometry, damage, chip and guard-level binding; does not certify timing or all reactions.'}}
 packs[id]=moves
 folder=W/'basicos-nativos-frescos-20261206'/('mk-18' if id=='scorpion' else id)
 if (folder/'manifesto.json').exists():
  manifest=json.loads((folder/'manifesto.json').read_text('utf-8'));ranges={}
  for button,label,action in [('punch2','hp',0x10a),('kick','hk',0x109),('kick2','lk',0x109)]:
   witnesses=[]
   for prefix in ['stand_close','stand_mid','stand_reach','stand_far']:
    case=prefix+'_'+label
    if case not in manifest['cases']:continue
    trace=json.loads((folder/manifest['cases'][case]['file']).read_text('utf-8'))
    if any(row['actors'][0]['actionCode']==action for row in trace['samples'][:14]):witnesses.append({'case':case,'gap':abs(trace['initial'][1]['x']-trace['initial'][0]['x'])})
   if witnesses:ranges[button]={'minimumKnownNativeRange':max(r['gap'] for r in witnesses),'witnesses':witnesses,'limit':'Known successful native near-input distances only; the exact unobserved far/near boundary is not certified.'}
  if ranges:proximity[id]=ranges
  for name,label in [('crouch_hk','hk'),('crouch_lk','lk')]:
   witnesses=[]
   for prefix in ['crouch_close','crouch_guard']:
    case=prefix+'_'+label
    if case not in manifest['cases']:continue
    trace=json.loads((folder/manifest['cases'][case]['file']).read_text('utf-8'))
    hits=[row['sample']-6 for row in trace['samples'] if row['actorsBefore'][1]['health']>row['actors'][1]['health']]
    if len(hits)==1:witnesses.append({'case':case,'firstContactAfterAttackEdge':hits[0]})
   if witnesses and name in moves:moves[name]['measuredNativeStartup']={'samples':min(r['firstContactAfterAttackEdge'] for r in witnesses),'witnesses':witnesses,'limit':'Observed earliest contacts in close hit and crouch guard cases; exact all-distance active window remains under validation.'}
js='''/* Correct original UMK3 basic strike damage bindings. Calibration remains separate. */
(function(s){'use strict';const packs=PACKS;for(const[id,moves]of Object.entries(packs)){const d=s.FIGHT_DATA.characters[id];for(const[name,patch]of Object.entries(moves))if(d.moves[name]){
const m=d.moves[name];Object.assign(m,patch);
if(name==='crouch_hk'||name==='crouch_lk'){
 const fps=s.ARENA_ASSETS.characters[id].fps,total=m.startup+m.active+m.recovery;
 m.startup=(patch.measuredNativeStartup?.samples??(name==='crouch_hk'?11:8))/fps;m.recovery=Math.max(0,total-m.startup-m.active);
 m.basicStartupEvidence='Native crouch-kick first contacts: HK at 11 and LK at 8 source samples after the attack edge, independently measured in fresh crouch hit and crouch guard captures.';
}
if(m.air&&id!=='noob-saibot'){
 const directional=name.startsWith('nativeDirectional'),kick=patch.nativeStrike.index===10||patch.nativeStrike.index===11,first=directional?9:kick?10:9,end=directional?27:kick?27:24,fps=s.ARENA_ASSETS.characters[id].fps,total=Math.max(end+1,Math.round((m.startup+m.active+m.recovery)*fps));
 Object.assign(m,{startup:first/fps,active:(end-first)/fps,recovery:(total-end)/fps,activeRanges:[[first,end]],holdContactUntilLanding:true,nativeLandingContact:true,contactResponse:{ownerPauseSamples:8,fallGravityPerSample:directional?.75:.875,horizontalSpeedPerSample:0,onBlock:true}});
 m.basicAirEvidence='Shared native jump-strike controller; late descending contact and eight-sample hit pause followed by vertical acceleration witnessed in fresh mirror captures. Exact all-character presentation remains under comparison.';
}
}}
const proximity=PROXIMITY;for(const[id,buttons]of Object.entries(proximity))for(const[button,proof]of Object.entries(buttons)){const c=s.FIGHT_DATA.characters[id].normalControls[button];if(c?.standing&&c.standing.near!==c.standing.far){c.standing.nearRange=Math.max(c.standing.nearRange,proof.minimumKnownNativeRange);c.standing.nativeRangeEvidence=proof;}}
// Fresh captures retain the original Sonya controls. An older capture revision
// used swapped legacy HK/LK labels and cannot justify swapping current inputs.
for(const id of ['motaro','shao-kahn']){
 const d=s.FIGHT_DATA.characters[id];
 for(const control of Object.values(d.normalControls))for(const key of ['airVertical','airDirectional'])if(control[key]&&!d.moves[control[key]].air)delete control[key];
 if(s.NORMAL_REPERTOIRE.characters[id]?.controls)for(const control of Object.values(s.NORMAL_REPERTOIRE.characters[id].controls))for(const key of ['airVertical','airDirectional'])if(control[key]&&!d.moves[control[key]].air)delete control[key];
}
s.MK_BASIC_BINDING_CORRECTIONS={characters:Object.keys(packs),sonyaCrouchKickSwap:false,originalFidelityValidated:false};
// Native selection occurs after the first backward input step. Predict that
// step for near/far choice, then apply it physically on source sample two.
const command=s.FightCommands.action;s.FightCommands.action=function(p,d,t){const request=command(p,d,t),button=request?.event?.button,c=d.normalControls?.[button];if(!request||p.airborne||p.input.down||p.input.x!==-p.facing)return request;
 if(p.id==='scorpion'&&button==='punch2'&&request.move===c?.standing?.near&&p.opponentDistance+s.ARENA_ASSETS.characters[p.id].nativeGroundGait.backwardSpeed>c.standing.nearRange)return {...request,move:c.standing.far};
 if(p.id==='human-smoke'&&button==='kick2'&&request.move===c?.back&&p.opponentDistance<=71)return {...request,move:c.standing.near};return request;};
if(s.FIGHT_DATA.characters['mk-4'].moves.nativeDirectionalPunch){const m=s.FIGHT_DATA.characters['mk-4'].moves.nativeDirectionalPunch,fps=s.ARENA_ASSETS.characters['mk-4'].fps;m.startup=11/fps;m.activeRanges=[[11,27]];m.active=16/fps;}
const Base=s.FightArena;s.FightArena=class NativeBasicInputLead extends Base{
 state(p,name){if(p.id==='scorpion'&&name==='crouchGuard'&&p.nativeBasicBlockCrouched===false)name='guard';return super.state(p,name);}
 startAction(p,name,...args){const ok=super.startAction(p,name,...args),m=this.definition(p).moves[name];if(ok&&packs[p.id]&&!m.air&&!m.rootMotion&&!m.motionTimeline&&m.kind==='strike'&&[2,3].includes(m.nativeStrike?.index)&&p.input.x===-p.facing){p.action.nativeBasicBackLead={direction:p.input.x,speed:s.ARENA_ASSETS.characters[p.id].nativeGroundGait.backwardSpeed,applied:false};}return ok;}
 updatePlayer(p,dt){const action=p.action;super.updatePlayer(p,dt);const lead=action?.nativeBasicBackLead;if(p.action===action&&lead&&!lead.applied&&action.time*s.ARENA_ASSETS.characters[p.id].fps>=2-1e-8){p.x+=lead.direction*lead.speed;lead.applied=true;}}
};
const record=s.FightCommands.record;s.FightCommands.record=function(p,input,time,d){if(p.id==='scorpion'){const prev=p.previousInput||{};if(!input.block)delete p.nativeBasicBlockCrouched;else if(!prev.block)p.nativeBasicBlockCrouched=!!input.down&&(!!prev.down||['forward','backward','run','crouch','crouchGuard'].includes(p.state));}return record(p,input,time,d);};
const resolve=s.FightMovement.resolve;s.FightMovement.resolve=function(g){
 const old=g._positionBefore,ordered=[...g.players].sort((a,b)=>a.x-b.x),a=ordered[0],b=ordered[1];
 const eligible=g.players.length===2&&old&&[a,b].every(p=>s.ARENA_ASSETS.characters[p.id].universe==='mk'&&p.airborne&&(!p.action||g.definition(p).moves[p.action.name]?.kind==='strike')&&(!p.reaction||p.reaction.bodyPush))&&Math.abs(a.y-b.y)<38;
 const oldGap=eligible?old[b.index]-old[a.index]:0,rawGap=eligible?b.x-a.x:0;
 resolve(g);
 if(eligible&&rawGap<64&&oldGap>0&&rawGap<oldGap){const correction=Math.max(0,(oldGap-(b.x-a.x))/2);a.x-=correction;b.x+=correction;const edge=s.ARENA_RULES.edge,right=s.ARENA_RULES.width-edge;if(a.x<edge){b.x+=edge-a.x;a.x=edge;}if(b.x>right){a.x-=b.x-right;b.x=right;}}
};
})(typeof window==='undefined'?globalThis:window);
'''.replace('PACKS',json.dumps(packs,separators=(',',':'))).replace('PROXIMITY',json.dumps(proximity,separators=(',',':')))
(W/'arena/basicos-vinculos-mk.js').write_text(js,encoding='utf-8')
(E/'correcao-vinculos-mk.json').write_text(json.dumps({'geometrySha256':hashlib.sha256(G.read_bytes()).hexdigest(),'packs':packs,'proximity':proximity,'sonyaCrouchKickSwap':False,'validationComplete':False},indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;s=p.read_text('utf-8')
 if rel.endswith('.cjs'):s=s.replace("'locomocao-validada']","'locomocao-validada','basicos-vinculos-mk']")
 elif 'src="basicos-vinculos-mk.js' not in s:s=s.replace('<script src="sf-special-help.js','<script src="basicos-vinculos-mk.js?v=basicos-20261206-1"></script><script src="sf-special-help.js')
 p.write_text(s,encoding='utf-8')
print('Registered native basic damage corrections for',len(packs),'MK fighters; original Sonya bindings preserved')

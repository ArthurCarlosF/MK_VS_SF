"""Boss normals: arcade code windows and independently observed native AI poses."""
from pathlib import Path
import json,hashlib,copy
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';snapshot=json.loads((E/'chefes-estado.json').read_text());geometry=json.loads((W/'finalizacoes-trabalho/geometria-ataques-umk3.json').read_text());tables={c['nativeCharacterId']:c['records'] for c in geometry['additionalUnassignedSlots']};packs={};audit=[]
# Source intervals are complete, uninterrupted native AI actions. Their
# hit-only waits are replaced with the original ROM's whiff strike-check loop.
specs=[('motaro','punch',24,174,322,360,332,340,3,8,0),('motaro','kick',24,174,431,486,449,459,4,10,1),('shao-kahn','punch',25,164,1716,1759,1728,1742,1,14,0),('shao-kahn','kick',25,164,101,145,111,125,2,14,1),('shao-kahn','hammer',25,164,372,415,378,392,2,14,2)]
for id,name,slot,floor,begin,end,waitBegin,waitEnd,active,hitWait,index in specs:
 source=W/'evidencias/caminhada-chefes-20261122'/id/'trace.json';trace=json.loads(source.read_text());fps=trace['fps'];rows=trace['rows'];selected=rows[begin:waitBegin]+[rows[waitBegin]]*active+rows[waitEnd:end];startup=waitBegin-begin;duration=len(selected);bank=snapshot[id];clip='nativeBossBasic_'+name;frames=[];originFacing=rows[begin]['facing'];facings=[]
 for row in selected:
  pose=row['pose'];asset=pose[2:];frame=next((f for c in bank['clips'].values() for f in c['frames'] if f.get('asset')==asset),None);assert frame is not None,(id,name,pose)
  frame=copy.deepcopy(frame);frame['native_pose_pointer']=pose;frame['sourceFacing']=1;frames.append(frame);facings.append(row['facing']*originFacing)
 strike=tables[slot][index];pack=packs.setdefault(id,{'clips':{},'moves':{}});pack['clips'][clip]={'frames':frames,'loop':False,'sampleAligned':True}
 pack['moves'][name]={'clip':clip,'startup':startup/fps,'active':active/fps,'recovery':(duration-startup-active)/fps,'sampleRate':fps,'damage':strike['baseHitDamage']/166*100,'nativeChip':strike['baseBlockedDamage']/166*100,'box':{'x':strike['xOffset']-strike['width'],'y':floor-strike['yOffset']-strike['height'],'w':strike['width'],'h':strike['height']},'nativeStrike':{'index':index,'flags':strike['flags'],'bitAddress':strike['bitAddress']},'actorFacing':facings,'hitstop':0,'blockHitstop':0,'nativeBossBasic':{'startup':startup,'active':active,'duration':duration,'hitWait':hitWait,'aiOnlyControllerAdaptation':True,'source':str(source.relative_to(W)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'sourceSamples':[begin,end],'removedHitOnlyWait':[waitBegin,waitEnd],'originalStrikeRoutine':'0xffafefe0','limits':'Native AI action mapped to player buttons; source opponent-induced root displacement is deliberately not an intrinsic attack motion.'},'fidelityStatus':'Native AI pose order, directional turn, ROM damage/geometry, strike window and hit/whiff recovery measured. Cross-character reactions remain separately audited.'}
 audit.append({'id':id,'move':name,'startup':startup,'active':active,'recovery':duration-startup-active,'whiffDuration':duration,'firstHitDuration':duration+hitWait-active,'nativeHitDuration':end-begin,'poseFrames':len(frames),'facingChanges':len(set(facings))>1});assert duration+hitWait-active==end-begin
js="""/* Original boss basic attack scripts, mapped to crossover player controls. */
(function(s){const packs=PACKS;for(const[id,pack]of Object.entries(packs)){Object.assign(s.ARENA_ASSETS.characters[id].clips,pack.clips);for(const[name,patch]of Object.entries(pack.moves)){const m=s.FIGHT_DATA.characters[id].moves[name];Object.assign(m,patch);delete m.activeRanges;}}
const Base=s.FightArena;s.FightArena=class NativeBossBasicArena extends Base{
 hit(p,q,m,name){const ok=super.hit(p,q,m,name),a=p.action,c=m.nativeBossBasic;if(ok&&c&&a&&!a.nativeBossWaitAdded){a.nativeBossWaitAdded=true;const fps=m.sampleRate,remaining=Math.max(0,c.startup+c.active-Math.floor((a.time+1e-9)*fps));p.localHitstop=Math.max(p.localHitstop,Math.max(0,c.hitWait-remaining)/fps);}return ok;}
 updatePlayer(p,dt){const action=p.action,m=action&&this.definition(p).moves[action.name];super.updatePlayer(p,dt);if(action&&m?.nativeBossBasic&&action!==p.action)p.facing=action.initialFacing;}
};s.NATIVE_BOSS_BASIC_STATUS={moves:AUDIT,aiOnlyControllerAdaptation:true,completeFidelityValidated:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACKS',json.dumps(packs,separators=(',',':'))).replace('AUDIT',json.dumps(audit,separators=(',',':')))
(W/'arena/basicos-chefes-medidos.js').write_text(js,encoding='utf-8');(E/'chefes-basicos-medidos.json').write_text(json.dumps({'moves':audit,'arcadeDisassembly':'chefes-rotinas-originais.json','historicalReference':'chefes-especiais-trabalho/MKBOSS.C','romSha256':geometry['romSha256']},indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;text=p.read_text('utf-8')
 if rel.endswith('.cjs'):text=text.replace("'basicos-relogio-aereo-sf']","'basicos-relogio-aereo-sf','basicos-chefes-medidos']")
 elif 'src="basicos-chefes-medidos.js' not in text:text=text.replace('<script src="sf-special-help.js','<script src="basicos-chefes-medidos.js?v=basicos-20261207-1"></script><script src="sf-special-help.js')
 p.write_text(text,encoding='utf-8')
print('Boss native scripts:',len(audit),'normals; hit/whiff duration identities agree with complete native AI captures')

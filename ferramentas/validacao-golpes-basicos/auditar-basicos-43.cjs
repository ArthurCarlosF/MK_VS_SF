const fs=require('node:fs'),path=require('node:path'),w=require('./carregar-modelo-testes.cjs')(),B=w.ARENA_ASSETS.characters,D=w.FIGHT_DATA.characters;
const out=path.join(__dirname,'evidencias/basicos-43-20261206');fs.mkdirSync(out,{recursive:true});const rows=[];
for(const [id,b]of Object.entries(B)){
 const d=D[id],controls=d.normalControls||{},moves=new Map(),missing=[];
 for(const [button,c]of Object.entries(controls))for(const [variant,name]of Object.entries({standingFar:c.standing?.far,standingNear:c.standing?.near,crouch:c.crouch,airVertical:c.airVertical,airDirectional:c.airDirectional,back:c.back})){
  if(!name){if(!['back'].includes(variant))missing.push({button,variant});continue;}
  if(!moves.has(name))moves.set(name,{name,bindings:[]});moves.get(name).bindings.push({button,variant});
 }
 const records=[...moves.values()].map(r=>{const m=d.moves[r.name],clip=m&&b.clips[m.clip];return {...r,kind:m?.kind,air:!!m?.air,damage:m?.damage,startupFrames:m?.startup*b.fps,activeFrames:m?.active*b.fps,recoveryFrames:m?.recovery*b.fps,clipFrames:clip?.frames.length,invalidAssets:clip?.frames.filter(f=>!f||!b.assets[f.asset]).length,poseReferences:clip?.frames.filter(f=>f?.native_pose_pointer||b.assets[f?.asset]?.metadata?.frame_pointer).length,attackSamples:m?.attackTimeline?.filter(v=>v?.length).length,nativeStrike:m?.nativeStrike,nativeEvidence:m?.nativeEvidence,nativeSource:m?.sourceCase,fidelityStatus:m?.fidelityStatus,hasBox:!!m?.box};});
 rows.push({id,name:b.name,universe:b.universe,buttons:Object.keys(controls),missingBindings:missing,moves:records});
}
fs.writeFileSync(path.join(out,'inventario.json'),JSON.stringify({date:'2026-12-06',scope:'Basic attacks inventory only; does not assert original fidelity',rows},null,2));
console.log(JSON.stringify(rows.map(r=>({id:r.id,name:r.name,buttons:r.buttons.length,moves:r.moves.length,invalid:r.moves.filter(m=>!m.clipFrames||m.invalidAssets).length,nativePoses:r.moves.filter(m=>m.poseReferences).length,withTimeline:r.moves.filter(m=>m.attackSamples).length})),null,2));

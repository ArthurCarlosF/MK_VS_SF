'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),w=require('./carregar-modelo-testes.cjs')(),B=w.ARENA_ASSETS.characters,E=path.join(__dirname,'evidencias/validacao-rigorosa-basicos-20261209');fs.mkdirSync(E,{recursive:true});
const raw={0:'punch',1:'punch2',8:'kick2',9:'kick',10:'block',11:'run',4:'up',5:'down'},input=(keys,side)=>({x:(keys.includes(7)?1:keys.includes(6)?-1:0)*side,...Object.fromEntries(keys.filter(k=>raw[k]).map(k=>[raw[k],true]))}),results=[];
const pose=(g,p)=>{const f=g.clip(p,p.state).frames[p.frame];return f?.native_pose_pointer||B[p.id].assets[f?.asset]?.metadata?.frame_pointer||null;};
const revision=process.env.MK_STRICT_REVISION||'validacao-scorpion-r2-20261120',select=w.FightReactions.select;
w.FightReactions.select=function(g,a,p,m,guarded){const profile=select(g,a,p,m,guarded);if(g._strictBasicBindings)g._strictBasicBindings.push({key:[a.id,p.id,a.action?.name||'',a.airborne?a.jumpKind:'ground',p.airborne?'air':p.input.down?'crouch':'standing',guarded?'block':'hit'].join('|'),profile:profile?.id,move:a.action?.name,attacker:a.id,target:p.id,guarded,time:g.elapsed});return profile;};
for(const rival of (process.env.MK_STRICT_RIVALS?.split(',')||['mk-4','mk-1'])){
const file=path.join(__dirname,'evidencias',revision,'original',rival,'trace.json'),capture=JSON.parse(fs.readFileSync(file));
for(const c of capture.cases.filter(c=>['basics','defense'].includes(c.group)&&(!process.env.MK_STRICT_CASES||process.env.MK_STRICT_CASES.split(',').includes(c.id))))for(const side of [1,-1]){
 const g=new w.FightArena(B,['scorpion',rival],w.FIGHT_DATA,{mode:'training'});g.phase='fight';g.timer=999;g._strictBasicBindings=[];
 g.players.forEach((p,i)=>{p.x=550+(c.initial[i].x-c.initial[0].x)*side;p.facing=(i?-1:1)*side;const clip=B[p.id].clips.idle,poses=clip.frames.map(f=>f.native_pose_pointer),observed=[];for(const r of c.samples.slice(0,12)){if(!poses.includes(r.after[i].pose))break;observed.push(r.after[i].pose);}if(poses.includes(c.initial[i].pose)){p.frame=poses.map((x,index)=>({index,error:observed.length?observed.reduce((n,x,j)=>n+(poses[(index+j)%poses.length]!==x),0):x!==c.initial[i].pose?999:0})).sort((a,b)=>a.error-b.error)[0].index;p.clock=0;}});
 const p=g.players[0];p.motion=w.FightMovement.init(g,p);if(B.scorpion.clips.forward.frames.some(f=>f.native_pose_pointer===c.initial[0].pose)){g.state(p,'forward');p.frame=B.scorpion.clips.forward.frames.findIndex(f=>f.native_pose_pointer===c.initial[0].pose);p.motion.queue=[{x:side},{x:side}];}
 let tick=0,first=null;const models=[];
 for(let i=0;i<c.samples.length;i++){const r=c.samples[i],end=Math.floor((i+1)*240/capture.fps+1e-8);while(tick<end){g.step(1/240,r.raw.map(keys=>input(keys,side)));tick++;}if(first===null&&r.after.some((a,j)=>a.health<r.before[j].health))first=i;models.push(g.players.map((a,j)=>({x:(a.x-550)*side+c.initial[0].x,y:c.initial[j].y-a.y,health:a.health*1.66,pose:pose(g,a),state:a.state,action:a.action?.name||null,reaction:a.reaction?.profile||null,controlFree:a.reaction?.controlFree??true})));}
 if(first===null){results.push({rival,case:c.id,side,contact:false,status:'NO_CONTACT',sourceSha256:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')});continue;}
 const target=1-c.owner,failures=[],metrics={positionSamples:0,poseSamples:0,positionFailures:0,poseFailures:0,missingPoses:0,ownerPoseFailures:0,targetPoseFailures:0,maximumPositionError:0};
 for(let i=first;i<c.samples.length;i++)for(const port of [c.owner,target]){
  const actual=models[i][port],near=c.samples.slice(Math.max(0,i-1),Math.min(c.samples.length,i+2)).map(r=>r.after[port]);
  // Allow a single common source-frame displacement for both coordinates,
  // never choose X and Y independently from different reference frames.
  const error=Math.min(...near.map(a=>Math.max(Math.abs(actual.x-a.x),Math.abs(actual.y-a.y))));metrics.positionSamples++;metrics.maximumPositionError=Math.max(metrics.maximumPositionError,error);
  if(error>1+1e-6){metrics.positionFailures++;if(failures.length<(Number(process.env.MK_STRICT_MAX_FAILURES)||16))failures.push({sample:i,port,kind:'position',error,actual,expected:c.samples[i].after[port]});}
  // Certify contact/reaction presentation only, excluding passive idle cycles.
  if(actual.reaction||actual.action){metrics.poseSamples++;if(!actual.pose)metrics.missingPoses++;if(!actual.pose||!near.some(a=>a.pose===actual.pose)){metrics.poseFailures++;metrics[port===c.owner?'ownerPoseFailures':'targetPoseFailures']++;if(failures.length<(Number(process.env.MK_STRICT_MAX_FAILURES)||16))failures.push({sample:i,port,kind:actual.pose?'pose':'missingPose',actual:actual.pose,expected:near.map(a=>a.pose),state:actual.state,reaction:actual.reaction});}}
 }
 results.push({rival,case:c.id,side,owner:c.owner,contact:true,firstContact:first,metrics,pass:metrics.positionFailures===0&&metrics.poseFailures===0,bindings:g._strictBasicBindings,failures});
}
console.log('REACTION AUDIT',rival,results.filter(r=>r.rival===rival&&r.pass).length,'passed of',results.filter(r=>r.rival===rival&&r.contact).length,'contact cases');
fs.writeFileSync(path.join(E,revision+'-reacoes-mk'+(process.env.MK_STRICT_LABEL?'-'+process.env.MK_STRICT_LABEL:'')+'.json'),JSON.stringify({revision,criterion:'Independent original input replays; both actors after contact; position within one native pixel and one common native frame; native displayed pose within one frame while attacking/reacting. No-contact cases are separately retained. Does not certify blood/audio or active-window boundaries.',results},null,2));
}
console.log('STRICT REACTION AUDIT',results.filter(r=>r.pass).length,'PASS',results.filter(r=>r.contact&&!r.pass).length,'FAIL',results.filter(r=>!r.contact).length,'NO CONTACT');

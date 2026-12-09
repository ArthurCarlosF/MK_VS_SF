const fs=require('node:fs'),path=require('node:path'),w=require('./carregar-modelo-testes.cjs')(),B=w.ARENA_ASSETS.characters,E=path.join(__dirname,'evidencias/basicos-43-20261206'),root=path.join(__dirname,'basicos-nativos-frescos-20261206'),rows=[];
const input=keys=>({x:keys.includes(7)?1:keys.includes(6)?-1:0,down:keys.includes(5),up:keys.includes(4),punch:keys.includes(0),punch2:keys.includes(1),kick:keys.includes(9),kick2:keys.includes(8),block:keys.includes(10),run:keys.includes(11)});
const ids=process.argv.slice(2).length?process.argv.slice(2):fs.readdirSync(root);
for(const native of ids){const folder=path.join(root,native),file=path.join(folder,'manifesto.json');if(!fs.existsSync(file))continue;const manifest=JSON.parse(fs.readFileSync(file)),id=native==='mk-18'?'scorpion':native,b=B[id];if(!b)continue;
for(const [name,entry]of Object.entries(manifest.cases)){
const trace=JSON.parse(fs.readFileSync(path.join(folder,entry.file))),g=new w.FightArena(B,[id,id],w.FIGHT_DATA,{mode:'training'});g.phase='fight';g.timer=999;const[p,q]=g.players;const start=trace.initial;p.x=550;q.x=550+start[1].x-start[0].x;p.facing=start[0].facing;q.facing=start[1].facing;const origin=550;
for(const [j,actor]of g.players.entries()){
 const poses=b.clips.idle.frames.map(f=>f.native_pose_pointer),observed=[];
 for(const row of trace.samples.slice(0,12)){const next=row.actors[j];if(next.actionCode!==0x303||!poses.includes(next.pose))break;observed.push(next.pose);}
 // Align only the pre-existing idle animation phase. Stop at the first native
 // transition or reaction: no attack or damage outcome is replayed into model.
 const candidates=poses.map((pose,index)=>({index,error:(pose===start[j].pose?0:100)+observed.reduce((sum,p,i)=>sum+(poses[(index+i)%poses.length]!==p),0)})).sort((a,b)=>a.error-b.error);
 if(poses.includes(start[j].pose))actor.frame=candidates[0].index;
}
let tick=0,maxOwnerError=0,maxHealthError=0,firstNative=null,firstModel=null,expectedTotal=0,actualTotal=0;
for(let i=0;i<trace.samples.length;i++){const sample=trace.samples[i],before=q.health,end=Math.floor((i+1)*240/manifest.fps+1e-8);while(tick<end){g.step(1/240,[input(sample.keys),input(sample.secondKeys)]);tick++;}
const nativeDamage=start[1].health-sample.actors[1].health,modelDamage=(100-q.health)*166/100;maxHealthError=Math.max(maxHealthError,Math.abs(nativeDamage-modelDamage));expectedTotal=nativeDamage;actualTotal=modelDamage;
if(firstNative===null&&nativeDamage>0)firstNative=i;if(firstModel===null&&q.health<100)firstModel=i;
maxOwnerError=Math.max(maxOwnerError,Math.abs((p.x-origin)-(sample.actors[0].x-start[0].x)));
}
const difference=actualTotal-expectedTotal,contactDifference=firstModel===null||firstNative===null?firstModel===firstNative?0:null:firstModel-firstNative;
rows.push({id,case:name,expectedNativeDamage:expectedTotal,actualNativeDamage:actualTotal,damageDifference:difference,firstNative,firstModel,contactDifference,maxHealthError,maxOwnerPositionError:maxOwnerError,pass:Math.abs(difference)<1e-6&&contactDifference!==null&&Math.abs(contactDifference)<=1});
}
const own=rows.filter(r=>r.id===id);console.log(id,own.filter(r=>r.pass).length+'/'+own.length);
fs.writeFileSync(path.join(E,'comparacao-inputs-mk.json'),JSON.stringify({criterion:'Fresh independent native inputs on each fighter mirror. Total health loss must agree exactly in native units, first contact within one native frame. Position error is separately recorded, not certified by this first pass.',rows},null,2));
}
console.log('NATIVE BASIC COMPARISON',rows.filter(r=>r.pass).length+'/'+rows.length);

const fs=require('fs'),path=require('path'),w=require('./carregar-modelo-testes.cjs')(),B=w.ARENA_ASSETS.characters,E='evidencias/basicos-43-20261206',root='basicos-sf-nativos-20261206',results=[];
const input=keys=>({x:keys.includes(7)?1:keys.includes(6)?-1:0,down:keys.includes(5),up:keys.includes(4),punch:keys.includes(0),punch2:keys.includes(8),punch3:keys.includes(1),kick:keys.includes(9),kick2:keys.includes(10),kick3:keys.includes(11)});
for(const native of process.argv.slice(2).length?process.argv.slice(2):fs.readdirSync(root)){
const folder=path.join(root,native),manifest=JSON.parse(fs.readFileSync(path.join(folder,'manifesto.json'))),id=native==='sf-0'?'ryu':native;
for(const[name,c]of Object.entries(manifest.cases)){
const t=JSON.parse(fs.readFileSync(path.join(folder,c.file))),g=new w.FightArena(B,[id,id],w.FIGHT_DATA,{mode:'training'});g.phase='fight';g.timer=999;const[p,q]=g.players;p.x=450;q.x=450+(t.initial[1].x-t.initial[0].x)*1.25;p.facing=t.initial[0].facing;q.facing=t.initial[1].facing;
for(const[j,a]of g.players.entries()){const f=B[id].clips.idle.frames.findIndex(f=>f.native_pose_pointer===t.initial[j].pose);if(f>=0)a.frame=f;if(t.initial[j].y>40){g.beginJump(a);a.y=(t.initial[j].y-40)*1.25;a.motion.reactionFall={velocity:0};}}
let tick=0,firstNative=null,firstModel=null,nativeDamage=0,modelDamage=0,actions=[];
for(let i=0;i<t.samples.length;i++){
 const r=t.samples[i],end=Math.floor((i+1)*240/manifest.fps+1e-8);while(tick<end){g.step(1/240,[input(r.keys),input(r.secondKeys)]);for(const e of g.events)if(e.type==='action'&&e.player===0)actions.push(e.move);tick++;}
 nativeDamage=t.initial[1].logicalHealth-r.actors[1].logicalHealth;modelDamage=(100-q.health)*1.44;if(firstNative===null&&nativeDamage>0)firstNative=i;if(firstModel===null&&modelDamage>1e-6)firstModel=i;
}
const outcome=(firstNative===null)===(firstModel===null),delta=firstNative===null||firstModel===null?null:firstModel-firstNative;
results.push({id,case:name,nativeDamage,modelDamage,firstNative,firstModel,contactDifference:delta,actions:[...new Set(actions)],outcomeAgrees:outcome,pass:outcome&&(delta===null||Math.abs(delta)<=2)});
}
const own=results.filter(r=>r.id===id);console.log(id,own.filter(r=>r.pass).length+'/'+own.length);fs.writeFileSync(path.join(E,'comparacao-inputs-sf.json'),JSON.stringify({scope:'Independent original input replay. Contact/no-contact and initial contact within two source frames; Turbo phase, all poses, recovery and random damage are separate evidence, not certified by this preliminary criterion.',results},null,2));
}console.log('SF CONTACT',results.filter(r=>r.pass).length+'/'+results.length);

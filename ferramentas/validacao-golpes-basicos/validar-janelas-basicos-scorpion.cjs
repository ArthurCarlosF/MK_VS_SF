'use strict';
const fs=require('fs'),path=require('path'),w=require('./carregar-modelo-testes.cjs')(),B=w.ARENA_ASSETS.characters,E=path.join(__dirname,'evidencias/validacao-rigorosa-basicos-20261209'),root='D:/Projetos/Mortal Kombat vs Street Fighter/comparacao/passo-5',fps=B.scorpion.fps,rows=[];
const raw={0:'punch',1:'punch2',8:'kick2',9:'kick',10:'block',11:'run',4:'up',5:'down'},input=(v={},side)=>{const out={...v,x:(v.x||0)*side};for(const key of v.raw||[])if(raw[key])out[raw[key]]=true;else if(key===6||key===7)out.x=(key===7?1:-1)*side;delete out.raw;return out;};
for(const revision of process.argv.slice(2).length?process.argv.slice(2):['janelas-01','limites-01','ar-tarde-01','ar-guarda-01']){
const dir=path.join(root,revision,'original/umk3/rep-1');if(!fs.existsSync(dir))continue;
for(const name of fs.readdirSync(dir)){
const file=path.join(dir,name,'trace.json');if(!fs.existsSync(file))continue;const t=JSON.parse(fs.readFileSync(file));
if(process.env.MK_WINDOW_CASE_FILTER&&!t.id.includes(process.env.MK_WINDOW_CASE_FILTER))continue;
for(const side of [1,-1]){
const g=new w.FightArena(B,['scorpion','scorpion'],w.FIGHT_DATA,{mode:'training'});g.phase='fight';g.timer=999;g.players.forEach((p,i)=>{p.x=550+(t.initial.players[i].x-t.initial.players[0].x)*side;p.facing=t.initial.players[i].facing*side;const f=B.scorpion.clips.idle.frames.findIndex(f=>f.native_pose_pointer===t.initial.players[i].pose);if(f>=0)p.frame=f;});
for(const[port,p]of g.players.entries()){
 const initial=t.initial.players[port],crouch=B.scorpion.clips.crouch.frames.findIndex(f=>f.native_pose_pointer===initial.pose);
 if(crouch>=0){g.state(p,'crouch');p.frame=crouch;p.nativeCrouchSince=-1;p.input.down=true;p.previousInput.down=true;}
 if(port===0&&t.meta.posture?.startsWith('air')){
  p.input={x:t.meta.posture==='airForward'?side:0};g.beginJump(p);const j=B.scorpion.movement.jumps[p.jumpKind],frames=B.scorpion.clips[p.jumpKind].frames,height=t.initial.players[1].y-initial.y;
  const delta=initial.y-t.samples[0].after.players[port].y;const candidates=j.heights.map((y,index)=>({index,error:Math.abs(y-height)+(frames[index]?.native_pose_pointer===initial.pose?0:1000),velocityError:Math.abs(((j.heights[index+1]??0)-y)-delta)})).sort((a,b)=>a.error-b.error||a.velocityError-b.velocityError);const selected=candidates[0];
  if(selected.error>1)throw Error('Initial airborne fixture cannot be independently aligned: '+t.id+' '+JSON.stringify(selected));
  p.motion.jumpAge=selected.index+1;p.y=height;p.frame=selected.index;p.clock=0;p.input={x:0};
 }
}
let tick=0;const native=[[],[]],actual=[[],[]],previous=[100,100],diagnostic=[];
for(let i=0;i<t.samples.length;i++){const r=t.samples[i],end=Math.floor((i+1)*240/fps+1e-8);while(tick<end){g.step(1/240,r.input.map(v=>input(v,side)));tick++;}if(process.env.MK_WINDOW_CASE_FILTER&&i<32)diagnostic.push({sample:i,native:r.after.players,model:g.players.map(p=>({x:p.x,y:p.y,state:p.state,frame:p.frame,pose:g.clip(p,p.state).frames[p.frame]?.native_pose_pointer,action:p.action?.name,age:p.action?.time*fps}))});for(let port=0;port<2;port++){if(g.players[port].health<previous[port]-1e-7)actual[port].push({sample:i,damage:(previous[port]-g.players[port].health)*1.66});previous[port]=g.players[port].health;const damage=r.before.players[port].health-r.after.players[port].health;if(damage>0)native[port].push({sample:i,damage});}}
const pass=actual.every((hits,port)=>hits.length===native[port].length&&hits.every((h,i)=>Math.abs(h.damage-native[port][i].damage)<1e-6&&Math.abs(h.sample-native[port][i].sample)<=1));rows.push({revision,case:t.id,side,native,actual,pass,...(diagnostic.length?{diagnostic}:{})});
}
}
console.log('WINDOW',revision,rows.filter(r=>r.revision===revision&&r.pass).length+'/'+rows.filter(r=>r.revision===revision).length);
}fs.mkdirSync(E,{recursive:true});fs.writeFileSync(path.join(E,process.env.MK_WINDOW_CASE_FILTER?'scorpion-janelas-diagnostico.json':'scorpion-janelas.json'),JSON.stringify({criterion:'Original delayed-entry, boundary and airborne contact inputs, exact native damage and contact count, first contact within one native frame. Passing finite witnesses does not certify every unobserved continuous boundary.',rows},null,2));console.log('NATIVE WINDOWS',rows.filter(r=>r.pass).length+'/'+rows.length);

const fs=require('fs'),assert=require('assert/strict'),w=require('./carregar-modelo-testes.cjs')(),B=w.ARENA_ASSETS.characters,results=[];
for(const rival of ['sf-10','ryu','sf-1','scorpion','mk-4'])for(const side of [1,-1])for(const button of ['punch2','punch3'])for(const condition of ['idle','guard','far','air','invulnerable','recovering','escape']){
const g=new w.FightArena(B,['sf-10',rival],w.FIGHT_DATA,{mode:'training'});g.phase='fight';g.timer=999;const[p,q]=g.players;p.x=550;q.x=550+side*(condition==='far'?200:65);p.facing=side;q.facing=-side;let tick=0,first=null,end=null,contacts=[],escaped=false;const health=q.health;
try{
 for(;tick<1500;tick++){
  if(tick===30){if(condition==='air'){g.beginJump(q);q.y=80;}if(condition==='invulnerable')q.invulnerable=1;if(condition==='recovering')q.stun=1;}
  const target=condition==='guard'&&tick>=32?{block:true,x:-q.facing}:condition==='escape'&&tick>60?{punch:Math.floor(tick/6)%2===0,kick:Math.floor(tick/6)%2!==0}:{};
  const before=q.health;g.step(1/240,[{down:true,[button]:tick>=32&&tick<36},target]);
  if(g.events.some(e=>e.type==='grabEscape'))escaped=true;
  if(q.health<before)contacts.push({sample:(tick-32)*B['sf-10'].fps/240,damage:(before-q.health)*1.44});
  if(g.grapples.length&&first===null)first=tick;if(first!==null&&!g.grapples.length&&end===null)end=tick;
  for(const a of [p,q]){assert(Number.isFinite(a.x)&&Number.isFinite(a.y));assert(B[a.id].assets[g.clip(a,a.state).frames[a.frame].asset]);}
 }
 const canGrab=['idle','guard','escape'].includes(condition);
 assert.equal(first!==null,canGrab,'conditional grab dispatch');
 if(canGrab&&condition!=='escape'){assert.equal(contacts.length,4,'four bite phases');assert(Math.abs((health-q.health)*1.44-38)<1e-6,'native total damage');for(const[i,c]of contacts.entries())assert(Math.abs(c.sample-[33,77,122,166][i])<=2,'native phase timing '+JSON.stringify(c));}
 if(condition==='escape')assert(escaped,'mash escape');
 assert(!p.action&&!g.grapples.length&&!q.reaction&&!q.knockdown,'released and recovered');
 results.push({rival,side,button,condition,pass:true,contacts});
}catch(e){results.push({rival,side,button,condition,pass:false,error:e.message,first,end,contacts});}
}
const failures=results.filter(r=>!r.pass);fs.writeFileSync('evidencias/basicos-43-20261206/zangief-agarramento-testes.json',JSON.stringify({results,failures},null,2));console.log('CROUCH BITE',results.length-failures.length+'/'+results.length,'FAIL',failures.length);console.log(failures.slice(0,4));if(failures.length)process.exitCode=1;

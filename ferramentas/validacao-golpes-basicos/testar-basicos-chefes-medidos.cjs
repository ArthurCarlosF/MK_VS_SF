const fs=require('fs'),assert=require('assert/strict'),w=require('./carregar-modelo-testes.cjs')(),B=w.ARENA_ASSETS.characters,audit=JSON.parse(fs.readFileSync('evidencias/basicos-43-20261206/chefes-basicos-medidos.json')),rows=[];
for(const spec of audit.moves)for(const rival of ['scorpion','mk-4','ryu','sf-1'])for(const side of [1,-1])for(const scenario of ['hit','guard','whiff']){
 const g=new w.FightArena(B,[spec.id,rival],w.FIGHT_DATA,{mode:'training'});g.phase='fight';g.timer=999;const[p,q]=g.players;p.x=500;q.x=500+side*(scenario==='whiff'?300:70);p.facing=side;q.facing=-side;const m=g.definition(p).moves[spec.move],c=m.nativeBossBasic;let ended=null,first=null,health=q.health,events=[];
 try{
  assert(g.startAction(p,spec.move));
  for(let tick=0;tick<600;tick++){
   const before=q.health;g.step(1/240,[{},scenario==='guard'?{block:true,x:side}:{}]);if(q.health<before&&first===null)first=g.elapsed*m.sampleRate;
   events.push(...g.events);if(!p.action&&ended===null)ended=g.elapsed*m.sampleRate;
   for(const a of [p,q]){assert(Number.isFinite(a.x)&&Number.isFinite(a.y));assert(B[a.id].assets[g.clip(a,a.state).frames[a.frame].asset]);}
  }
  assert(ended!==null,'complete recovery');assert.equal(p.facing,side,'restored facing');
  if(scenario==='whiff'){assert.equal(q.health,health);assert(Math.abs(ended-spec.whiffDuration)<=1,'native whiff duration '+ended);}
  else{const expected=scenario==='guard'?m.nativeChip:m.damage;assert(Math.abs((health-q.health)-expected)<1e-6,'ROM contact damage');assert(Math.abs(first-spec.startup)<=1.2,'native contact window '+first);assert(Math.abs(ended-spec.firstHitDuration)<=1.2,'native hit duration '+ended);}
  rows.push({id:spec.id,move:spec.move,rival,side,scenario,pass:true,first,ended});
 }catch(e){rows.push({id:spec.id,move:spec.move,rival,side,scenario,pass:false,error:e.message,first,ended,events:events.filter(e=>['hit','block','action','reaction'].includes(e.type)).slice(0,10)});}
}
const failures=rows.filter(r=>!r.pass);fs.writeFileSync('evidencias/basicos-43-20261206/chefes-basicos-testes.json',JSON.stringify({passed:rows.length-failures.length,total:rows.length,failures,rows},null,2));console.log('BOSS BASICS',rows.length-failures.length+'/'+rows.length,'FAIL',failures.length);console.log(failures.slice(0,4));if(failures.length)process.exitCode=1;

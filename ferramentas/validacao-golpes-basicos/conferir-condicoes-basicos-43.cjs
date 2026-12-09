const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),w=require('./carregar-modelo-testes.cjs')(),B=w.ARENA_ASSETS.characters,D=w.FIGHT_DATA.characters,E=path.join(__dirname,'evidencias/basicos-43-20261206'),report=JSON.parse(fs.readFileSync(path.join(E,'funcional.json'))),checked=[],unresolved=[];
function match(id,victim,side=1,gap=80){const g=new w.FightArena(B,[id,victim],w.FIGHT_DATA,{mode:'training'});g.phase='fight';g.timer=999;const[p,q]=g.players;p.x=550;q.x=550+side*gap;p.facing=side;q.facing=-side;return g;}
const ticks=(g,n,input)=>{for(let i=0;i<n;i++)g.step(1/240,[input||{},{}]);};
for(const fail of report.failures){try{
if(fail.error==='action rejected'){
const m=D[fail.id].moves[fail.move];assert(m.grapple,'non-grapple rejected');assert(['air','recovering','far'].includes(fail.situation));
const g=match(fail.id,fail.victim,fail.side,fail.situation==='far'?260:44),[p,q]=g.players;
if(fail.situation==='air'){g.beginJump(q);q.airborne=true;q.y=75;q.motion.jumpAge=12;}
if(fail.situation==='recovering')q.stun=.1;
assert.equal(g.canStart(p,fail.move),false);assert.equal(g.startAction(p,fail.move),false);assert(!g.grapples.length);checked.push({...fail,classification:'Correctly rejected unavailable throw; independent negative test passed'});
}else if(fail.error==='input did not select an attack'&&fail.variant==='crouch'){
const g=match(fail.id,B[fail.id].universe==='mk'?'ryu':'scorpion',1,200),p=g.players[0];ticks(g,Math.ceil(8*240/B[p.id].fps),{down:true});ticks(g,Math.ceil(4*240/B[p.id].fps),{down:true,[fail.button]:true});assert(g.events.some(e=>e.type==='action'&&e.player===0));checked.push({...fail,classification:'Passed after native crouch preparation before the fresh attack edge'});
}else if(fail.error==='input did not select an attack'&&['motaro','shao-kahn'].includes(fail.id)&&['airVertical','airDirectional'].includes(fail.variant)){
const d=D[fail.id],c=d.normalControls[fail.button];assert(!c[fail.variant],'Ground-only boss move still advertised as an air normal');const g=match(fail.id,'ryu'),p=g.players[0];g.beginJump(p);p.airborne=true;p.y=75;p.motion.jumpAge=12;ticks(g,8,{[fail.button]:true});assert(!g.events.some(e=>e.type==='action'&&e.player===0),'invented boss air normal');checked.push({...fail,classification:'Unsupported boss air-normal alias removed; airborne input correctly does not invent an attack'});
}else throw Error('Unclassified failure');
}catch(e){unresolved.push({...fail,reviewError:e.message});}}
const total=report.characters.reduce((n,r)=>n+r.cases,0);fs.writeFileSync(path.join(E,'condicoes-conferidas.json'),JSON.stringify({scope:'Review of test fixture preconditions, not removal of gameplay defects.',characters:report.characters.length,totalCases:total,originalPassed:report.passed,reviewedPassed:checked.length,unresolved,checked,originalFidelityValidated:false},null,2));console.log('PRECONDITIONS',report.characters.length,'fighters; reviewed',checked.length,'unresolved',unresolved.length);if(unresolved.length){console.log(unresolved.slice(0,4));process.exitCode=1;}

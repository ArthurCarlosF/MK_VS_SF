const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),w=require('./carregar-modelo-testes.cjs')(),B=w.ARENA_ASSETS.characters,D=w.FIGHT_DATA.characters;
const E=path.join(__dirname,'evidencias/basicos-43-20261206');fs.mkdirSync(E,{recursive:true});const report={scope:'Functional basic attacks, real controller selection and contact matrix. Original comparison is separately required before ticking validation.',characters:[],failures:[],passed:0};
const run=(g,n,a={},b={})=>{for(let i=0;i<n;i++)g.step(1/240,[a,b]);};
function setup(id,victim,side,gap){const g=new w.FightArena(B,[id,victim],w.FIGHT_DATA,{mode:'training'});g.phase='fight';g.timer=999;const[p,q]=g.players;p.x=550;q.x=550+gap*side;p.facing=side;q.facing=-side;return g;}
function air(g,p){g.beginJump(p);p.y=75;p.airborne=true;p.motion.jumpAge=12;}
const ids=process.argv.slice(2).length?process.argv.slice(2):Object.keys(B);
for(const id of ids){const d=D[id],normal=new Map(),row={id,name:B[id].name,cases:0,passed:0,failures:[]};
for(const [button,c]of Object.entries(d.normalControls))for(const [variant,name]of Object.entries({far:c.standing?.far,near:c.standing?.near,crouch:c.crouch,airVertical:c.airVertical,airDirectional:c.airDirectional,back:c.back}))if(name&&!normal.has(name))normal.set(name,{button,variant,name});
const same=Object.keys(B).filter(k=>B[k].universe===B[id].universe&&k!==id),other=Object.keys(B).filter(k=>B[k].universe!==B[id].universe),rivals=[same[0],same[1],other[0],other[1]];
for(const n of normal.values())for(const victim of rivals)for(const side of [1,-1])for(const situation of ['standing','guard','crouch','crouchGuard','air','attacking','recovering','far']){
const key={id,move:n.name,victim,side,situation};row.cases++;
try{const m=d.moves[n.name];assert(m,'missing move');const g=setup(id,victim,side,situation==='far'?260:n.variant==='near'?44:80),[p,q]=g.players;
if(m.air)air(g,p);if(situation==='air')air(g,q);
const qi={down:situation==='crouch'||situation==='crouchGuard'};
if(situation==='guard'||situation==='crouchGuard'){if(D[victim].guard==='back')qi.x=side;else qi.block=true;}
if(situation==='attacking')assert(g.startAction(q,D[victim].normalControls.punch.standing.far));
if(situation==='recovering')q.stun=.1;
if(!g.canStart(p,n.name)&&m.grapple){assert(situation==='air'||situation==='recovering'||situation==='far','unexpected throw rejection');row.passed++;report.passed++;continue;}
assert(g.startAction(p,n.name),'action rejected');let prev=[p.health,q.health];
for(let i=0;i<Math.max(360,Math.ceil((m.startup+m.active+m.recovery+.8)*240));i++){
g.step(1/240,[{},qi]);for(const [j,a]of g.players.entries()){assert(Number.isFinite(a.x)&&Number.isFinite(a.y)&&Number.isFinite(a.health),'nonfinite state');assert(a.y>=0&&a.health>=0&&a.health<=prev[j]+1e-7,'invalid health/height');prev[j]=a.health;const c=g.clip(a,a.state),f=c.frames[a.frame];assert(f&&B[a.id].assets[f.asset],'missing displayed frame');}
}
assert(!p.action,'attack stuck');assert(!p.airborne&&p.y===0,'attacker suspended');assert.equal(g.tethers.length,0);assert.equal(g.grapples.length,0);row.passed++;report.passed++;
}catch(e){const fail={...key,error:e.message};row.failures.push(fail);report.failures.push(fail);}
}
// Verify dispatch via a fresh button edge, independently from startAction.
for(const [button,c]of Object.entries(d.normalControls))for(const variant of ['far','near','crouch','airVertical','airDirectional','back']){
const expected=variant==='far'?c.standing?.far:variant==='near'?c.standing?.near:c[variant];if(!expected)continue;row.cases++;
try{const g=setup(id,rivals[2],1,variant==='near'?44:200),p=g.players[0];if(variant.startsWith('air')){air(g,p);p.jumpKind=variant==='airDirectional'?'jumpForward':'jump';}
if(variant==='crouch')run(g,Math.ceil(8*240/B[id].fps),{down:true});
const input={[button]:true,down:variant==='crouch',x:variant==='back'?-1:0};run(g,Math.ceil(4*240/B[id].fps),input);assert(g.events.some(e=>e.type==='action'&&e.player===0),'input did not select an attack');row.passed++;report.passed++;
}catch(e){const fail={id,button,variant,error:e.message};row.failures.push(fail);report.failures.push(fail);}}
report.characters.push(row);fs.writeFileSync(path.join(E,'funcional.json'),JSON.stringify(report,null,2));console.log(id,row.passed+'/'+row.cases,'failures',row.failures.length);
}console.log('TOTAL',report.passed,'FAIL',report.failures.length);if(report.failures.length)process.exitCode=1;

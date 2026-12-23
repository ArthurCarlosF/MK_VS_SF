'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=process.env.MK_ROOT||(fs.existsSync(path.join(__dirname,'rede/server.cjs'))?__dirname:path.resolve(__dirname,'../../expansao'));
const localFixture=path.join(__dirname,'evidencias/validacao-sonya-limite-20261222/original/mk-1/limite-altura.json');
const file=process.env.MK_SONYA_PROBE_FILE||(fs.existsSync(localFixture)?localFixture:path.resolve(__dirname,'../../validacao-golpes-basicos/sonya-oito/limite-altura.json'));
const w=require('./carregar-modelo-testes.cjs')(root),bank=w.ARENA_ASSETS.characters,fixture=JSON.parse(fs.readFileSync(file,'utf8')),results=[];
for(const row of fixture.rows)for(const side of [1,-1]){
 const g=new w.FightArena(bank,['scorpion','mk-1'],w.FIGHT_DATA,{mode:'training'});g.phase='fight';g.timer=999;const[a,b]=g.players;
 a.x=550;b.x=a.x+(row.after[1].x-row.after[0].x)*side;a.facing=side;b.facing=-side;
 // The native floor-root is 85 in this fixture. Probe the actual post-step
 // coordinates; the native fixture changed only the attacker's RAM root Y.
 a.y=85-row.after[0].y;a.airborne=true;a.jumpKind='jump';b.input={block:true};g.state(b,'guard');
 b.frame=bank['mk-1'].clips.guard.frames.findIndex(f=>f.native_pose_pointer===row.before[1].pose);assert(b.frame>=0);
 assert(g.startAction(a,'normal_airVertical_lk'));a.action.time=12/bank.scorpion.fps;
 const move=g.definition(a).moves[a.action.name],strike=g.activeBox(a,a.action),contact=g.strikeHurtBoxes(b,a,move).some(hurt=>w.FightCollision.overlap(strike,hurt));
 assert.equal(contact,row.contact,`Native guard boundary differs at delta ${row.deltaY}, side ${side}`);
 results.push({deltaY:row.deltaY,side,contact});
}
console.log('PASS Sonya native fractional-height collision boundary:',results.length,'probes');

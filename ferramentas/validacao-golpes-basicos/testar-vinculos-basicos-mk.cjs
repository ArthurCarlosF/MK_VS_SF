const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),w=require('./carregar-modelo-testes.cjs')(),B=w.ARENA_ASSETS.characters,D=w.FIGHT_DATA.characters,E=path.join(__dirname,'evidencias/basicos-43-20261206'),rom=fs.readFileSync('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/entradas/umk3-r12-maincpu.bin'),proof=JSON.parse(fs.readFileSync(path.join(E,'correcao-vinculos-mk.json'))),results=[],failures=[];
for(const [id,patches]of Object.entries(proof.packs))for(const [name,patch]of Object.entries(patches)){
 const m=D[id].moves[name];if(!m)continue;
 const offset=(parseInt(patch.basicStrikeEvidence.bitAddress,16)-0xff800000)/8,native=rom.readUInt16LE(offset+10),expected=(native>>8)/166*100,chip=(native&255)/166*100;
 for(const victim of ['scorpion','ryu'])for(const side of [-1,1])for(const guarded of [false,true]){
  try{assert(Math.abs(m.damage-expected)<1e-8);assert(Math.abs(m.nativeChip-chip)<1e-8);const g=new w.FightArena(B,[id,victim],w.FIGHT_DATA,{mode:'training'});g.phase='fight';const[p,q]=g.players;p.x=550;q.x=550+60*side;p.facing=side;q.facing=-side;
   if(guarded)q.input=D[victim].guard==='back'?{x:side,down:m.level==='low'}:{block:true,down:m.level==='low'};
   assert(g.hit(p,q,m,name),'contact rejected');assert(Math.abs((100-q.health)-(guarded?chip:expected))<1e-7,'damage differs from ROM');results.push({id,move:name,victim,side,guarded,damage:100-q.health,source:patch.basicStrikeEvidence.bitAddress});
  }catch(e){failures.push({id,name,victim,side,guarded,error:e.message});}
 }
}
fs.writeFileSync(path.join(E,'vinculos-testes.json'),JSON.stringify({scope:'Independent binary ROM reads, actual combat damage application; does not validate complete normal timing.',passed:results.length,failures,results},null,2));console.log('BASIC STRIKE BINDINGS PASS',results.length,'FAIL',failures.length);if(failures.length){console.log(failures.slice(0,5));process.exitCode=1;}

const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),w=require('./carregar-modelo-testes.cjs')(),rom=fs.readFileSync('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/entradas/ssf2tu-68k-data-be.bin'),E=path.join(__dirname,'evidencias/basicos-43-20261206'),api=w.NativeSfBasicDamage,data=api.data,failures=[];let arithmetic=0,contacts=0;
const signed=n=>n>127?n-256:n;
function original(desc,health,targetHealth,profile,defense,roll){const address=parseInt(desc.address,16),klass=rom[address+4]&63,group=rom[address+(health<60?10:9)],random=signed(rom[0xe7996+group*32+roll]);let result=Math.max(1,rom[0x24e614+klass*32+profile]+random);result=Math.max(1,result-Math.floor(result*defense/32));if(targetHealth<31)result=Math.max(1,result-Math.floor(result*signed(rom[0xe7d96+targetHealth])/32));return result;}
for(const[id,moves]of Object.entries(data.characters))for(const[name,originalTimeline]of Object.entries(moves)){
const timeline=w.FIGHT_DATA.characters[id].moves[name].nativeSFBasicDamage||originalTimeline;
try{const descriptors=[...new Map(timeline.filter(Boolean).map(d=>[d.address,d])).values()],profile=data.defenses[id].profile;
for(const descriptor of descriptors)for(const ownHealth of [144,59])for(const targetHealth of [144,30,1])for(const target of [id,'ryu'])for(let roll=0;roll<32;roll++){
 const defense=data.defenses[target].values[data.defenses[target].profile],expected=original(descriptor,ownHealth,targetHealth,profile,defense,roll),actual=api.calculate(data.tables,descriptor,ownHealth,targetHealth,profile,defense,roll);assert.equal(actual,expected,id+'/'+name+' arithmetic');arithmetic++;
}
const first=timeline.findIndex(Boolean),descriptor=timeline[first];assert(first>=0);
for(const victim of [id,'scorpion'])for(const side of [-1,1])for(const low of [false,true]){
 const g=new w.FightArena(w.ARENA_ASSETS.characters,[id,victim],w.FIGHT_DATA,{mode:'training'});g.phase='fight';const[p,q]=g.players,m=g.definition(p).moves[name];p.x=550;q.x=550+side*60;p.facing=side;q.facing=-side;p.health=low?40:100;q.health=low?15:100;
 p.action={name,time:(first+.05)/m.sampleRate,wallTime:0,hit:new Set(),initialFacing:side,startedAt:0,connected:false};const before=q.health,seed=api.nextRandom(0xace1),target=data.defenses[victim]||data.defenses.ryu,expected=original(descriptor,Math.round(p.health*1.44),Math.round(q.health*1.44),profile,target.values[target.profile],seed&31)/144*100;
 assert(g.hit(p,q,m,name));assert(Math.abs((before-q.health)-Math.min(before,expected))<1e-7,id+'/'+name+' applied damage');assert.equal(g.snapshot().sfDamageRandomState,seed);contacts++;
}
}catch(e){failures.push({id,name,error:e.message});}}
fs.writeFileSync(path.join(E,'dano-sf-testes.json'),JSON.stringify({arithmetic,contacts,failures,scope:'Original ROM byte tables, all 32 random values, both health branches and low-health reduction; real combat application across MK/SF, both facings, snapshot RNG.'},null,2));console.log('SF DAMAGE arithmetic',arithmetic,'contacts',contacts,'FAIL',failures.length);if(failures.length){console.log(failures.slice(0,5));process.exitCode=1;}

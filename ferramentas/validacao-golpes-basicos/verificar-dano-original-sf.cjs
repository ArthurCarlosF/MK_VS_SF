const fs=require('node:fs'),path=require('node:path'),calc=require('./dano-nativo-sf.cjs').calculate,E=path.join(__dirname,'evidencias/basicos-43-20261206'),data=JSON.parse(fs.readFileSync(path.join(E,'dano-sf-extraido.json'))),root=path.join(__dirname,'basicos-sf-nativos-20261206'),rows=[],rom=fs.readFileSync('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/entradas/ssf2tu-68k-data-be.bin');
for(const folder of fs.readdirSync(root)){
const manifestFile=path.join(root,folder,'manifesto.json');if(!fs.existsSync(manifestFile))continue;const manifest=JSON.parse(fs.readFileSync(manifestFile)),id=folder==='sf-0'?'ryu':folder,defense=data.defenses[id];
for(const [name,meta]of Object.entries(manifest.cases)){const trace=JSON.parse(fs.readFileSync(path.join(root,folder,meta.file)));
for(let i=0;i<trace.samples.length;i++){const r=trace.samples[i],loss=r.actorBefore[1].logicalHealth-r.actors[1].logicalHealth;if(loss<=0)continue;
// Independently captured crouching hold, visually confirmed in the original:
// it is a pair choreography with staged damage, not an attack-rectangle hit.
if(id==='sf-10'&&['0x144158','0x144170'].includes(r.actorBefore[0].pose)&&r.actorBefore[1].pose==='0x144c9c'){rows.push({id,case:name,sample:i,observed:loss,category:'native-crouch-hold',pass:false,pending:true,reason:'Distinct conditional crouching hold captured completely in basicos-sf-agarramento-20261206; implementation/binding pending. Not certified by the strike damage evaluator.'});continue;}
const descriptors=new Map();for(const sample of trace.samples.slice(Math.max(0,i-2),i+2))for(const actor of [sample.actorBefore[0],sample.actors[0]])for(const b of actor.boxes)if(b.kind==='attack'){
const bytes=rom.subarray(parseInt(b.address,16),parseInt(b.address,16)+16);descriptors.set(b.address,{address:b.address,class:bytes[4]&63,rngHigh:bytes[9],rngLow:bytes[10]});}
const allowed=new Set();for(const desc of descriptors.values())if(desc.class<32)for(let roll=0;roll<32;roll++)allowed.add(calc(data.tables,desc,{attackerHealth:r.actorBefore[0].logicalHealth,victimHealth:r.actorBefore[1].logicalHealth,attackerProfile:16,defense:defense.values[16],roll}));
rows.push({id,case:name,sample:i,observed:loss,allowed:[...allowed].sort((a,b)=>a-b),descriptors:[...descriptors.keys()],pass:allowed.has(loss),pending:descriptors.size===0});
}}
}
fs.writeFileSync(path.join(E,'dano-sf-original-comparacao.json'),JSON.stringify({scope:'Fresh original contact damage checked against independently decoded native damage tables, all 32 possible original random values. Missing descriptors and unimplemented conditional grabs remain explicit.',rows},null,2));console.log('NATIVE SF STRIKE DAMAGE',rows.filter(r=>r.pass).length+'/'+rows.filter(r=>r.category!=='native-crouch-hold').length,'pending hold contacts',rows.filter(r=>r.category==='native-crouch-hold').length);console.log(rows.filter(r=>!r.pass).slice(0,4));

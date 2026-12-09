"""Read-only SSF2T normal damage tables and source descriptor timelines."""
from pathlib import Path
import json,struct,hashlib
W=Path(__file__).resolve().parent;P=Path('D:/Projetos/Mortal Kombat vs Street Fighter');E=W/'evidencias/basicos-43-20261206';rom=(P/'engenharia-reversa/entradas/ssf2tu-68k-data-be.bin').read_bytes();snapshot=json.loads((E/'sf-antes.json').read_text());packs={};gaps=[];defenses={}
signed=lambda v:v-256 if v>=128 else v
def descriptor(box):
 a=int(box['address'],16);return {'address':box['address'],'class':rom[a+4]&63,'rngHigh':rom[a+9],'rngLow':rom[a+10],'raw':rom[a:a+16].hex()}
for id,source in snapshot.items():
 native='sf-0' if id=='ryu' else id;fresh=W/'basicos-sf-nativos-20261206'/native/'idle.json';initial=json.loads(fresh.read_text())['initial'][0];raw=bytes.fromhex(initial['runtime']);table=struct.unpack_from('>I',raw,0x38)[0];profile=struct.unpack_from('>H',raw,0x58)[0];assert 0<table<len(rom)-32 and profile<32
 defenses[id]={'table':hex(table),'profile':profile,'values':[signed(v) for v in rom[table:table+32]]};pack={}
 for name,m in source['moves'].items():
  file=None;start=0;kept=None
  if id=='ryu' and m.get('timing',{}).get('source'):
   file=P/Path(m['timing']['source'].replace('\\','/'));kept=m['timing'].get('keptSourceSamples')
  elif id!='ryu':
   file=W/'combate-elenco-r2'/id/'provas'/name/'trace.json';start=6 if name.startswith('crouch') else 15 if name.startswith('air') else 0
  if file is None or not file.exists():gaps.append({'id':id,'move':name,'reason':'Source timeline missing','file':str(file)});continue
  data=json.loads(file.read_text('utf-8'));rows=data['samples'];length=len(m.get('attackTimeline',[]));timeline=[]
  for i in range(length):
   sample=(kept[i] if kept and i<len(kept) else i)+start
   if sample>=len(rows):timeline.append(None);continue
   r=rows[sample];actor=r['after']['players'][0] if 'after' in r else r['actorBefore'][0]
   attack=next((b for b in actor['boxes'] if b['kind']=='attack'),None);timeline.append(descriptor(attack) if attack else None)
  active=[i for i,boxes in enumerate(m.get('attackTimeline',[])) if boxes]
  missing=[i for i in active if i>=len(timeline) or not timeline[i]]
  unsupported=[v for v in timeline if v and v['class']>=32]
  if missing or unsupported:gaps.append({'id':id,'move':name,'reason':'Unresolved native descriptor','samples':missing,'lifeDependentClasses':sorted({v['class'] for v in unsupported})});continue
  pack[name]={'timeline':timeline,'source':str(file),'sourceSha256':hashlib.sha256(file.read_bytes()).hexdigest()}
 packs[id]=pack
classes=32;tables={'normal':[list(rom[0x24e834+i*32:0x24e834+(i+1)*32]) for i in range(classes)],'alternate':[list(rom[0x24e614+i*32:0x24e614+(i+1)*32]) for i in range(classes)],'random':[[signed(v) for v in rom[0xe7996+i*32:0xe7996+(i+1)*32]] for i in range(32)],'lowHealth':[signed(v) for v in rom[0xe7d96:0xe7d96+32]]}
report={'romSha256':hashlib.sha256(rom).hexdigest(),'nativeRoutines':{'base':'0x0bed38','randomAndDefense':'0x0bee40','lowHealth':'0x0bee80','rng':'0x002e96'},'nativeHealth':144,'tables':tables,'defenses':defenses,'characters':packs,'gaps':gaps,'runtimeEnabled':False}
(E/'dano-sf-extraido.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps({'fighters':len(packs),'moves':sum(len(p) for p in packs.values()),'gaps':gaps},ensure_ascii=False))

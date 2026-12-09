"""Preserve native SF hurt boxes per displayed passive pose, including jumps."""
from pathlib import Path
import json,collections,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';packs={};audit={}
for folder in (W/'basicos-sf-nativos-20261206').iterdir():
 m=json.loads((folder/'manifesto.json').read_text());id='ryu' if folder.name=='sf-0' else folder.name;seen={};sources=[]
 for entry in m['cases'].values():
  file=folder/entry['file'];t=json.loads(file.read_text());sources.append({'file':str(file.relative_to(W)),'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
  for r in t['samples']:
   for a in r['actorBefore']:
    if a['state'][1] not in [0,2,4,8]:continue
    facing=a['facing'];boxes=[{'x':(-(b['x']+b['w']))*1.25,'y':b['y']*1.25,'w':b['w']*1.25,'h':b['h']*1.25} for b in a['boxes'] if b['kind']=='hurt']
    if not boxes:continue
    seen.setdefault(a['pose'],collections.Counter())[json.dumps(boxes,separators=(',',':'))]+=1
 packs[id]={pose:json.loads(count.most_common(1)[0][0]) for pose,count in seen.items()};audit[id]={'poses':len(seen),'sources':sources}
js="""/* Native passive SF hurt geometry; offensive move geometry stays independent. */
(function(s){const packs=PACKS,Base=s.FightArena;s.FightArena=class NativePassiveSfContactArena extends Base{
 hurtBoxes(p){if(!p.action&&!p.reaction&&!this.grapples.some(g=>g.target===p.index)){const pose=this.clip(p,p.state).frames[p.frame]?.native_pose_pointer,boxes=packs[p.id]?.[pose];if(boxes)return boxes.map(b=>s.FightCollision.box(p,b));}return super.hurtBoxes(p);}
};s.NATIVE_PASSIVE_SF_CONTACT={characters:Object.keys(packs),completeFidelityValidated:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACKS',json.dumps(packs,separators=(',',':')))
(W/'arena/basicos-contato-passivo-sf.js').write_text(js,encoding='utf-8');(E/'contato-passivo-sf.json').write_text(json.dumps(audit,indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;text=p.read_text('utf-8')
 if rel.endswith('.cjs'):text=text.replace("'basicos-zangief-abaixado']","'basicos-zangief-abaixado','basicos-contato-passivo-sf']")
 elif 'src="basicos-contato-passivo-sf.js' not in text:text=text.replace('<script src="sf-special-help.js','<script src="basicos-contato-passivo-sf.js?v=basicos-20261206-1"></script><script src="sf-special-help.js')
 p.write_text(text,encoding='utf-8')
print('Native passive hurt geometry:',sum(map(len,packs.values())),'poses for',len(packs),'fighters')

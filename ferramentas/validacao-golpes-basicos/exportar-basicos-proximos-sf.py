"""Repair close/far bindings, using native hit poses instead of raised dummy selection."""
from pathlib import Path
import json,copy,shutil,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';state=json.loads((E/'sf-estado.json').read_text());rom=Path('D:/Projetos/Mortal Kombat vs Street Fighter/engenharia-reversa/entradas/ssf2tu-68k-data-be.bin').read_bytes();packs={};audit=[]
buttons={'punch':'lp','punch2':'mp','punch3':'hp','kick':'lk','kick2':'mk','kick3':'hk'}
def rects(actor,kind):
 return [{'x':(-(b['x']+b['w']))*1.25,'y':b['y']*1.25,'w':b['w']*1.25,'h':b['h']*1.25} for b in actor['boxes'] if b['kind']==kind]
for id,s in state.items():
 if id=='ryu':continue # Ryu has separately calibrated controller aliases; evaluate its dispatched moves.
 native='sf-0' if id=='ryu' else id;folder=W/'basicos-sf-nativos-20261206'/native;manifest=json.loads((folder/'manifesto.json').read_text());pack={'assets':{},'clips':{},'moves':{},'ranges':{}};oldroot=W/'combate-elenco-r2'/native;oldmanifest=json.loads((oldroot/'manifesto.json').read_text());fps=manifest['fps']
 for button,label in buttons.items():
  c=s['definition']['normalControls'][button]['standing'];m=s['definition']['moves'][c['near']];nearposes={f.get('native_pose_pointer') for f in s['bank']['clips'][m['clip']]['frames']};farposes={f.get('native_pose_pointer') for f in s['bank']['clips'][s['definition']['moves'][c['far']]['clip']]['frames']};t=json.loads((folder/manifest['cases']['stand_near_hit_'+label]['file']).read_text());nativeposes={r['actorBefore'][0]['pose'] for r in t['samples'] if any(b['kind']=='attack' for b in r['actorBefore'][0]['boxes'])};gap=abs(t['initial'][1]['x']-t['initial'][0]['x'])*1.25
  if nativeposes and not nativeposes&nearposes:
   captured=W/'basicos-proximos-nativos-20261206-r2'/native
   nativeManifest=json.loads((captured/'manifesto.json').read_text());tracefile=captured/'provas'/('stand_near_hit_'+label)/'trace.json';old=json.loads(tracefile.read_text());rows=old['samples'];started=False;kept=[]
   for r in rows:
    a=r['actorBefore'][0]
    if a['state'][1]==10:started=True
    elif started:break
    if bytes.fromhex(a['runtime'])[0x47]:continue
    kept.append(r)
   assert started and kept,(id,label)
   frames=[];attack=[];hurt=[];damage=[];dest=W/'arena/assets/basicos-proximos-sf-20261206'/id;dest.mkdir(parents=True,exist_ok=True)
   for r in kept:
    actor=r['actorBefore'][0];v=next((v for rr in rows for v in [rr.get('owner')] if v and v['pose']==actor['pose']),r['owner']);key='close-'+v['asset'];a=copy.deepcopy(nativeManifest['assets'][v['asset']]);src=captured/a['file'];target=dest/(key+'.png');shutil.copy2(src,target);a['file']=f'assets/basicos-proximos-sf-20261206/{id}/{target.name}';pack['assets'][key]=a;frames.append({'asset':key,'x':-v['anchor'][0],'y':-v['anchor'][1],'sourceFacing':v['sourceFacing'],'native_pose_pointer':actor['pose']})
    actor=r['actorBefore'][0];attack.append(rects(actor,'attack'));hurt.append(rects(actor,'hurt'));box=next((b for b in actor['boxes'] if b['kind']=='attack'),None)
    if box:
     addr=int(box['address'],16);damage.append({'class':rom[addr+4]&63,'rngHigh':rom[addr+9],'rngLow':rom[addr+10],'address':hex(addr)})
    else:damage.append(None)
   active=[i for i,a in enumerate(attack) if a];assert active
   name=c['near'];clip='measuredClose_'+name;pack['clips'][clip]={'loop':False,'sampleAligned':True,'frames':frames};pack['moves'][name]={'clip':clip,'startup':active[0]/fps,'active':(active[-1]+1-active[0])/fps,'recovery':(len(kept)-active[-1]-1)/fps,'attackTimeline':attack,'calibration':{'sampleRate':fps,'hurtTimeline':hurt},'nativeSFBasicDamage':damage,'sampleRate':fps,'closeBindingEvidence':{'file':str(tracefile.relative_to(W)),'sha256':hashlib.sha256(tracefile.read_bytes()).hexdigest(),'keptSourceSamples':[r['sample'] for r in kept],'reason':'The raised near-whiff dummy selected a far variant; use the true grounded close variant with native hitstop removed.'}}
   nearposes=nativeposes;pack['ranges'][button]=max(c['nearRange'],gap)
   audit.append({'id':id,'button':button,'move':name,'frames':len(frames),'firstActive':active[0]})
  # Extend only to independently witnessed close selection distances. Do not
  # infer an exact unobserved switch boundary from a single mid-range sample.
  mid=json.loads((folder/manifest['cases']['stand_mid_hit_'+label]['file']).read_text());midposes={r['actorBefore'][0]['pose'] for r in mid['samples'][:25] if any(b['kind']=='attack' for b in r['actorBefore'][0]['boxes'])}
  if midposes&nearposes and not midposes&farposes:
   pack['ranges'][button]=max(pack['ranges'].get(button,c['nearRange']),abs(mid['initial'][1]['x']-mid['initial'][0]['x'])*1.25)
 if pack['moves'] or pack['ranges']:packs[id]=pack
js="""/* Character-owned close variants and independently observed near distances. */
(function(s){const packs=PACKS;for(const[id,p]of Object.entries(packs)){const b=s.ARENA_ASSETS.characters[id],d=s.FIGHT_DATA.characters[id];Object.assign(b.assets,p.assets);Object.assign(b.clips,p.clips);for(const[name,patch]of Object.entries(p.moves)){Object.assign(d.moves[name],patch);delete d.moves[name].activeRanges;}for(const[button,range]of Object.entries(p.ranges))d.normalControls[button].standing.nearRange=range;}s.NATIVE_SF_CLOSE_BASIC_STATUS={correctedMoves:AUDIT,completeFidelityValidated:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACKS',json.dumps(packs,separators=(',',':'))).replace('AUDIT',json.dumps(audit,separators=(',',':')))
(W/'arena/basicos-proximos-sf.js').write_text(js,encoding='utf-8');(E/'proximos-sf.json').write_text(json.dumps({'moves':audit,'ranges':{id:p['ranges'] for id,p in packs.items()}},indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;text=p.read_text('utf-8')
 if rel.endswith('.cjs'):text=text.replace("'basicos-contato-passivo-sf']","'basicos-contato-passivo-sf','basicos-proximos-sf']")
 elif 'src="basicos-proximos-sf.js' not in text:text=text.replace('<script src="sf-special-help.js','<script src="basicos-proximos-sf.js?v=basicos-20261206-1"></script><script src="sf-special-help.js')
 p.write_text(text,encoding='utf-8')
print('Corrected',len(audit),'native close variants;',len(packs),'fighters with observed range bindings')

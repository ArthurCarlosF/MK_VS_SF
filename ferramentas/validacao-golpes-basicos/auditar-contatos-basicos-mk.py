from pathlib import Path
import json
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206'
inventory={r['id']:r for r in json.loads((E/'inventario.json').read_text())['rows']}
rows=[]
for ident,bank in inventory.items():
 if bank['universe']!='mk' or ident in ['motaro','shao-kahn','noob-saibot']:continue
 native='mk-18' if ident=='scorpion' else ident
 folders=[W/name/native for name in ['basicos-nativos-frescos-20261206','combate-mk-elenco-r3','combate-mk-elenco-r1','combate-mk-elenco-rapido']]
 folder=next((f for f in folders if (f/'manifesto.json').exists()),None)
 if not folder:rows.append({'id':ident,'pending':'no fresh complete native basic witness pack'});continue
 manifest=json.loads((folder/'manifesto.json').read_text('utf-8'));cases=manifest['cases'];fps=manifest['fps']
 for move in bank['moves']:
  for binding in move['bindings']:
   button=binding['button'];label={'punch':'lp','punch2':'hp','kick':'hk','kick2':'lk'}[button]
   prefix={'standingFar':'stand_reach','standingNear':'stand_close','crouch':'crouch_close','airVertical':'air_vertical_close','airDirectional':'air_directional_far','back':'stand_back'}[binding['variant']];case=prefix+'_'+label
   if case not in cases:rows.append({'id':ident,'move':move['name'],'binding':binding,'pending':'missing native case '+case});continue
   file=folder/cases[case]['file'];trace=json.loads(file.read_text('utf-8'));samples=trace['samples'];contacts=[i for i,r in enumerate(samples) if r['actorsBefore'][1]['health']>r['actors'][1]['health']]
   if not contacts:rows.append({'id':ident,'move':move['name'],'binding':binding,'case':case,'pending':'no direct native contact at tested distance','file':str(file.relative_to(W))});continue
   if any(samples[i]['actorsBefore'][0]['actionCode']==0x504 for i in contacts):continue
   edge=6 if prefix.startswith('crouch') else 15 if prefix.startswith('air') else 0
   first=contacts[0];damage=samples[first]['actorsBefore'][1]['health']-samples[first]['actors'][1]['health'];initial=trace['initial'][0]
   end=next((i for i in range(first+1,len(samples)) if samples[i]['actors'][0]['actionCode']==initial['actionCode']),None)
   rows.append({'id':ident,'move':move['name'],'binding':binding,'case':case,'file':str(file.relative_to(W)),'nativeFirstContactAfterEdge':first-edge,'implementedStartupFrames':move['startupFrames'],'startupDifference':None if move['startupFrames'] is None else move['startupFrames']-(first-edge),'nativeDamage':damage,'implementedDamageNativeUnits':move['damage']*166/100,'damageDifference':move['damage']*166/100-damage,'nativeReturnAfterEdge':None if end is None else end-edge,'implementedTotalFrames':move['startupFrames']+move['activeFrames']+move['recoveryFrames'],'contactCount':len(contacts),'note':'Observed first contact is not proof of every active frame; blocks, reactions, geometry and variant dispatch require separate comparison.'})
(E/'comparacao-contatos-mk.json').write_text(json.dumps({'rows':rows,'validationComplete':False},ensure_ascii=False,indent=2),encoding='utf-8')
measured=[r for r in rows if 'nativeDamage' in r];print(json.dumps({'charactersWithDirectContacts':len({r['id'] for r in measured}),'measuredBindings':len(measured),'pendingBindings':sum('pending' in r for r in rows),'damageDifferences':sum(abs(r['damageDifference'])>1e-6 for r in measured),'firstContactDifferences':sum(abs(r['startupDifference'])>1 for r in measured)},ensure_ascii=False))

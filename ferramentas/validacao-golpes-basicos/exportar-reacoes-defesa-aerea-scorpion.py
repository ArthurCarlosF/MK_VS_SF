"""Use original airborne-block captures instead of generic exponential push."""
from pathlib import Path
import json,copy,struct,hashlib
W=Path(__file__).resolve().parent;E=W/'evidencias/validacao-rigorosa-basicos-20261209';model=json.loads((E/'modelo-antes-hit-familias.json').read_text('utf-8'));bank=model['characters']['scorpion']['bank'];profiles={};clips={};moves={};proof=[]
mapping={f.get('native_pose_pointer'):f for c in bank['clips'].values() for f in c['frames'] if f and f.get('native_pose_pointer')};template=model['profiles']['scorpion_contact_lp_high']
for case,names in [('airVertical_lp_late__block',['airPunch','normal_airVertical_hp']),('airVertical_hk_late__block',['airKick','normal_airVertical_lk']),('airForward_lp_late__block',['normal_airForward_lp','normal_airForward_hp']),('airForward_hk_late__block',['normal_airForward_lk','normal_airForward_hk'])]:
 file=Path('D:/Projetos/Mortal Kombat vs Street Fighter/comparacao/passo-5/ar-guarda-01/original/umk3/rep-1')/case/'trace.json';t=json.loads(file.read_text('utf-8'));hit=next(i for i,r in enumerate(t['samples']) if r['after']['players'][1]['health']<r['before']['players'][1]['health']);rows=t['samples'][hit:hit+22];assert len(rows)==22
 name='nativeAirBlock_'+case;frames=[];samples=[];origin=rows[0]['after']['players'][1];direction=1 if origin['x']>=rows[0]['after']['players'][0]['x'] else -1
 for i,row in enumerate(rows):
  a=row['after']['players'][1];assert a['pose'] in mapping,a['pose'];frames.append(copy.deepcopy(mapping[a['pose']]));sample=copy.deepcopy(template['samples'][i]);sample.update({'x':(a['x']-origin['x'])*direction,'y':0,'ownerX':0,'facing':a['facing']*direction,'frame':i});samples.append(sample)
 clips[name]={'frames':frames,'loop':False,'sampleAligned':True};p=copy.deepcopy(template);p.update({'id':name,'clip':name,'sourceCase':case,'samples':samples,'damageObserved':t['samples'][hit]['before']['players'][1]['health']-origin['health'],'source':str(file),'sourceSha256':hashlib.sha256(file.read_bytes()).hexdigest(),'evidence':'Native airborne block trajectory and guard poses; same shared block routine/control timing as established 22-sample ground block reference.'});profiles[name]=p
 for move in names:moves[move]={'block':name,'blockLow':name}
 proof.append({'sourceCase':case,'moves':names,'sourceSha256':p['sourceSha256'],'samples':22,'nativePush':samples[-1]['x']})
js="""/* Original air-normal block reaction, keeping attacker flight independent. */
(function(s){const p=PACK,b=s.ARENA_ASSETS.characters.scorpion;Object.assign(b.clips,p.clips);Object.assign(s.FIGHT_DATA.reactions,p.profiles);for(const[name,refs]of Object.entries(p.moves))Object.assign(s.FIGHT_DATA.characters.scorpion.moves[name].reactionProfiles,refs);s.NATIVE_AIR_BLOCK_REACTION_STATUS={sources:PROOF,fullFidelityValidated:false};
})(typeof window==='undefined'?globalThis:window);
""".replace('PACK',json.dumps({'profiles':profiles,'clips':clips,'moves':moves},separators=(',',':'))).replace('PROOF',json.dumps(proof,separators=(',',':')))
(W/'arena/basicos-defesa-aerea-scorpion.js').write_text(js,encoding='utf-8');(E/'defesa-aerea-exportada.json').write_text(json.dumps(proof,indent=2))
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;s=p.read_text('utf-8')
 if rel.endswith('.cjs'):s=s.replace("'basicos-janelas-scorpion','basicos-reacoes-familias-mk']","'basicos-janelas-scorpion','basicos-defesa-aerea-scorpion','basicos-reacoes-familias-mk']")
 elif 'src="basicos-defesa-aerea-scorpion.js' not in s:s=s.replace('<script src="basicos-reacoes-familias-mk.js','<script src="basicos-defesa-aerea-scorpion.js?v=air-block-1"></script><script src="basicos-reacoes-familias-mk.js')
 p.write_text(s,encoding='utf-8')
print('Measured airborne block reactions:',len(proof),'profiles,',len(moves),'basic moves')

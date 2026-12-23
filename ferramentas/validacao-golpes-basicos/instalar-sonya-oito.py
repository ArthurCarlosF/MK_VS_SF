from pathlib import Path
import json,hashlib,shutil,datetime
W=Path(__file__).resolve().parent;P=Path('D:/Projetos/Mortal Kombat vs Street Fighter');E=W/'evidencias/validacao-rigorosa-basicos-20261209';B=W/'evidencias/basicos-43-20261206';I=P/'expansao'
r3=json.loads((E/'validacao-scorpion-r3-20261120-reacoes-mk-sonya-final.json').read_text('utf-8'))['results'];assert sum(bool(r.get('pass')) for r in r3)==228 and not any(r.get('contact') and not r.get('pass') for r in r3)
fresh=json.loads((E/'validacao-sonya-oito-20261222-reacoes-mk-independente-corrigida.json').read_text('utf-8'))['results'];assert len(fresh)==32 and all(r.get('pass') for r in fresh)
heldout=[r for r in fresh if r['case']!='airVertical-standing-kick-d18'];assert len(heldout)==30 and all(r['pass'] for r in heldout)
functional=json.loads((E/'funcional-sonya-oito.json').read_text('utf-8'));assert functional['passed']==2732 and not functional['failures']
mirror=json.loads((B/'comparacao-inputs-mk.json').read_text('utf-8'));assert len(mirror['rows'])==1495 and all(r['pass'] for r in mirror['rows'])
for name,expected in [('sonya-oito-contatos-r2.log','560 / 560'),('sonya-oito-contatos-r3.log','400 / 400'),('sonya-oito-janelas.log','568/568'),('sonya-oito-limite-modelo.log','66 probes')]:assert expected in (W/'evidencias'/name).read_text('utf-8'),name
ui=json.loads((B/'interface-sonya-oito.json').read_text('utf-8'));assert ui['status']=='PASS' and len(ui['results'])==2
plan=P/'Novo plano do projeto.txt';before=hashlib.sha256(plan.read_bytes()).hexdigest();backup=P/'backups'/('sonya-oito-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));manifest=json.loads((B/'instalacao-basicos.json').read_text('utf-8'));index={r['file']:r for r in manifest['files']};records=[]
for rel in ['arena/basicos-contato-sonya.js','arena/index.html','rede/server.cjs']:
 src=W/rel;dst=I/rel;sha=hashlib.sha256(src.read_bytes()).hexdigest();old=hashlib.sha256(dst.read_bytes()).hexdigest() if dst.exists() else None
 if old!=sha:
  if dst.exists():b=backup/rel;b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,b)
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert hashlib.sha256(dst.read_bytes()).hexdigest()==sha
 record={'file':rel,'sha256':sha,'previousSha256':old,'backup':str(backup/rel) if old and old!=sha else None};records.append(record);index[rel]=record
assert hashlib.sha256(plan.read_bytes()).hexdigest()==before
result={'installedAt':datetime.datetime.now().astimezone().isoformat(),'backup':str(backup),'files':records,'mainPlanChanged':False,'mainPlanSha256':before,'nativeR3Passed':228,'nativeR3Failed':0,'nativeR3NoContact':28,'newNativeReplayCasesPassed':32,'newNativeHeldOutCasesPassed':30,'nativeBoundaryChecks':66,'fullCharacterValidationComplete':False}
(E/'instalacao-sonya-oito.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');manifest.update({'files':list(index.values()),'installedAt':result['installedAt'],'backup':str(backup),'mainPlanSha256':before});(B/'instalacao-basicos.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('Installed Sonya correction; R3 228/228; checklist unchanged. Backup:',backup)

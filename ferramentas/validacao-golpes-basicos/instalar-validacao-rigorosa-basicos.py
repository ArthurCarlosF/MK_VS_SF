from pathlib import Path
import json,hashlib,shutil,datetime
W=Path(__file__).resolve().parent;P=Path('D:/Projetos/Mortal Kombat vs Street Fighter');E=W/'evidencias/validacao-rigorosa-basicos-20261209';B=W/'evidencias/basicos-43-20261206';I=P/'expansao'
windows=json.loads((E/'scorpion-janelas.json').read_text('utf-8'));assert len(windows['rows'])==568 and all(r['pass'] for r in windows['rows'])
approved=json.loads((E/'reacoes-visuais-aprovadas.json').read_text('utf-8'));assert len(approved['keys'])==4 and len(approved['comparisons'])==8
for name,expected in [('rigorosa-r2-final.log','560 / 560'),('rigorosa-r3-final.log','400 / 400')]:assert expected in (W/'evidencias'/name).read_text('utf-8'),name
native=json.loads((B/'comparacao-inputs-mk.json').read_text('utf-8'));assert len(native['rows'])==1495 and all(r['pass'] for r in native['rows'])
plan=P/'Novo plano do projeto.txt';planHash=hashlib.sha256(plan.read_bytes()).hexdigest();backup=P/'backups'/('validacao-rigorosa-basicos-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
files=['arena/basicos-reacoes-visuais-mk.js','arena/basicos-janelas-scorpion.js','arena/index.html','rede/server.cjs']+['arena/'+name for name in json.loads((E/'recursos-ativos-reacoes.json').read_text('utf-8'))];records=[]
base=json.loads((B/'instalacao-basicos.json').read_text('utf-8'));index={r['file']:r for r in base['files']}
for name in files:
 src=W/name;dst=I/name;data=src.read_bytes();sha=hashlib.sha256(data).hexdigest();old=hashlib.sha256(dst.read_bytes()).hexdigest() if dst.exists() else None
 if old==sha:continue
 if dst.exists():target=backup/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,target)
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert hashlib.sha256(dst.read_bytes()).hexdigest()==sha
 row={'file':name,'sha256':sha,'previousSha256':old,'backup':str(backup/name) if old else None};records.append(row);index[name]=row
assert hashlib.sha256(plan.read_bytes()).hexdigest()==planHash
result={'installedAt':datetime.datetime.now().astimezone().isoformat(),'backup':str(backup),'files':records,'mainPlanChanged':False,'mainPlanSha256':planHash,'approvedVisualBindings':4,'nativeWindowWitnesses':568,'fullCharacterValidationComplete':False};(E/'instalacao.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
base.update({'installedAt':result['installedAt'],'backup':str(backup),'files':list(index.values()),'mainPlanChanged':False,'mainPlanSha256':planHash});(B/'instalacao-basicos.json').write_text(json.dumps(base,ensure_ascii=False,indent=2),encoding='utf-8')
print('Installed',len(records),'reviewed files; original checklist preserved; backup',backup)

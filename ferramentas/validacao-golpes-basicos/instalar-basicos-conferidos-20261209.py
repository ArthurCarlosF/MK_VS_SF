"""Install reviewed basic-attack changes with per-file backup and hashes."""
from pathlib import Path
import json,hashlib,shutil,datetime
W=Path(__file__).resolve().parent;P=Path('D:/Projetos/Mortal Kombat vs Street Fighter');I=P/'expansao';E=W/'evidencias/basicos-43-20261206';stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');backup=P/'backups'/('golpes-basicos-'+stamp)
read=lambda name:json.loads((E/name).read_text('utf-8'))
assert read('funcional-43-aprovado.json')['passed']==63581
for name in ['dano-sf-testes.json','zangief-agarramento-testes.json','chefes-basicos-testes.json','recuperacao-sem-contato-testes.json','vinculos-testes.json']:
 r=read(name);assert not r['failures'],name
assert all(r['pass'] for r in read('comparacao-inputs-mk.json')['rows'])
sf=read('comparacao-inputs-sf.json');assert len(sf['results'])==1360 and all(r['pass'] for r in sf['results'])
plan=P/'Novo plano do projeto.txt';planHash=hashlib.sha256(plan.read_bytes()).hexdigest()
files=[p.relative_to(W) for p in (W/'arena').glob('basicos*.js') if p.name!='basicos-chefes.js']+[Path('arena/scorpion-validacao.js'),Path('arena/index.html'),Path('rede/server.cjs')]
dirs=['basicos-medidos-20261206','basicos-zangief-20261206','basicos-proximos-sf-20261206','basicos-aereos-sf-20261207','basicos-noob-compartilhados-20261207','basicos-recuperacao-20261209']
for name in dirs:
 folder=W/'arena/assets'/name
 assert folder.is_dir(),name
 files.extend(p.relative_to(W) for p in folder.rglob('*') if p.is_file())
records=[]
for rel in files:
 src=W/rel;dst=I/rel;data=src.read_bytes();sha=hashlib.sha256(data).hexdigest();old=hashlib.sha256(dst.read_bytes()).hexdigest() if dst.exists() else None
 if sha==old:continue
 if dst.exists():b=backup/rel;b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,b)
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert hashlib.sha256(dst.read_bytes()).hexdigest()==sha
 records.append({'file':rel.as_posix(),'sha256':sha,'previousSha256':old,'backup':str(backup/rel) if old else None})
assert hashlib.sha256(plan.read_bytes()).hexdigest()==planHash
report={'installedAt':datetime.datetime.now().astimezone().isoformat(),'installation':str(I),'backup':str(backup),'mainPlanChanged':False,'mainPlanSha256':planHash,'completeOriginalFidelityValidated':False,'files':records}
(E/'instalacao-basicos.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('Installed',len(records),'changed files; backup:',backup,'; main checklist preserved')

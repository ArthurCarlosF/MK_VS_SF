from pathlib import Path
import json,hashlib,shutil,datetime
W=Path.cwd();P=Path('D:/Projetos/Mortal Kombat vs Street Fighter');E=W/'evidencias/validacao-rigorosa-basicos-20261209';B=W/'evidencias/basicos-43-20261206';I=P/'expansao'
assert len(json.loads((E/'regressoes-cobaias-corpos.json').read_text('utf-8')))==0
r=json.loads((E/'validacao-scorpion-r3-20261120-reacoes-mk-corpos-final.json').read_text('utf-8'))['results'];assert sum(bool(x.get('pass')) for x in r)==220
assert all(x['pass'] for x in json.loads((E/'scorpion-janelas.json').read_text('utf-8'))['rows'])
assert all(x['pass'] for x in json.loads((B/'comparacao-inputs-mk.json').read_text('utf-8'))['rows'])
f=json.loads((E/'funcional-cobaias-corpos.json').read_text('utf-8'));assert any(c['id']=='scorpion' and c['passed']==1430 for c in f['characters']) and not f['failures']
assert 'Scorpion matrix PASS 3384 FAIL 0' in (W/'evidencias/retorno-familias-contato-r2.log').read_text('utf-8')
u=json.loads((B/'interface-cobaias-corpos.json').read_text('utf-8'));assert u['status']=='PASS' and len(u['results'])==3
for name,expected in [('cobaias-corpos-original-r2.log','560 / 560'),('cobaias-corpos-original-r3.log','400 / 400')]:assert expected in (W/'evidencias'/name).read_text('utf-8'),name
plan=P/'Novo plano do projeto.txt';before=hashlib.sha256(plan.read_bytes()).hexdigest();backup=P/'backups'/('reacoes-basicos-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));files=['arena/index.html','rede/server.cjs']+['arena/'+x+'.js' for x in ['basicos-defesa-aerea-scorpion','basicos-uppercut-comum-scorpion','basicos-reacoes-familias-mk','basicos-retorno-contato-scorpion','basicos-reacoes-crouch-cobaias','basicos-corpos-contato-aereo-mk']]
for folder in ['scorpion-retorno-basicos','scorpion-uppercut-comum','reacoes-familias-mk','reacoes-crouch-cobaias']:
 files += [str(p.relative_to(W)).replace('\\','/') for p in (W/'arena/assets'/folder).rglob('*.png')]
base=json.loads((B/'instalacao-basicos.json').read_text('utf-8'));index={r['file']:r for r in base['files']};records=[]
for rel in files:
 src=W/rel;dst=I/rel;sha=hashlib.sha256(src.read_bytes()).hexdigest();old=hashlib.sha256(dst.read_bytes()).hexdigest() if dst.exists() else None
 if old!=sha:
  if dst.exists():b=backup/rel;b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,b)
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert hashlib.sha256(dst.read_bytes()).hexdigest()==sha
 row={'file':rel,'sha256':sha,'previousSha256':old,'backup':str(backup/rel) if old and old!=sha else None};records.append(row);index[rel]=row
assert hashlib.sha256(plan.read_bytes()).hexdigest()==before
result={'installedAt':datetime.datetime.now().astimezone().isoformat(),'backup':str(backup),'files':records,'mainPlanChanged':False,'mainPlanSha256':before,'approvedCases':220,'failingCases':8,'noContactCases':28,'fullCharacterValidationComplete':False,'quickUppercutBranchValidated':False};(E/'instalacao-cobaias-corpos.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');base.update({'files':list(index.values()),'installedAt':result['installedAt'],'backup':str(backup),'mainPlanSha256':before});(B/'instalacao-basicos.json').write_text(json.dumps(base,ensure_ascii=False,indent=2),encoding='utf-8')
print('Installed',len(files),'files. Checklist unchanged.',backup)

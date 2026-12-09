from pathlib import Path
import json
W=Path(__file__).resolve().parent;E=W/'evidencias/basicos-43-20261206';data=json.loads((E/'dano-sf-extraido.json').read_text());assert len(data['characters'])==17 and sum(map(len,data['characters'].values()))==510 and not data['gaps']
bundle={'tables':data['tables'],'defenses':data['defenses'],'romSha256':data['romSha256'],'routines':data['nativeRoutines'],'characters':{id:{name:[None if r is None else {'class':r['class'],'rngHigh':r['rngHigh'],'rngLow':r['rngLow'],'address':r['address']} for r in p['timeline']] for name,p in moves.items()} for id,moves in data['characters'].items()}}
(W/'arena/basicos-dano-sf-data.js').write_text('(function(s){s.NATIVE_SF_BASIC_DAMAGE='+json.dumps(bundle,separators=(',',':'))+';})(typeof window===\'undefined\'?globalThis:window);\n',encoding='utf-8')
for rel in ['rede/server.cjs','arena/index.html']:
 p=W/rel;s=p.read_text('utf-8')
 if rel.endswith('.cjs'):s=s.replace("'basicos-recuperacao-mk']","'basicos-recuperacao-mk','basicos-dano-sf-data','basicos-dano-sf']")
 elif 'src="basicos-dano-sf.js' not in s:s=s.replace('<script src="sf-special-help.js','<script src="basicos-dano-sf-data.js?v=basicos-20261206-1"></script><script src="basicos-dano-sf.js?v=basicos-20261206-1"></script><script src="sf-special-help.js')
 p.write_text(s,encoding='utf-8')
print('Exported native arithmetic tables and descriptors for 510 SF basic variants')

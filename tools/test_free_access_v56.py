import json,sys,gzip
from pathlib import Path
p=Path(sys.argv[1])
def read(n):return json.loads((p/n).read_bytes())
d=read('core-data-v56.json');assert d==json.loads(gzip.decompress((p/'core-data-v56.json.gz').read_bytes()))
a=read('api/v1/free-access.json');rows=a['results'];fresh=[r for r in rows if r['evidence_status']=='provider_published_not_runtime_tested']
assert a['site_version']=='10.5.56' and len(fresh)==49 and len(rows)==len({r['id'] for r in rows})
assert len(rows)>100 and all(r['observed']=='2027-01-01' and r['source'].startswith('https://') for r in fresh)
assert len(d['CATALOG'])==542 and len(d['LIVE_MARKET']['rows'])==692
assert len(d['NARRATION'])==447 and read('api/v1/seller-quotes.json')['count']==70
assert {r['mode'] for r in rows}=={'basic','metered','trial','unspecified','local','previous'}
assert next(r for r in fresh if r['id']=='deepseekchat')['mode']=='unspecified'
assert all(r['price_toman'] is None for r in rows if r['mode']=='previous')
assert all((p/'api/v1/records'/(r['id']+'.json')).exists() for r in fresh)
assert 'free-access' in (p/'rss.xml').read_text() and '/free-access.json' in read('api/v1/openapi.json')['paths']
assert 'free-access.html' in (p/'index.html').read_text() and 'free-access.html' in (p/'ai/index.html').read_text()
assert (p/'ai/free-access.html').read_text().count('<article data-id=')==len(rows)
assert (p/'ai/seller-quotes.html').read_text().count('data-quote=""')==70
print('PASS',len(rows),'free-access records,',len(fresh),'fresh, 542 catalog, 692 observations')

from pathlib import Path
import json,gzip,sys
p=Path(sys.argv[1])
def read(n):return json.loads((p/n).read_bytes())
core=read('core-data-v59.json')
assert core==json.loads(gzip.decompress((p/'core-data-v59.json.gz').read_bytes()))
assert len(core['CATALOG'])==695 and len(core['LIVE_MARKET']['rows'])==845
r=read('api/v1/rewards.json');assert r['count']==32 and r['site_version']=='10.5.59'
rows={x['id']:x for x in r['results']}
assert rows['reward59-muse-topup']['price_toman'] is None
assert rows['reward59-satu']['evidence']=='third_party'
assert rows['reward59-openai-adobe']['region']=='آمریکا'
assert rows['reward59-ario-30']['price_toman']==650000
assert read('api/v1/seller-quotes.json')['count']==191
assert read('api/v1/free-access.json')['count']==211
assert (p/'ai/rewards.html').read_text().count('<article data-mode=')==32
assert 'rewards.html' in (p/'ai/index.html').read_text()
assert 'rewards-2027-01-01' in (p/'rss.xml').read_text()
assert all((p/'api/v1/records'/(x['id']+'.json')).exists() for x in r['results'])
print('PASS: 32 source-linked rewards, public JSON, page and original data preserved')

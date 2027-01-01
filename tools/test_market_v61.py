from pathlib import Path
import json,gzip,sys
p=Path(sys.argv[1])
def read(n):return json.loads((p/n).read_bytes())
core=read('core-data-v61.json')
assert core==json.loads(gzip.decompress((p/'core-data-v61.json.gz').read_bytes()))
assert len(core['CATALOG'])==804 and len(core['LIVE_MARKET']['rows'])==954
q=read('api/v1/seller-quotes.json')
assert q['count']==266 and q['site_version']=='10.5.61'
r=[x for x in q['results'] if x['id'].startswith('quote61-')]
assert len(r)==75 and len({x['id'] for x in r})==75
assert all(x['source'].startswith('https://') and x['price_toman']>0 and x['observed']=='2027-01-02' for x in r)
assert all(x['display_price'].startswith('از ') for x in r if x['price_basis']=='starting_from')
assert len([x for x in r if x['price_basis']=='starting_from'])==72
assert read('api/v1/market-refresh-coverage.json')['count']==46
assert read('api/v1/free-opportunities.json')['count']==34
assert read('api/v1/rewards.json')['count']==32
assert read('api/v1/free-access.json')['count']==211
assert 'market-refresh-2027-01-02' in (p/'rss.xml').read_text()
assert all((p/'api/v1/records'/(x['id']+'.json')).exists() for x in r)
assert 'core-data-v61.json' in (p/'index.html').read_text()
print('PASS: 75 public seller listings, lower-bound display and existing free datasets')

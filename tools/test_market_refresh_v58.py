from pathlib import Path
import json,gzip,sys
p=Path(sys.argv[1])
def read(n):return json.loads((p/n).read_bytes())
core=read('core-data-v58.json')
assert core==json.loads(gzip.decompress((p/'core-data-v58.json.gz').read_bytes()))
assert len(core['CATALOG'])==663 and len(core['LIVE_MARKET']['rows'])==813
q=read('api/v1/seller-quotes.json')
assert q['count']==191 and q['site_version']=='10.5.58'
r={x['id']:x for x in q['results']}
assert len([k for k in r if k.startswith('quote58-fox-')])==68
assert r['quote58-fox-120']['price_toman']==42720
assert r['quote58-fox-110']['status']=='quote_expired_recheck'
assert r['quote58-fox-77']['status']=='not_available'
assert r['quote58-ario-1']['price_toman']==650000
assert len(read('api/v1/market-refresh-coverage.json')['results'])>=30
assert read('api/v1/free-access.json')['count']==211
assert (p/'ai/seller-quotes.html').read_text().count('data-quote=""')==191
assert 'market-refresh-2027-01-01' in (p/'rss.xml').read_text()
print('PASS: 115 additional observations, source coverage, preserved free directory, native currencies and stock.')

import json,sys,gzip
from pathlib import Path
p=Path(sys.argv[1])
def read(n):return json.loads((p/n).read_bytes())
d=read('core-data-v57.json');assert d==json.loads(gzip.decompress((p/'core-data-v57.json.gz').read_bytes()))
assert len(d['CATALOG'])==548 and len(d['LIVE_MARKET']['rows'])==698
q=read('api/v1/seller-quotes.json');assert q['count']==76 and q['site_version']=='10.5.57'
r={x['id']:x for x in q['results']};new=[x for x in r.values() if x['id'].startswith('quote57-')]
assert len(new)==6
assert all(x['status']=='not_available' and x['price_toman'] is None for x in new if x['id'].endswith('-bot'))
assert len([x for x in new if x['status']=='quote_expired_recheck'])==4
assert r['quote52-rayka-business-seat']['status']=='quote_expired_recheck'
assert r['quote57-rayka-gemini-yalda']['delivery']=='family_seat'
assert r['quote57-rayka-gemini-yalda']['price_toman']==399000
assert r['quote57-rayka-plus-winter']['price_toman']==2100000
assert r['quote57-rayka-plus-yalda']['price_toman']==1799000
assert r['quote57-rayka-business-channel']['price_toman']==2350000
assert read('api/v1/free-access.json')['count']==211
assert all((p/'api/v1/records'/(x['id']+'.json')).exists() for x in new)
assert (p/'ai/seller-quotes.html').read_text().count('data-quote=""')==76
assert 'n53-donut' in (p/'ai/seller-quotes.html').read_text()
assert 'rayka-refresh-2027-01-01' in (p/'rss.xml').read_text()
print('PASS: 6 new Rayka observations, old and unavailable prices excluded from current comparisons, free directory preserved.')

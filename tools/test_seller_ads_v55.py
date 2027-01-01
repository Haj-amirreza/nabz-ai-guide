import json,sys,gzip
from pathlib import Path
p=Path(sys.argv[1])
def read(n):return json.loads((p/n).read_bytes())
d=read('core-data-v55.json');assert d==json.loads(gzip.decompress((p/'core-data-v55.json.gz').read_bytes()))
assert len(d['CATALOG'])==516 and len(d['LIVE_MARKET']['rows'])==692
for name,count in [('catalog',516),('offers',692),('seller-quotes',70),('aisubs-market',28)]:
    o=read('api/v1/'+name+'.json');assert o['site_version']=='10.5.55' and o['count']==count
q=read('api/v1/seller-quotes.json');new=[r for r in q['results'] if r['id'].startswith('quote55-')]
assert len(new)==2 and [r['price_toman'] for r in new]==[2000000,2500000]
assert [r['delivery'] for r in new]==['unknown','ready'] and new[1]['stock']==5
assert all(r['period_days']==30 and r['observed']=='2027-01-01' and r['status']=='user_supplied_ad_unverified' for r in new)
assert all((p/'api/v1/records'/(x['id']+'.json')).exists() for x in new)
h=(p/'ai/seller-quotes.html').read_text();assert h.count('data-quote=""')==70 and 'n53-donut' in h and 'n53-quote-data' in h
assert 'seller-ads-2027-01-01' in (p/'rss.xml').read_text()
assert 'window.CATALOG.length!==516' in (p/'index.html').read_text()
print('PASS: new ads and dates, full API, quote filters, RSS, updated data version.')

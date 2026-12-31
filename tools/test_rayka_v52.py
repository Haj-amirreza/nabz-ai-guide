import json,gzip,sys
from pathlib import Path
p=Path(sys.argv[1]);d=json.loads((p/'core-data-v52.json').read_bytes());old=json.loads((p/'core-data-v51.json').read_bytes())
assert d==json.loads(gzip.decompress((p/'core-data-v52.json.gz').read_bytes()))
assert len(d['CATALOG'])==485 and len(d['NARRATION'])==447 and len(d['LIVE_MARKET']['rows'])==662
q=json.loads((p/'api/v1/seller-quotes.json').read_bytes())
assert q['count']==len(q['results'])==68 and q['site_version']=='10.5.52'
r=next(x for x in q['results'] if x['id']=='quote52-rayka-business-seat')
assert r['price_toman']==2350000 and r['period_days'] is None and r['delivery']=='workspace_seat'
assert r['source_type']=='user_supplied_ad' and r['status']=='user_supplied_ad_unverified'
assert r['source']=='https://t.me/Rayka_Net' and r['risk']=='high'
assert (p/'api/v1/records/quote52-rayka-business-seat.json').exists()
assert len(old['CATALOG'])==484
assert (p/'ai/seller-quotes.html').read_text().count('data-quote=""')==68
assert 'window.CATALOG.length!==485' in (p/'index.html').read_text()
for name, count in (('catalog',485),('offers',662),('free-offers',20),('activation-offers',68)):
    assert json.loads((p/('api/v1/'+name+'.json')).read_bytes())['count']==count
print('Verified ad provenance, unknown duration, workspace risk, previous assets and counts.')

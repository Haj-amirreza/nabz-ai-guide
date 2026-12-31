import json,sys,gzip
from pathlib import Path
p=Path(sys.argv[1]);new=json.loads((p/'core-data-v54.json').read_bytes());old=json.loads((p/'core-data-v53.json').read_bytes())
assert new==json.loads(gzip.decompress((p/'core-data-v54.json.gz').read_bytes()))
assert len(new['CATALOG'])==514 and len(new['LIVE_MARKET']['rows'])==690
assert new['CATALOG'][:485]==old['CATALOG'] and new['NARRATION']==old['NARRATION'] and len(new['NARRATION'])==447
added=[x for x in new['CATALOG'] if x['id'].startswith('ais54-')];assert len(added)==29 and all(x['guideOnly'] for x in added)
data=json.loads((p/'api/v1/aisubs-market.json').read_bytes())
assert data['count']==28 and data['site_version']=='10.5.54'
assert data['seller_stats']['telegram_profile_users_displayed']==3755 and data['seller_stats']['self_reported']['bot_users']==4350
assert data['seller_stats']['self_reported']['chatgpt_sold']==64277 and data['seller_stats']['self_reported']['api_keys_sold']==10069
astra=[r for r in data['results'] if r['id'].startswith('ais54-astra-')]
assert len(astra)==6 and [r['price_usd'] for r in astra]==[.54,1.09,2.18,5.44,10.88,21.76]
assert [r['stock'] for r in astra]==[200,150,100,50,25,15] and all(r['stock_source']=='user_supplied_restock_ad' for r in astra)
assert all(r['authorization']=='not_verified' and r['risk']=='high' and r['period_days'] is None for r in data['results'])
assert all((p/'api/v1/records'/(x['id']+'.json')).exists() for x in added)
for key,count in [('catalog',514),('offers',690),('seller-quotes',68),('activation-offers',68),('free-offers',20)]:
    o=json.loads((p/'api/v1'/f'{key}.json').read_bytes());assert o['count']==count and o['site_version']=='10.5.54'
assert 'aisubs-market' in (p/'api/v1/index.json').read_text() and 'aisubs-market' in (p/'rss.xml').read_text() and 'aisubs-market' in (p/'llms.txt').read_text()
assert (p/'ai/seller-quotes.html').read_text().count('data-quote=""')==68 and 'n53-donut' in (p/'ai/seller-quotes.html').read_text()
assert 'NabzManim54.frame' in (p/'app-v54.bundle.js').read_text()
assert 'value="manim"' in (p/'index.html').read_text() and 'window.CATALOG.length!==514' in (p/'index.html').read_text()
assert 'prefers-reduced-motion' in (p/'styles-v54.bundle.css').read_text()
print('PASS: 29 evidence records, 28 offers, six Astra packs, status/provenance, AI endpoints, preserved v53 dashboard and 447 narration metadata.')

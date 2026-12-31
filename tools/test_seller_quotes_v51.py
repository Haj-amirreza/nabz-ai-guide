import json,gzip,sys,re
from pathlib import Path
from html.parser import HTMLParser
p=Path(sys.argv[1]);core=json.loads((p/'core-data-v51.json').read_bytes())
assert core==json.loads(gzip.decompress((p/'core-data-v51.json.gz').read_bytes()))
assert len(core['CATALOG'])==484 and len(core['NARRATION'])==447
assert len(core['LIVE_MARKET']['rows'])==661
assert len(set(r['id'] for r in core['CATALOG']))==484
new=[r for r in core['CATALOG'] if r['id'].startswith('quote51-')]
assert len(new)==67 and all(r['guideOnly'] and not r['reviews'] for r in new)
q=json.loads((p/'api/v1/seller-quotes.json').read_bytes())
assert q['count']==len(q['results'])==67
rows={x['id']:x for x in q['results']}
assert rows['quote51-ario-plus7']['price_toman']==1600000 and rows['quote51-ario-plus7']['guarantee']=='۷ روز'
assert rows['quote51-aiacc-plus']['stock']==1 and rows['quote51-aiacc-plus']['price_toman']==2150000
assert rows['quote51-sharif-gemini']['period_days'] is None and rows['quote51-sharif-gemini']['price_toman']==2800000
assert rows['quote51-aiacc-gemini-pro']['status']=='not_available'
assert rows['quote51-space-plus-trial']['status']=='quote_expired_recheck'
assert rows['quote51-v4-plus']['risk']=='high'
assert rows['quote51-independent-plus']['source'] is None
assert all(x['source'] is None or x['source'].startswith('https://') and 'web.telegram.org' not in x['source'] for x in rows.values())
assert all((p/'api/v1/records'/(r['id']+'.json')).exists() for r in new)
for dataset,count in (('catalog',484),('offers',661),('free-offers',20),('activation-offers',68),('sources',25)):
    assert json.loads((p/('api/v1/'+dataset+'.json')).read_bytes())['count']==count
manifest=json.loads((p/'api/v1/index.json').read_bytes())
assert manifest['site_version']=='10.5.51' and any(z['id']=='seller-quotes' for z in manifest['datasets'])
assert len(json.loads((p/'core-data-v50.json').read_bytes())['CATALOG'])==417
html=(p/'ai/seller-quotes.html').read_text()
assert html.count('data-quote=""')==67 and 'qsort' in html and 'seller-quotes.csv' in html
assert 'core-data-v51.json' in (p/'index.html').read_text() and 'window.CATALOG.length!==484' in (p/'index.html').read_text()
assert 'ai/seller-quotes.html' in (p/'index.html').read_text() and 'nabz-assets-v51' in (p/'sw-v51.js').read_text()
assert 'seller-quotes' in (p/'llms.txt').read_text() and 'seller-quotes' in (p/'rss.xml').read_text()
assert not re.search(r'(?<!\d)\d{16}(?!\d)|web\.telegram\.org', (p/'api/v1/seller-quotes.json').read_text())
print('Verified 67 price observations, privacy, statuses, API counts, prior release and original narration.')

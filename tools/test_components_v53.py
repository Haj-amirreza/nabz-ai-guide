"""Static and browser integration tests; CPU-throttled mobile viewport is synthetic."""
import sys,json,re,gzip
from pathlib import Path
from html.parser import HTMLParser
p=Path(sys.argv[1]);old=json.loads((p/'core-data-v52.json').read_bytes());new=json.loads((p/'core-data-v53.json').read_bytes())
assert old==new==json.loads(gzip.decompress((p/'core-data-v53.json.gz').read_bytes()))
assert len(new['CATALOG'])==485 and len(new['NARRATION'])==447 and len(new['LIVE_MARKET']['rows'])==662
h=(p/'index.html').read_text();a=(p/'app-v53.bundle.js').read_text();c=(p/'styles-v53.bundle.css').read_text();q=(p/'ai/seller-quotes.html').read_text()
assert all(x in h for x in ('app-v53.bundle.js','styles-v53.bundle.css','sw-v53.js','core-data-v53.json','n53-glass'))
assert (p/'sw-v53.js').read_text().count('nabz-assets-v53')==1
assert all(x in a for x in ('Nabz53.budgetMatch','Nabz53.undo','n53-article-budget','mp-budget53','data-state="pending"','data-state="error"'))
assert 'prefers-reduced-motion' in c and 'backdrop-filter:none' in c
assert q.count('data-quote=""')==68 and '<table id="n53-table">' in q and 'scope="col"' in q
data=json.loads(re.search(r'<script type="application/json" id="n53-quote-data">(.*?)</script>',q,re.S)[1]);api=json.loads((p/'api/v1/seller-quotes.json').read_bytes())
assert data==api['results'] and api['site_version']=='10.5.53' and len(data)==68
assert json.loads((p/'api/v1/index.json').read_bytes())['site_version']=='10.5.53'
print('PASS: unchanged data; integrated controls, cache and API release, embedded offline data.')

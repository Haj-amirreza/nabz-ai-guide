"""Verify curated catalogue, public API, no false offer/payment guarantee, cache and reel integrity."""
import sys,json,gzip
from pathlib import Path
p=Path(sys.argv[1])
core=json.loads((p/'core-data-v49.json').read_bytes())
assert core==json.loads(gzip.decompress((p/'core-data-v49.json.gz').read_bytes()))
assert len(core['CATALOG'])==375 and len(core['NARRATION'])==447
ids=[x['id'] for x in core['CATALOG']]
assert len(ids)==len(set(ids))
free=json.loads((p/'api/v1/free-offers.json').read_bytes())
assert free['count']==20 and len(free['results'])==20
assert len(core['LIVE_MARKET']['rows'])==552
r=next(x for x in free['results'] if x['id']=='freeoffer-kowsar')
assert r['amount']==2.5 and r['currency']=='USD' and not r['free'] and r['kind']=='market' and not r['reviews']
assert r['risk']['level']=='unknown'
for x in core['CATALOG']:
    if x['id'].startswith('freeoffer-'):
        assert x['guideOnly'] and len(x['checks'])==5 and not x['reviews']
        assert (p/'api/v1/records'/(x['id']+'.json')).is_file()
assert 'core-data-v49.json' in (p/'index.html').read_text() and 'sw-v49.js' in (p/'index.html').read_text()
assert 'nabz-assets-v49' in (p/'sw-v49.js').read_text()
assert 'reelItems=iranFirst(data.filter(x=>!x.guideOnly))' in (p/'app-v49.bundle.js').read_text()
assert 'کوثر پی' in (p/'ai/free-offers.html').read_text()
assert any(x['id']=='free-offers' for x in json.loads((p/'api/v1/index.json').read_bytes())['datasets'])
print('Verified Free Offer records, evidence, boot cache, and narrated reel bank.')

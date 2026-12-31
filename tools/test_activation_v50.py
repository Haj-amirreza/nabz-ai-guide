import sys,json,gzip
from pathlib import Path
p=Path(sys.argv[1]); core=json.loads((p/'core-data-v50.json').read_bytes())
assert core==json.loads(gzip.decompress((p/'core-data-v50.json.gz').read_bytes()))
assert len(core['CATALOG'])==417 and len(core['NARRATION'])==447
assert len(core['LIVE_MARKET']['rows'])==594
assert len(set(x['id'] for x in core['CATALOG']))==417
new=[x for x in core['CATALOG'] if x['id'].startswith('activation-')]
assert len(new)==42 and all(x['guideOnly'] and not x['reviews'] for x in new)
assert len([x for x in new if x['region']=='ایران'])==13
assert len([x for x in new if x['region']=='چین'])==9
assert len([x for x in new if x['kind']=='official'])==15
a=json.loads((p/'api/v1/activation-offers.json').read_bytes())
assert a['count']==len(a['results'])==68
assert json.loads((p/'api/v1/free-offers.json').read_bytes())['count']==20
assert json.loads((p/'api/v1/sources.json').read_bytes())['count']==25
assert 'core-data-v50.json' in (p/'index.html').read_text()
assert 'nabz-assets-v50' in (p/'sw-v50.js').read_text()
assert len(json.loads((p/'core-data-v49.json').read_bytes())['CATALOG'])==375
assert all((p/'api/v1/records'/(x['id']+'.json')).exists() for x in new)
print('Verified 42 added records, 68 linked directory entries, 25 sources, cache and narration.')

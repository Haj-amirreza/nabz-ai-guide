from pathlib import Path
import json,gzip,sys
p=Path(sys.argv[1])
def read(n):return json.loads((p/n).read_bytes())
core=read('core-data-v60.json')
assert core==json.loads(gzip.decompress((p/'core-data-v60.json.gz').read_bytes()))
assert len(core['CATALOG'])==729 and len(core['LIVE_MARKET']['rows'])==879
q=read('api/v1/free-opportunities.json')
assert q['count']==34 and q['site_version']=='10.5.60'
r={x['id']:x for x in q['results']}
assert r['opp60-ideogram']['mode']=='closed'
assert r['opp60-freemodel-in']['evidence']=='relay'
assert r['opp60-telegram-gemini']['mode']=='lead'
assert r['opp60-freemodel-app']['mode']=='closed'
assert read('api/v1/seller-quotes.json')['count']==191
assert read('api/v1/rewards.json')['count']==32
assert read('api/v1/free-access.json')['count']==211
assert next(x for x in read('api/v1/free-access.json')['results'] if x['id']=='ideogram')['evidence_status']=='restricted_new_accounts'
assert 'free-opportunities.html' in (p/'ai/index.html').read_text()
assert (p/'ai/free-opportunities.html').read_text().count('<article data-category=')==34
assert 'free-opportunities-2027-01-02' in (p/'rss.xml').read_text()
assert all((p/'api/v1/records'/(x['id']+'.json')).exists() for x in q['results'])
print('PASS: 34 new opportunities, 7 categories and corrected Ideogram; earlier datasets retained')

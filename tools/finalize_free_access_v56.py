"""Publish the additive free directory without replacing v55 quote UI or reel assets."""
import json,re,sys,shutil
from pathlib import Path
p=Path(sys.argv[1])
for suf in ('','.gz'):
    shutil.copyfile(p/('core-data-v46.json'+suf),p/('core-data-v56.json'+suf))
old=json.loads((p/'core-data-v55.json').read_bytes());new=json.loads((p/'core-data-v56.json').read_bytes())
assert len(new['CATALOG'])==542 and len(new['LIVE_MARKET']['rows'])==692
assert old['NARRATION']==new['NARRATION'] and old['LIVE_MARKET']==new['LIVE_MARKET']
assert sum(x.get('freeAccess') is not None for x in new['CATALOG'])==49
newby={x['id']:x for x in new['CATALOG']}
assert all(newby[x['id']]==x for x in old['CATALOG'] if not newby[x['id']].get('freeAccess'))
h=(p/'index.html').read_text(encoding='utf-8')
h=h.replace('core-data-v55.json','core-data-v56.json').replace('sw-v55.js','sw-v56.js').replace('?v=10.5.55','?v=10.5.56')
assert h.count('window.CATALOG.length!==516')==1
h=h.replace('window.CATALOG.length!==516','window.CATALOG.length!==542')
anchor='<a class="nabz-ai-access" href="ai/seller-quotes.html">'
assert anchor in h
h=h.replace(anchor,'<a class="nabz-ai-access" href="ai/free-access.html"><span>هوش مصنوعی رایگان</span><small>پایه · سهمیه‌دار · تریال · محلی</small></a>'+anchor,1)
manifest=json.loads((p/'api/v1/index.json').read_bytes())
def ld(m):
    try:
        o=json.loads(m[1])
        if o.get('@type')=='Dataset':
            o['distribution']=[{'@type':'DataDownload','contentUrl':r['url'],'encodingFormat':'application/json','name':r['id']} for r in manifest['datasets']]
            return m[0].replace(m[1],json.dumps(o,ensure_ascii=False).replace('<','\\u003c'),1)
    except(ValueError,AttributeError):pass
    return m[0]
h=re.sub(r'<script type="application/ld\+json">(.*?)</script>',ld,h,flags=re.S)
(p/'index.html').write_text(h,encoding='utf-8')
(p/'sw-v56.js').write_text((p/'sw-v55.js').read_text().replace('nabz-assets-v55','nabz-assets-v56'))
print('V56: 49 freshly researched access routes, 26 new catalog records.')

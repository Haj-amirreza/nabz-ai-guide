"""Publish versioned v51 after retaining v50 and v49 assets."""
import sys,json,shutil,gzip,re
from pathlib import Path
p=Path(sys.argv[1]);d=json.loads((p/'core-data-v46.json').read_bytes())
assert len(d['CATALOG'])==484 and len(d['LIVE_MARKET']['rows'])==661
assert len(d['NARRATION'])==447
assert len([x for x in d['CATALOG'] if x.get('guideOnly')])==127
for suffix in ('','.gz'):shutil.copyfile(p/('core-data-v46.json'+suffix),p/('core-data-v51.json'+suffix))
shutil.copyfile(p/'app-v50.bundle.js',p/'app-v51.bundle.js')
sw=(p/'sw-v50.js').read_text().replace('nabz-assets-v50','nabz-assets-v51')
(p/'sw-v51.js').write_text(sw)
h=(p/'index.html').read_text()
assert h.count('window.CATALOG.length!==417')==1
h=h.replace('window.CATALOG.length!==417','window.CATALOG.length!==484').replace('core-data-v50.json','core-data-v51.json').replace('app-v50.bundle.js','app-v51.bundle.js').replace('sw-v50.js','sw-v51.js').replace('?v=10.5.50','?v=10.5.51')
old='<a class="nabz-ai-access" href="ai/activation-offers.html">'
assert old in h
h=h.replace(old,'<a class="nabz-ai-access" href="ai/seller-quotes.html"><span>قیمت امروز فروشندگان ایرانی</span><small>پلاس · پرو · گو · جمنای</small></a>'+old,1)
# Update public JSON-LD distribution using the same manifest.
manifest=json.loads((p/'api/v1/index.json').read_bytes())
def update_jsonld(m):
    try:
        o=json.loads(m[1])
        if o.get('@type')=='Dataset':
            o['distribution']=[{'@type':'DataDownload','contentUrl':r['url'],'encodingFormat':'application/json','name':r['id']} for r in manifest['datasets']]
            return m[0].replace(m[1],json.dumps(o,ensure_ascii=False).replace('<','\\u003c'),1)
    except (ValueError,AttributeError):pass
    return m[0]
h=re.sub(r'<script type="application/ld\+json">(.*?)</script>',update_jsonld,h,flags=re.S)
(p/'index.html').write_text(h)
assert len(json.loads((p/'core-data-v50.json').read_bytes())['CATALOG'])==417
assert len(json.loads((p/'core-data-v49.json').read_bytes())['CATALOG'])==375
print('V51: 484 catalogue records, 661 market rows, 447 original narration.')

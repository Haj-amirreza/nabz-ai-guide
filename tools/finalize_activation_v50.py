"""Versioned addition; v49 remains available to cached clients. Narrated reel bank unchanged."""
import sys,json,shutil,gzip
from pathlib import Path
p=Path(sys.argv[1]); d=json.loads((p/'core-data-v46.json').read_bytes())
assert len(d['CATALOG'])==417 and len(d['LIVE_MARKET']['rows'])==594
assert len(d['NARRATION'])==447
assert len([x for x in d['CATALOG'] if x.get('guideOnly')])==60
for suffix in ('','.gz'):shutil.copyfile(p/('core-data-v46.json'+suffix),p/('core-data-v50.json'+suffix))
shutil.copyfile(p/'app-v49.bundle.js',p/'app-v50.bundle.js')
sw=(p/'sw-v49.js').read_text().replace('nabz-assets-v49','nabz-assets-v50')
(p/'sw-v50.js').write_text(sw)
h=(p/'index.html').read_text()
assert h.count('window.CATALOG.length!==375')==1
h=h.replace('window.CATALOG.length!==375','window.CATALOG.length!==417').replace('core-data-v49.json','core-data-v50.json').replace('app-v49.bundle.js','app-v50.bundle.js').replace('sw-v49.js','sw-v50.js').replace('?v=10.5.49','?v=10.5.50')
old='<a class="nabz-ai-access" href="ai/free-offers.html"><span>Free Offer چت‌جی‌پی‌تی</span><small>روش‌ها و قیمت‌ها</small></a>'
assert old in h
h=h.replace(old,'<a class="nabz-ai-access" href="ai/activation-offers.html"><span>آفر و فعال‌سازی حساب‌های هوش مصنوعی</span><small>ایران · چین · جهان</small></a>'+old,1)
(p/'index.html').write_text(h)
# Verify v49 remains intact (its cached old entry point still has matching core).
assert len(json.loads((p/'core-data-v49.json').read_bytes())['CATALOG'])==375
print('Cross-service activation offer release: 417 catalogue, 594 observations, 447 narration.')

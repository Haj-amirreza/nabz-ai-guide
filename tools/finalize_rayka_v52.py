"""Version aliases for Rayka ad; preserve original v51 release assets."""
import sys,json,shutil
from pathlib import Path
p=Path(sys.argv[1]);d=json.loads((p/'core-data-v46.json').read_bytes())
assert len(d['CATALOG'])==485 and len(d['LIVE_MARKET']['rows'])==662
assert len(d['NARRATION'])==447 and len([x for x in d['CATALOG'] if x.get('guideOnly')])==128
for suffix in ('','.gz'):shutil.copyfile(p/('core-data-v46.json'+suffix),p/('core-data-v52.json'+suffix))
shutil.copyfile(p/'app-v51.bundle.js',p/'app-v52.bundle.js')
(p/'sw-v52.js').write_text((p/'sw-v51.js').read_text().replace('nabz-assets-v51','nabz-assets-v52'))
h=(p/'index.html').read_text()
assert h.count('window.CATALOG.length!==484')==1
h=h.replace('window.CATALOG.length!==484','window.CATALOG.length!==485').replace('core-data-v51.json','core-data-v52.json').replace('app-v51.bundle.js','app-v52.bundle.js').replace('sw-v51.js','sw-v52.js').replace('?v=10.5.51','?v=10.5.52')
(p/'index.html').write_text(h)
assert len(json.loads((p/'core-data-v51.json').read_bytes())['CATALOG'])==484
print('V52: Rayka added; existing narration and prior assets preserved.')

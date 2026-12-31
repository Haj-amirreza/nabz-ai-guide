"""Integrate the curated additions without changing the existing narrated reel bank.
Version data and assets together, so old Service Worker caches cannot cause a false boot failure.
"""
import sys,json,shutil
from pathlib import Path
P=Path(sys.argv[1])
data=json.loads((P/'core-data-v46.json').read_text())
new=[x for x in data['CATALOG'] if x.get('guideOnly')]
assert len(new)==18 and len(data['CATALOG'])==375 and len(data['LIVE_MARKET']['rows'])==552
assert len(data['NARRATION'])==447
# New data version avoids stale cache even on first post-deploy load.
for suffix in ('','.gz'):shutil.copyfile(P/('core-data-v46.json'+suffix),P/('core-data-v49.json'+suffix))
h=(P/'index.html').read_text()
assert h.count('window.CATALOG.length!==357')==1
h=h.replace('window.CATALOG.length!==357','window.CATALOG.length!==375')
h=h.replace('core-data-v46.json','core-data-v49.json').replace('app-v48.bundle.js','app-v49.bundle.js').replace('sw-v48.js','sw-v49.js').replace('?v=10.5.48','?v=10.5.49')
h=h.replace('داده‌های عمومی نبض برای هوش مصنوعی','داده‌های عمومی نبض برای هوش مصنوعی')
# Place a compact link alongside the existing public data link, without a second navigation system.
anchor='<a class="nabz-ai-access" href="ai/">'
if anchor in h:
    h=h.replace(anchor,'<a class="nabz-ai-access" href="ai/free-offers.html"><span>Free Offer چت‌جی‌پی‌تی</span><small>روش‌ها و قیمت‌ها</small></a>'+anchor,1)
else:
    assert '</section>\n<section id="reels"' in h
    h=h.replace('</section>\n<section id="reels"','<a class="nabz-ai-access" href="ai/free-offers.html"><span>Free Offer چت‌جی‌پی‌تی</span><small>روش‌ها و قیمت‌ها</small></a></section>\n<section id="reels"',1)
(P/'index.html').write_text(h)
js=(P/'app-v48.bundle.js').read_text()
def sub(a,b,count=1):
 global js
 assert js.count(a)==count,(a,js.count(a),count)
 js=js.replace(a,b)
sub('reelItems=iranFirst(data)', 'reelItems=iranFirst(data.filter(x=>!x.guideOnly))',2)
sub('reelItems=iranFirst(data.filter(x=>!e.target.value||x.cat===e.target.value))','reelItems=iranFirst(data.filter(x=>!x.guideOnly&&(!e.target.value||x.cat===e.target.value)))')
sub("const key=window.nabzClassify(x),raw=String(x.price||'').trim();let value=", "const key=window.nabzClassify(x),raw=String(x.price||'').trim();if(x.guideOnly)return {key,label:nabzTagTable[key][0],value:raw};let value=")
sub('function watch(id){stop();','function watch(id){if(data.find(x=>x.id===id)?.guideOnly){showDetail(id);return;}stop();')
# Full-screen detail uses a concatenated HTML literal before the reel button.
a='</p></div><button class="primary full" data-watch="\'+x.id+\'">مشاهدهٔ ریلز آموزشی</button>\';'
b='</p></div>\'+(x.guideOnly?\'\':\'<button class="primary full" data-watch="\'+x.id+\'">مشاهدهٔ ریلز آموزشی</button>\');'
sub(a,b)
# Keep the tappable cover but make the control an article, not a fictitious video.
sub('data-watch="\'+esc(x.id)+\'" aria-label="پخش ریلز \'+esc(x.name)', 'data-watch="\'+esc(x.id)+\'" aria-label="\'+(x.guideOnly?\'باز کردن مقاله \':\'پخش ریلز \')+esc(x.name)')
sub('<span class="tile-play">▶</span><span class="tile-editorial">','\'+(x.guideOnly?\'\':\'<span class="tile-play">▶</span>\')+\'<span class="tile-editorial">')
sub("(r.x?'<button data-a-reel=", "(r.x&&!r.x.guideOnly?'<button data-a-reel=")
sub("articleCurrent=key;\n const title=root.querySelector", "articleCurrent=key;\n if(data.find(x=>x.id===key)?.guideOnly){if(postKey)stopPost(true);return;}\n const title=root.querySelector")
sub('بررسی در ۸ دی ۱۴۰۵. مبلغ نهایی', 'بررسی: \'+esc(x.date||\'۸ دی ۱۴۰۵\')+\'. مبلغ نهایی')
(P/'app-v49.bundle.js').write_text(js)
sw=(P/'sw-v48.js').read_text().replace("nabz-assets-v48","nabz-assets-v49")
(P/'sw-v49.js').write_text(sw)
print('Free Offer release ready:',len(new),'catalog records; original narration preserved.')

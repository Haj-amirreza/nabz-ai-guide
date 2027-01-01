"""Add dated seller ads without modifying reels, narration or layout."""
from pathlib import Path
import sys,json,re,shutil,gzip
p=Path(sys.argv[1]); tools=Path(__file__).parent
def read(n):return (p/n).read_text(encoding='utf-8')
def own(n):return (tools/n).read_text(encoding='utf-8')
def put(n,s): (p/n).write_text(s,encoding='utf-8')
def rep(s,a,b):
    if s.count(a)!=1: raise AssertionError((a[:100],s.count(a)))
    return s.replace(a,b,1)
# The public quote page is server-rendered, and the complete snapshot embedded for offline use.
q=read('ai/seller-quotes.html')
q=rep(q,'</style><main>','\n'+own('quotes_v53.css')+'\n</style><main>')
q=rep(q,'</header><h1>','<button id="n53-theme" type="button" aria-label="تغییر پوسته روشن یا تیره" aria-pressed="false">پوسته</button></header><h1>')
q=rep(q,'</form><p id="qcount"', '''<label>مدل<select id="n53-service"><option value="">همه مدل‌ها</option></select></label><label>حداقل تومان<input id="n53-qmin" inputmode="numeric" placeholder="بدون حداقل" type="text"></label><label>حداکثر تومان<input id="n53-qmax" inputmode="numeric" placeholder="بدون سقف" type="text"></label><label>سقف سریع <output id="n53-quote-range-value">بدون سقف</output><input id="n53-quote-range" type="range" min="0" max="20000000" step="250000" value="20000000" aria-label="سقف سریع قیمت؛ آخر بازه بدون سقف"></label><label class="n53-check"><input id="n53-qavailable" type="checkbox">فقط قیمت‌های قابل بررسی؛ منقضی و ناموجود حذف شوند</label></form><p id="n53-qerror" role="status" hidden>بازه باید عدد صحیح مثبت یا صفر باشد؛ حداقل از حداکثر بیشتر نباشد.</p><div class="n53-tools"><button id="n53-reset" type="button">بازنشانی فیلترها</button><button id="n53-view" type="button" aria-pressed="false">نمای جدول</button><a href="seller-quotes.html" download="nabz-seller-quotes-offline.html">دانلود آفلاین این داشبورد</a></div><p id="qcount"''')
chart='''<div class="n53-chart-grid" aria-label="تحلیل مشاهده‌های ثبت‌شده"><section><h2>ترکیب روش تحویل</h2><div class="n53-chart-summary"><div id="n53-donut" aria-hidden="true"><div><b id="n53-chart-total">—</b><small>مشاهده</small></div></div><div id="n53-legend" role="group" aria-label="فیلتر روش تحویل از نمودار"></div></div><small id="n53-chart-note"></small></section><section><h2>مقایسه قیمت هم‌شرایط</h2><div class="n53-kpis"><div><small>کمینه</small><b id="n53-low">—</b></div><div><small>بیشینه</small><b id="n53-high">—</b></div><div><small>اختلاف نسبت به کمینه</small><b id="n53-spread">—</b></div></div><p id="n53-price-note" role="status"></p><ul id="n53-bars" aria-label="نمودار قیمت پیشنهادهای هم‌شرایط"></ul></section></div><p id="n53-empty" role="status" hidden>نتیجه‌ای با این ترکیب پیدا نشد؛ فیلترها را تغییر دهید.</p><div id="n53-tablewrap" tabindex="0" aria-label="جدول قیمت؛ قابل پیمایش افقی" hidden><table id="n53-table"><thead><tr><th scope="col">مدل و فروشنده</th><th scope="col" id="n53-priceheading">قیمت کل دوره</th><th scope="col">تحویل</th><th scope="col">گارانتی</th><th scope="col">وضعیت / منبع</th></tr></thead><tbody id="n53-rows"></tbody></table></div>'''
q=rep(q,'<div id="quotes" style=',chart+'<div id="quotes" style=')
q=q.replace('<small>2027-01-01</small>','<small><time datetime="2027-01-01" title="2027-01-01">۱۱ دی ۱۴۰۵</time></small>')
q=q.replace('<small>2026-12-31</small>','<small><time datetime="2026-12-31" title="2026-12-31">۱۰ دی ۱۴۰۵</time></small>')
data=json.loads((p/'api/v1/seller-quotes.json').read_text(encoding='utf-8'))
# JSON escape markup; user-provided data only.
embedded=json.dumps(data['results'],ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
qstart=q.index("<script>(()=>{const wrap=document.getElementById('quotes')")
qend=q.index('</script>',qstart)+len('</script>')
q=q[:qstart]+'<script type="application/json" id="n53-quote-data">'+embedded+'</script><script>'+own('quotes_v53.js')+'</script>'+q[qend:]
put('ai/seller-quotes.html',q)

for suffix in ('','.gz'):
    shutil.copyfile(p/('core-data-v46.json'+suffix),p/('core-data-v55.json'+suffix))
old=json.loads((p/'core-data-v54.json').read_bytes());new=json.loads((p/'core-data-v55.json').read_bytes())
assert len(new['CATALOG'])==516 and len(new['LIVE_MARKET']['rows'])==692
assert old['NARRATION']==new['NARRATION']
newby={x['id']:x for x in new['CATALOG']}
assert all(newby[x['id']]==x for x in old['CATALOG'])
h=read('index.html').replace('core-data-v54.json','core-data-v55.json').replace('sw-v54.js','sw-v55.js').replace('?v=10.5.54','?v=10.5.55')
h=rep(h,'window.CATALOG.length!==514','window.CATALOG.length!==516')
h=h.replace('داده‌های ثبت‌شده تا ۱۱ دی ۱۴۰۵','داده‌های ثبت‌شده تا ۱۱ دی ۱۴۰۵')
put('index.html',h)
put('sw-v55.js',read('sw-v54.js').replace('nabz-assets-v54','nabz-assets-v55'))
print('V55: two new seller advertisements; 516 cases, 692 observations; quote dashboard updated.')

"""Incremental, original vanilla UI components. No new dependency or media."""
from pathlib import Path
import sys,json,re,shutil,gzip
p=Path(sys.argv[1]); tools=Path(__file__).parent
def read(n):return (p/n).read_text(encoding='utf-8')
def own(n):return (tools/n).read_text(encoding='utf-8')
def put(n,s): (p/n).write_text(s,encoding='utf-8')
def rep(s,a,b):
    if s.count(a)!=1: raise AssertionError((a[:100],s.count(a)))
    return s.replace(a,b,1)
a=read('app-v52.bundle.js')
a=own('components_v53.js')+'\n;\n'+a
a=rep(a,"if(!s||s==='default')ds=iranFirst(ds);","ds=ds.filter(x=>Nabz53.budgetMatch(x,'n53-explore-budget'));Nabz53.syncBudget('explore');if(!s||s==='default')ds=iranFirst(ds);")
a=rep(a,"el('filters-toggle').onclick=()=>","el('advanced-filters').insertAdjacentHTML('beforeend',Nabz53.budgetMarkup('explore'));Nabz53.wireBudget('explore',renderTools);el('clear').addEventListener('click',()=>{el('n53-explore-budget').value='';Nabz53.syncBudget('explore')},true);el('filters-toggle').onclick=()=>")
a=rep(a,"const tie=(a,b)=>a.name.localeCompare(b.name,'fa',{numeric:true});","rows=rows.filter(r=>Nabz53.budgetMatch(r.x,'n53-article-budget'));Nabz53.syncBudget('article');const tie=(a,b)=>a.name.localeCompare(b.name,'fa',{numeric:true});")
a=rep(a,"(articleScope?1:0));\n const groups","(articleScope?1:0)+(by('n53-article-budget')?.value?1:0));\n const groups")
a=rep(a,"form.addEventListener('submit',e=>e.preventDefault());by('article-filter-apply')","form.insertAdjacentHTML('beforeend',Nabz53.budgetMarkup('article'));Nabz53.wireBudget('article',()=>renderDirectory());form.addEventListener('submit',e=>e.preventDefault());by('article-filter-apply')")
# Budget for the same selected product variant, never unknown/mixed offer units.
a=rep(a,"mpRisk='all',mpTab='sellers';","mpRisk='all',mpTab='sellers',mpBudget=null;")
a=rep(a,"mpRisk='all';mpTab='sellers';updateUrl(null);","mpRisk='all';mpTab='sellers';mpBudget=null;updateUrl(null);")
a=rep(a,"let rows=countryRows.filter(r=>riskMatch(r,mpRisk));","let rows=countryRows.filter(r=>riskMatch(r,mpRisk));const capValues=rows.map(r=>r.value).filter(x=>Number.isFinite(x)&&x>=0);const capMax=capValues.length?Math.max(...capValues):0;if(mpBudget!==null&&p.mode!=='other')rows=rows.filter(r=>Number.isFinite(r.value)&&r.value<=mpBudget);")
a=rep(a,"const body=mpTab==='sellers'?'<div class=\"mp-sellers-top\">","const capHTML=p.mode!=='other'&&capMax>0?'<div class=\"n53-surface n53-budget\"><label class=\"n53-range-wrap\"><span>سقف قیمت همین دوره / واحد</span><output id=\"mp-budget53-out\">'+(mpBudget===null?'بدون سقف':E(mpMoney(mpBudget)))+'</output><input type=\"range\" id=\"mp-budget53\" min=\"0\" max=\"'+capMax+'\" step=\"any\" value=\"'+(mpBudget===null?capMax:Math.min(capMax,mpBudget))+'\" aria-label=\"سقف قیمت پیشنهادهای همین گروه\"></label><button class=\"n53-btn\" type=\"button\" id=\"mp-budget53-reset\">برداشتن سقف</button></div>':'';\n  const body=mpTab==='sellers'?capHTML+'<div class=\"mp-sellers-top\">")
a=rep(a,"if(by('mp-order'))by('mp-order').value=mpSort;NabzVelin40.refresh();","if(by('mp-order'))by('mp-order').value=mpSort;const b53=by('mp-budget53');if(b53){b53.setAttribute('aria-valuetext',by('mp-budget53-out').textContent);b53.addEventListener('input',()=>{const t=Number(b53.value)>=Number(b53.max)?'بدون سقف':mpMoney(Number(b53.value));by('mp-budget53-out').textContent=t;b53.setAttribute('aria-valuetext',t)})}NabzVelin40.refresh();")
a=rep(a,"if(t.id==='mp-variant'){mpVariant=t.value;mpCountry='';mpURL()}if(t.id==='mp-country')mpCountry=t.value;if(t.id==='mp-order')mpSort=t.value;mpRender()","if(t.id==='mp-variant'){mpVariant=t.value;mpCountry='';mpBudget=null;mpURL()}if(t.id==='mp-country'){mpCountry=t.value;mpBudget=null}if(t.id==='mp-order')mpSort=t.value;if(t.id==='mp-budget53'){mpBudget=Number(t.value)>=Number(t.max)?null:Number(t.value);mpRender();by('mp-budget53')?.focus({preventScroll:true});return}mpRender()")
a=rep(a,"if(b.hasAttribute('data-mp-share')){","if(b.id==='mp-budget53-reset'){mpBudget=null;mpRender();by('mp-budget53')?.focus({preventScroll:true});return}if(b.hasAttribute('data-mp-share')){")
# Local bookmark changes first, transient visual removal; Undo never changes database records.
start=a.index('function toggleSave(id){');end=a.index('function saveButton(x)',start)
a=a[:start]+'''function toggleSave(id){
 const removing=bookmarks.has(id),savedView=active==='explore'&&$('#type').value==='saved';
 if(removing)bookmarks.delete(id);else bookmarks.add(id);
 write('saved',[...bookmarks]);
 const refresh=()=>{if(active==='explore'){if($('#type').value==='saved')renderTools();else document.querySelectorAll('[data-save]').forEach(b=>{if(b.dataset.save!==id)return;b.classList.toggle('saved',bookmarks.has(id));b.setAttribute('aria-pressed',String(bookmarks.has(id)));b.setAttribute('aria-label',bookmarks.has(id)?'حذف ذخیره':'ذخیره')})}syncSave()};
 if(removing){
   const b=[...document.querySelectorAll('#tool-grid [data-save]')].find(e=>e.dataset.save===id);
   if(savedView&&b&&!matchMedia('(prefers-reduced-motion: reduce)').matches){b.closest('article')?.classList.add('n53-removing');setTimeout(refresh,160)}else refresh();
   Nabz53.undo('از ذخیره‌ها حذف شد',()=>{bookmarks.add(id);write('saved',[...bookmarks]);refresh();toast('ذخیره بازگردانده شد')});
 }else{refresh();toast('ذخیره شد')}
}
'''+a[end:]
# Real offline retrieval, accessible pending / error. No sleeps for decorative loading.
start=a.index("function submit(q){q=String(q||'').trim().slice(0,500);");end=a.index('function open(){if(active){active.querySelector',start)
a=a[:start]+'''function submit(q){
 q=String(q||'').trim().slice(0,500);if(!q||!active||active.dataset.n53Busy==='true')return;
 const view=active,parsed=parse(q,selected),box=view.querySelector('.na15-messages'),send=view.querySelector('.na15-send'),input=view.querySelector('textarea');
 view.dataset.n53Busy='true';send.disabled=true;box.setAttribute('aria-busy','true');box.querySelector('.na15-empty')?.remove();
 const el=D.createElement('div');el.className='na15-user';el.textContent=q;box.append(el);
 const msg=D.createElement('div');msg.className='na15-assistant';msg.innerHTML='<div class="n53-processing" role="status" data-state="pending">'+Nabz53.orb()+'<span>در حال بررسی داده‌های محلی نبض…</span></div>';box.append(msg);input.value='';box.scrollTop=box.scrollHeight;
 const finish=()=>{if(active!==view)return;try{msg.innerHTML='<div class="na15-label"><span>✦</span> نبض · پاسخ از داده‌های ثبت‌شده</div>'+answer(q,parsed.country);history.push({q,country:parsed.country});history=history.slice(-14);saveStorage();while(box.children.length>28){box.firstElementChild.remove()}}catch(err){msg.innerHTML='<div class="n53-processing" role="status" data-state="error"><span>پردازش داده‌ها کامل نشد. پرسش را دوباره بفرستید.</span></div>';input.value=q}finally{view.dataset.n53Busy='false';send.disabled=false;box.setAttribute('aria-busy','false');el.scrollIntoView({block:'start',behavior:'auto'});input.focus({preventScroll:true})}};
 if(D.hidden)setTimeout(finish,0);else requestAnimationFrame(()=>setTimeout(finish,0));
}
'''+a[end:]
a+='\n;Nabz53.glass();\n'
put('app-v53.bundle.js',a)
put('styles-v53.bundle.css',read('styles-v48.bundle.css')+'\n'+own('components_v53.css'))
h=read('index.html').replace('app-v52.bundle.js','app-v53.bundle.js').replace('styles-v48.bundle.css?v=10.5.52','styles-v53.bundle.css?v=10.5.53').replace('sw-v52.js','sw-v53.js').replace('core-data-v52.json','core-data-v53.json').replace('?v=10.5.52','?v=10.5.53')
orb='<span class="n53-orb" aria-hidden="true">'+''.join('<i style="--n53-i:'+str(i)+'"></i>' for i in range(25))+'</span>'
h=rep(h,'<div id="nb33-meter" class="nb33-meter">','<div class="n53-processing" style="justify-content:center" aria-hidden="true">'+orb+'</div><div id="nb33-meter" class="nb33-meter">')
h=rep(h,'<label class="font-size-setting">اندازه متن','<label class="n53-switch"><span>جلوه شیشه‌ای سبک<small>در صورت سازگاری مرورگر؛ بدون WebGL</small></span><input id="n53-glass" type="checkbox" role="switch"></label><label class="font-size-setting">اندازه متن')
h=rep(h,'<span id="result-count"></span>','<span id="result-count" role="status" aria-live="polite"></span>')
h=rep(h,'<b id="articles-count"></b>','<b id="articles-count" role="status" aria-live="polite"></b>')
h=rep(h,'<section id="article-product-catalog" aria-label="بازار محصولات و مقایسه فروشندگان"></section>','<section id="article-product-catalog" aria-label="بازار محصولات و مقایسه فروشندگان"></section><a class="nabz-ai-access" href="ai/seller-quotes.html"><span>داشبورد استعلام قیمت فروشندگان</span><small>بازه، مدل، دوره و جدول</small></a>')
h=h.replace('راهنمای هوش مصنوعی · ۸ دی ۱۴۰۵','راهنمای هوش مصنوعی · داده‌های ثبت‌شده تا ۱۰ دی ۱۴۰۵')
put('index.html',h)
for suffix in ('','.gz'):
    src=p/('core-data-v52.json'+suffix);dst=p/('core-data-v53.json'+suffix)
    if src.exists():shutil.copyfile(src,dst)
    elif suffix:dst.write_bytes(gzip.compress((p/'core-data-v52.json').read_bytes(),mtime=0))
put('sw-v53.js',read('sw-v52.js').replace('nabz-assets-v52','nabz-assets-v53'))
# The public quote page is server-rendered, and the complete snapshot embedded for offline use.
q=read('ai/seller-quotes.html')
q=rep(q,'</style><main>','\n'+own('quotes_v53.css')+'\n</style><main>')
q=rep(q,'</header><h1>','<button id="n53-theme" type="button" aria-label="تغییر پوسته روشن یا تیره" aria-pressed="false">پوسته</button></header><h1>')
q=rep(q,'</form><p id="qcount"', '''<label>مدل<select id="n53-service"><option value="">همه مدل‌ها</option></select></label><label>حداقل تومان<input id="n53-qmin" inputmode="numeric" placeholder="بدون حداقل" type="text"></label><label>حداکثر تومان<input id="n53-qmax" inputmode="numeric" placeholder="بدون سقف" type="text"></label><label>سقف سریع <output id="n53-quote-range-value">بدون سقف</output><input id="n53-quote-range" type="range" min="0" max="20000000" step="250000" value="20000000" aria-label="سقف سریع قیمت؛ آخر بازه بدون سقف"></label><label class="n53-check"><input id="n53-qavailable" type="checkbox">فقط قیمت‌های قابل بررسی؛ منقضی و ناموجود حذف شوند</label></form><p id="n53-qerror" role="status" hidden>بازه باید عدد صحیح مثبت یا صفر باشد؛ حداقل از حداکثر بیشتر نباشد.</p><div class="n53-tools"><button id="n53-reset" type="button">بازنشانی فیلترها</button><button id="n53-view" type="button" aria-pressed="false">نمای جدول</button><a href="seller-quotes.html" download="nabz-seller-quotes-offline.html">دانلود آفلاین این داشبورد</a></div><p id="qcount"''')
chart='''<div class="n53-chart-grid" aria-label="تحلیل مشاهده‌های ثبت‌شده"><section><h2>ترکیب روش تحویل</h2><div class="n53-chart-summary"><div id="n53-donut" aria-hidden="true"><div><b id="n53-chart-total">—</b><small>مشاهده</small></div></div><div id="n53-legend" role="group" aria-label="فیلتر روش تحویل از نمودار"></div></div><small id="n53-chart-note"></small></section><section><h2>مقایسه قیمت هم‌شرایط</h2><div class="n53-kpis"><div><small>کمینه</small><b id="n53-low">—</b></div><div><small>بیشینه</small><b id="n53-high">—</b></div><div><small>اختلاف نسبت به کمینه</small><b id="n53-spread">—</b></div></div><p id="n53-price-note" role="status"></p><ul id="n53-bars" aria-label="نمودار قیمت پیشنهادهای هم‌شرایط"></ul></section></div><p id="n53-empty" role="status" hidden>نتیجه‌ای با این ترکیب پیدا نشد؛ فیلترها را تغییر دهید.</p><div id="n53-tablewrap" tabindex="0" aria-label="جدول قیمت؛ قابل پیمایش افقی" hidden><table id="n53-table"><thead><tr><th scope="col">مدل و فروشنده</th><th scope="col" id="n53-priceheading">قیمت کل دوره</th><th scope="col">تحویل</th><th scope="col">گارانتی</th><th scope="col">وضعیت / منبع</th></tr></thead><tbody id="n53-rows"></tbody></table></div>'''
q=rep(q,'<div id="quotes" style=',chart+'<div id="quotes" style=')
q=q.replace('<small>2026-12-31</small>','<small><time datetime="2026-12-31" title="2026-12-31">۱۰ دی ۱۴۰۵</time></small>')
data=json.loads((p/'api/v1/seller-quotes.json').read_text(encoding='utf-8'))
# JSON escape markup; user-provided data only.
embedded=json.dumps(data['results'],ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
qstart=q.index("<script>(()=>{const wrap=document.getElementById('quotes')")
qend=q.index('</script>',qstart)+len('</script>')
q=q[:qstart]+'<script type="application/json" id="n53-quote-data">'+embedded+'</script><script>'+own('quotes_v53.js')+'</script>'+q[qend:]
put('ai/seller-quotes.html',q)
# Preserve source data, update only release metadata from v52 to v53.
for file in (p/'api/v1').glob('*.json'):
    obj=json.loads(file.read_text(encoding='utf-8'))
    if isinstance(obj,dict) and obj.get('site_version')=='10.5.52':
        obj['site_version']='10.5.53';file.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print('V53 original components added; no external dependency, no edits to historical data or audio.')

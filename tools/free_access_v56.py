"""Dated, source-backed free access options and a separate index of prior observations."""
import csv,html
from pathlib import Path
from urllib.parse import urlparse
DATE='2027-01-01'
BASE='https://haj-amirreza.github.io/nabz-ai-guide/'
MODES={'basic':'بدون سقف ثابت برای قابلیت پایه','unspecified':'رایگان؛ سقف دقیق نامشخص','metered':'رایگان سهمیه‌دار','trial':'تریال / اعتبار آغازین','local':'اجرای محلی؛ بدون سهمیه سرور','previous':'سابقه؛ نیازمند بازبینی'}
ORDER={k:i for i,k in enumerate(MODES)}
WARN='رایگان بودن به معنی نامحدود بودن، امنیت، کیفیت یا دسترسی در همه کشورها نیست. شرایط منطقه، حساب، مدل و مجوز خروجی را بررسی کنید. هیچ ورود، پرداخت یا تراکنش آزمایش نشده.'
with Path(__file__).with_suffix('.tsv').open(encoding='utf-8',newline='') as f: FRESH=list(csv.DictReader(f,delimiter='\t'))
assert len(FRESH)==49 and len({r['id'] for r in FRESH})==len(FRESH)
assert all(r['mode'] in ORDER and urlparse(r['source']).scheme=='https' and urlparse(r['url']).scheme=='https' for r in FRESH)
def fresh_row(r):
    return dict(r,mode_label=MODES[r['mode']],observed=DATE,evidence_status='provider_published_not_runtime_tested',price_toman=0,price_basis='only the described free scope; actual service or hardware costs excluded',article_url=BASE+'?article='+r['id']+'#guide',risk='third' if r['region']=='ایران' else ('conditional' if r['mode']=='trial' else 'direct'))
def merge(d):
    by={x['id']:x for x in d['CATALOG']}
    added=0
    for raw in FRESH:
        r=fresh_row(raw);rid=r['id']
        detail=r['quota']+'؛ '+r['conditions']
        if rid in by:
            x=by[rid];x['freeAccess']=r
            x['desc']+=' آخرین بررسی دسترسی رایگان (۱ ژانویه ۲۰۲۷): '+detail
            if r['source'] not in [s[1] for s in x.get('sources',[]) if isinstance(s,(tuple,list)) and len(s)>1]:
                x.setdefault('sources',[]).append(['مستندات سهمیه رایگان · ۱ ژانویه',r['source']])
            if rid in ('deepseekchat','qwenchat','poe'):
                x['price']=r['quota'];x['date']='۱ ژانویه ۲۰۲۷'
        else:
            assert rid.startswith('free56-')
            method='local' if r['mode']=='local' else 'trial' if r['mode']=='trial' else 'risk' if r['region']=='ایران' else 'free'
            kind='market' if r['region']=='ایران' else 'official'
            x=dict(id=rid,name=r['name'],cat=r['category'],region=r['region'],method=method,kind=kind,price=r['quota'],amount=0 if r['mode']!='local' else None,unit='IRT',free=True,desc=detail,terms=WARN,steps=['صفحه رسمی را باز کنید و شرایط حساب و سهمیه را بررسی کنید.','از داده محرمانه و اطلاعات ورود در سرویس‌های واسطه استفاده نکنید.'],url=r['url'],sources=[['سند شرایط و سهمیه',r['source']]],checks=[1,1,1,0,0],reviews=[],img='api' if r['category']=='API و چت' else 'market',visual='تصویر مفهومی؛ سند خرید نیست',visualSource='',date='۱ ژانویه ۲۰۲۷',guideOnly=True,freeAccess=r)
            d['CATALOG'].append(x);added+=1
            d['RISK_DB']['profiles'][rid]=dict(level=r['risk'],reason='مستندات ارائه‌دهنده درباره دامنه رایگان؛ منطقه و عملکرد واقعی مستقل تأیید نشده.',action=WARN,caseCount=0,scamProbability=None)
    return added
def dataset(d):
    rows=[fresh_row(r) for r in FRESH]
    seen={r['id'] for r in rows}
    # Previous observations retain their original date and price. Do not silently renew expired/paid entries.
    exclude={'googlestudent','deeplindividual','codex','students','chatgptads','openaidatashare'}
    for x in d['CATALOG']:
        if x['id'] in seen or x['id'] in exclude or not x.get('free') or x.get('method')=='expired':continue
        if not x.get('url') or urlparse(x['url']).scheme!='https':continue
        rows.append(dict(id=x['id'],name=x['name'],category=x['cat'],region=x.get('region','جهانی'),mode='previous',mode_label=MODES['previous'],quota=x.get('price') or 'گزارش قدیمی؛ وضعیت فعلی نامشخص',conditions='سابقه دایرکتوری؛ رایگان بودن، تاریخ پایان و محدودیت را مجدداً از منبع بررسی کنید.',url=x['url'],source=x['url'],observed=x.get('date'),evidence_status='previous_record_recheck',price_toman=None,price_basis='historical_only',article_url=BASE+'?article='+x['id']+'#guide',risk=d['RISK_DB']['profiles'].get(x['id'],{}).get('level','unknown')))
    rows.sort(key=lambda r:(ORDER[r['mode']], 0 if r['region']=='ایران' else 1 if r['region']=='چین' else 2,r['name'].lower()))
    return rows
def body_html(rows):
    e=lambda s:html.escape(str(s or ''),quote=True)
    opt=lambda values:''.join('<option value="'+e(k)+'">'+e(v)+'</option>' for k,v in values)
    counts={k:sum(r['mode']==k for r in rows) for k in MODES}
    n=len(FRESH)
    s='<section><p>دسترسی رایگان واقعی با دسترسی اولیه یا نامحدود تبلیغاتی فرق دارد. '+e(WARN)+'</p><p><strong>'+str(n)+' مشاهده با بررسی مستندات ارائه‌دهنده در ۱ ژانویه ۲۰۲۷</strong> و '+str(len(rows)-n)+' سابقه دسته‌بندی‌شده برای بررسی مجدد. هیچ سرویس ابری را بی‌قیدوشرط نامحدود معرفی نمی‌کنیم.</p><p><a href="../api/v1/free-access.json">JSON / API</a> · <a href="../api/v1/free-access.csv">CSV</a> · <a href="free-offers.html">پیشنهادهای رسمی و مشروط</a></p><div class="grid">'+''.join('<div style="border:1px solid var(--line);border-radius:12px;padding:12px"><small>'+e(MODES[k])+'</small><h2>'+str(v)+'</h2></div>' for k,v in counts.items())+'</div></section>'
    s+='<section><h2>فیلتر دایرکتوری</h2><form id="freeFilters" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,160px),1fr));gap:10px"><label>نام یا کاربرد <input id="freeQuery" type="search" placeholder="DeepSeek، تصویر، تریال"></label><label>نوع دسترسی <select id="freeMode"><option value="">همه</option>'+opt(MODES.items())+'</select></label><label>دسته کاربردی <select id="freeCat"><option value="">همه</option>'+opt((v,v) for v in sorted({r['category'] for r in rows}))+'</select></label><label>کشور / منطقه <select id="freeRegion"><option value="">همه</option>'+opt((v,v) for v in sorted({r['region'] for r in rows}))+'</select></label><label><input id="freeFresh" type="checkbox">فقط بررسی تازه</label><button id="freeReset" type="reset">پاک کردن فیلترها</button></form><p id="freeCount" aria-live="polite">'+str(len(rows))+' مورد</p></section>'
    s+='<style>#freeFilters input:not([type=checkbox]),#freeFilters select,#freeReset{box-sizing:border-box;width:100%;font:inherit;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px}#freeCards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:10px}#freeCards article{margin:0;min-width:0}#freeCards article[hidden]{display:none!important}.free56-tag{font-size:.86em;color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:4px 7px;display:inline-block}#freeCards article[data-mode=basic] .free56-tag,#freeCards article[data-mode=local] .free56-tag{background:#147e6c;color:white}#freeCards article[data-mode=trial] .free56-tag{background:#a46114;color:white}#freeCards article[data-mode=previous] .free56-tag{opacity:.7}</style><div id="freeCards">'
    for r in rows:
        s+='<article data-id="'+e(r['id'])+'" data-mode="'+e(r['mode'])+'" data-cat="'+e(r['category'])+'" data-region="'+e(r['region'])+'"><span class="free56-tag">'+e(r['mode_label'])+'</span><h2>'+e(r['name'])+'</h2><p><small>'+e(r['region'])+' · '+e(r['category'])+'</small></p><p><strong>'+e(r['quota'])+'</strong></p><p>'+e(r['conditions'])+'</p><small>'+('تاریخ بررسی مستندات: ' if r['mode']!='previous' else 'تاریخ سابقه: ')+e(r['observed'])+'</small><p><a href="'+e(r['url'])+'">ورود به سرویس</a> · <a href="'+e(r['source'])+'">منبع</a> · <a href="'+e(r['article_url'])+'">پرونده نبض</a></p></article>'
    s+='</div><script>(()=>{const el=id=>document.getElementById(id),cards=Array.from(el("freeCards").children),norm=s=>s.toLowerCase().replace(/ي/g,"ی").replace(/ك/g,"ک").replace(/‌/g," ").trim();function filter(){let n=0;for(const c of cards){const ok=(!el("freeQuery").value||norm(c.textContent).includes(norm(el("freeQuery").value)))&&(!el("freeMode").value||c.dataset.mode===el("freeMode").value)&&(!el("freeCat").value||c.dataset.cat===el("freeCat").value)&&(!el("freeRegion").value||c.dataset.region===el("freeRegion").value)&&(!el("freeFresh").checked||c.dataset.mode!=="previous");c.hidden=!ok;if(ok)n++;}el("freeCount").textContent=n.toLocaleString("fa-IR")+" مورد";}el("freeFilters").addEventListener("input",filter);el("freeFilters").addEventListener("submit",e=>e.preventDefault());el("freeFilters").addEventListener("reset",()=>setTimeout(filter,0));filter();})();</script>'
    return s

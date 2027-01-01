"""Fresh cross-category benefits with eligibility and withdrawn offers, not shared accounts."""
from pathlib import Path
import csv,html
DATE='2027-01-02'
BASE='https://haj-amirreza.github.io/nabz-ai-guide/'
with Path(__file__).with_suffix('.tsv').open(encoding='utf-8',newline='') as f: ROWS=list(csv.DictReader(f,delimiter='\t'))
LABEL={'grant':'گرانت / اشتراک گزینشی','education':'اشتراک آموزشی','trial':'تریال','quota':'پلن رایگان سهمیه‌دار','credit':'اعتبار هدیه','referral':'دعوت','conditional':'آفر مشروط','closed':'غیرفعال یا محدودشده','lead':'سرنخ تأییدنشده'}
EV={'official':'مستند ارائه‌دهنده؛ دریافت شخصی تست نشده','relay':'ادعای اپراتور واسطه؛ هویت مدل و مجوز مستقل بررسی نشده','community':'گزارش/آگهی؛ نه تأیید موجودی یا دریافت'}
WARN='از ثبت‌نام تکراری، اشتراک یا فروش حساب و ارسال رمز، کد تأیید یا نشست حساب پرهیز کنید. شرایط کشور، سن، پرداخت بعد از تریال و مجوز خروجی را بررسی کنید. دریافت یا خرید آزمایش نشده.'
def dataset():
    return [dict(r,mode_label=LABEL[r['mode']],observed=DATE,evidence_label=EV[r['evidence']],article_url=BASE+'?article='+r['id']+'#guide',price_toman=0 if r['mode'] not in ('closed','lead','conditional') else None) for r in ROWS]
def merge(d):
    for r in dataset():
        market=r['evidence']!='official'
        mode=r['mode']
        risk='high' if market else 'conditional' if mode in ('trial','grant','education','conditional','credit','referral','closed') else 'direct'
        method='risk' if market else 'expired' if mode=='closed' else 'education' if mode=='education' else 'trial' if risk=='conditional' else 'free'
        x=dict(id=r['id'],name=r['name']+' · '+LABEL[mode],cat=r['category'],region=r['region'],method=method,kind='market' if market else 'official',price=r['benefit'],amount=r['price_toman'],unit='IRT',free=r['price_toman']==0 and not market,desc=r['conditions']+'؛ '+r['evidence_label'],terms=WARN,steps=['شرایط دریافت را در مرجع رسمی بررسی کنید.'] if not market else [],url=r['url'],sources=[['منبع',r['source']]],checks=[1,int(r['price_toman'] is not None),1,0,0],reviews=[],img='market' if market else 'api',visual='تصویر مفهومی؛ نه سند خرید',visualSource='',date='۱۲ دی ۱۴۰۵ · ۲ ژانویه ۲۰۲۷',guideOnly=True)
        d['CATALOG'].append(x);d['RISK_DB']['profiles'][r['id']]=dict(level=risk,reason=x['desc'],action=WARN,caseCount=0,scamProbability=None)
        d['LIVE_MARKET']['rows'].append(dict(seller=r['name'],service=r['name'],market=r['region'],plan=r['benefit'],price_toman=r['price_toman'],description=x['desc'],observed=DATE,source=r['source'],source_type=r['evidence'],status='unverified_lead' if market else 'closed_or_restricted' if mode=='closed' else 'documented_conditional',notes=WARN,articleKey=r['id'],price_unit_basis='stated_scope_only'))
    return len(ROWS)
def body_html():
    E=lambda x:html.escape(str(x or ''),quote=True)
    rows=dataset()
    cats=sorted({r['category'] for r in rows})
    opts=lambda a:''.join('<option value="'+E(k)+'">'+E(v)+'</option>' for k,v in a)
    s='<section><p>فرصت‌های واقعی حساب، تریال، اعتبار و API در دسته‌های مختلف؛ مواردی که دیگر رایگان نیستند و آگهی‌های مشکوک جدا علامت دارند.</p><p>'+E(WARN)+'</p><p><a href="../api/v1/free-opportunities.json">JSON</a> · <a href="../api/v1/free-opportunities.csv">CSV</a> · <a href="rewards.html">Redeem و دعوت</a> · <a href="free-access.html">دایرکتوری رایگان گسترده</a></p></section><section><label>جستجو <input type="search" id="oppQ"></label> <label>دسته <select id="oppCat"><option value="">همه</option>'+opts((x,x) for x in cats)+'</select></label> <label>نوع <select id="oppMode"><option value="">همه</option>'+opts(LABEL.items())+'</select></label> <label><input type="checkbox" id="oppOfficial"> فقط مستند رسمی</label><p id="oppCount" aria-live="polite">'+str(len(rows))+' مورد</p></section><div id="oppCards" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:10px">'
    for r in rows:
        s+='<article data-category="'+E(r['category'])+'" data-mode="'+E(r['mode'])+'" data-evidence="'+E(r['evidence'])+'"><small>'+E(r['category'])+' · '+E(r['region'])+' · '+E(r['mode_label'])+'</small><h2>'+E(r['name'])+'</h2><p><strong>'+E(r['benefit'])+'</strong></p><p>'+E(r['conditions'])+'</p><p>'+E(r['evidence_label'])+'</p><p><a href="'+E(r['source'])+'">منبع</a> · <a href="'+E(r['url'])+'">صفحهٔ دریافت</a> · <a href="'+E(r['article_url'])+'">پرونده نبض</a></p></article>'
    s+='</div><script>(()=>{let q=document.querySelector("#oppQ"),c=document.querySelector("#oppCat"),m=document.querySelector("#oppMode"),o=document.querySelector("#oppOfficial"),n=document.querySelector("#oppCount"),a=[...document.querySelector("#oppCards").children];function f(){let count=0;for(let x of a){x.hidden=!!((q.value&&!x.textContent.toLowerCase().includes(q.value.toLowerCase()))||(c.value&&c.value!==x.dataset.category)||(m.value&&m.value!==x.dataset.mode)||(o.checked&&x.dataset.evidence!=="official"));if(!x.hidden)count++}n.textContent=count.toLocaleString("fa-IR")+" مورد"}for(let x of [q,c,m,o])x.addEventListener("input",f)})();</script>'
    return s

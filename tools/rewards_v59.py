"""Dated redemption routes. A lead is not an endorsement or successful redemption."""
from pathlib import Path
import csv,html
DATE='2027-01-01'
with Path(__file__).with_suffix('.tsv').open(encoding='utf-8',newline='') as f: ROWS=list(csv.DictReader(f,delimiter='\t'))
LABEL={'weekly':'سهمیه پایه / دوره‌ای','referral':'دعوت واقعی','redeem':'کد / هدیه / ریدیم','top_up':'شارژ مستقیم','subscription':'اشتراک پولی','trial':'تریال / بسته شروع','conditional':'مزیت مشروط','third_party':'واسطه؛ ریسک بالا'}
EVIDENCE={'official':'مستند رسمی؛ صلاحیت حساب بررسی نشده','community':'گزارش کاربران؛ نتیجه فعلی تأیید نشده','third_party':'آگهی واسطه؛ مجوز و تحویل مستقل تأیید نشده'}
WARN='فقط برای حساب و کشور واجد شرایط، طبق شرایط ارائه‌دهنده. از ثبت‌نام تکراری، خرید یا فروش دعوت و ارسال رمز، کد تأیید یا نشست حساب خودداری کنید. هیچ دریافت یا خریدی آزمایش نشده.'
def dataset():
    return [dict(r,mode_label=LABEL[r['mode']],price_toman=int(r['price_toman']) if r['price_toman'] else None,observed=DATE,evidence_label=EVIDENCE[r['evidence']],article_url='https://haj-amirreza.github.io/nabz-ai-guide/?article='+r['id']+'#guide') for r in ROWS]
def merge(d):
    for r in dataset():
        market=r['evidence']!='official'; official=r['evidence']=='official'; price=r['price_toman']; risk='high' if r['evidence']=='third_party' else 'conditional' if not official or r['mode'] in ('trial','referral','redeem','conditional') else 'direct'
        detail=r['conditions']+' '+r['evidence_label']
        x=dict(id=r['id'],name=r['service']+' · '+r['seller']+' · '+LABEL[r['mode']],cat='بازار و اعتبارسنجی' if market else 'آفر و اعتبار',region=r['region'],method='risk' if market else 'trial' if risk=='conditional' else 'free' if price==0 else 'paid',kind='market' if market else 'official',price=r['benefit'],amount=price,unit='IRT',free=price==0 and official,desc=detail,terms=WARN,steps=['شرایط و موجودی را از صفحه اصلی بررسی کنید.'] if official else [],url=r['url'],sources=[['منبع ثبت‌شده',r['source']]],checks=[1,int(price is not None),1,0,0],reviews=[],img='market' if market else 'api',visual='تصویر مفهومی؛ نه سند خرید',visualSource='',date='۱۱ دی ۱۴۰۵ · ۱ ژانویه ۲۰۲۷',guideOnly=True)
        d['CATALOG'].append(x)
        d['RISK_DB']['profiles'][r['id']]=dict(level=risk,reason=detail,action=WARN,caseCount=0,scamProbability=None)
        d['LIVE_MARKET']['rows'].append(dict(seller=r['seller'],service=r['service'],market=r['region'],plan=r['benefit'],price_toman=price,description=detail,observed=DATE,source=r['source'],source_type=r['evidence'],status='unverified_third_party' if r['evidence']=='third_party' else 'community_report' if market else 'conditional_offer' if risk=='conditional' else 'official_documented',notes=WARN,authorization='not_verified' if market else 'official_source' if official else 'not_verified',articleKey=r['id'],price_unit_basis='stated_scope_only'))
    return len(ROWS)
def body_html():
    e=lambda s:html.escape(str(s),quote=True)
    rows=dataset()
    s='<section><p>'+e(WARN)+'</p><p>تفکیک مبلغ خرید از مقدار هدیه؛ ربات‌ها و آگهی‌ها در بخش پرریسک هستند.</p><p><a href="../api/v1/rewards.json">JSON</a> · <a href="../api/v1/rewards.csv">CSV</a></p><label>جستجو <input type="search" id="rewardQ" placeholder="Muse، ChatGPT، توکن"></label> <label>روش <select id="rewardMode"><option value="">همه</option>'+''.join('<option value="'+e(k)+'">'+e(v)+'</option>' for k,v in LABEL.items())+'</select></label><p id="rewardN" aria-live="polite">'+str(len(rows))+' مورد</p></section><div id="rewardCards">'
    for r in rows:
        s+='<article data-mode="'+e(r['mode'])+'"><small>'+e(r['evidence_label'])+' · '+e(r['region'])+'</small><h2>'+e(r['service'])+' · '+e(r['seller'])+'</h2><p><strong>'+e(r['benefit'])+'</strong></p><p>'+e(r['conditions'])+'</p><p>قیمت: '+(f"{r['price_toman']:,} تومان" if r['price_toman'] is not None else 'به شرایط حساب/پیشنهاد وابسته')+'</p><p><a href="'+e(r['source'])+'">منبع</a> · <a href="'+e(r['url'])+'">نشانی سرویس</a> · <a href="'+e(r['article_url'])+'">پرونده نبض</a></p></article>'
    s+='</div><script>(()=>{const q=document.querySelector("#rewardQ"),m=document.querySelector("#rewardMode"),n=document.querySelector("#rewardN"),a=[...document.querySelector("#rewardCards").children];function f(){let c=0;for(const x of a){x.hidden=!!((q.value&&!x.textContent.toLowerCase().includes(q.value.toLowerCase()))||(m.value&&x.dataset.mode!==m.value));if(!x.hidden)c++}n.textContent=c.toLocaleString("fa-IR")+" مورد"}q.addEventListener("input",f);m.addEventListener("change",f)})();</script>'
    return s

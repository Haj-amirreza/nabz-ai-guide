"""Nabz v10.5.46 public read-only data export, static HTML, RSS and local MCP.
Produces all public data from the same curated core used by the UI. External
model price snapshots have independent provenance; no external data overwrites
the curated catalog. Never crawl private conversations or account-specific data.
"""
import argparse, csv, gzip, hashlib, html, io, json, math, re, shutil, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from decimal import Decimal, InvalidOperation
from email.utils import format_datetime
AP=argparse.ArgumentParser()
AP.add_argument('dist',nargs='?',default='dist')
AP.add_argument('--refresh-external',action='store_true')
AP.add_argument('--external-required',action='store_true')
AP.add_argument('--expand-activation',action='store_true')
AP.add_argument('--seller-quotes',action='store_true')
AP.add_argument('--rayka-ad',action='store_true')
AP.add_argument('--aisubs',action='store_true')
AP.add_argument('--seller-ads',action='store_true')
AP.add_argument('--free-directory',action='store_true')
AP.add_argument('--rayka-refresh',action='store_true')
AP.add_argument('--market-refresh',action='store_true')
AP.add_argument('--rewards-directory',action='store_true')
AP.add_argument('--free-opportunities',action='store_true')
AP.add_argument('--market-refresh-next',action='store_true')
A=AP.parse_args(); P=Path(A.dist); BASE='https://haj-amirreza.github.io/nabz-ai-guide/'; VERSION='10.5.61' if A.market_refresh_next else '10.5.60' if A.free_opportunities else '10.5.59' if A.rewards_directory else '10.5.58' if A.market_refresh else '10.5.57' if A.rayka_refresh else '10.5.56' if A.free_directory else '10.5.55' if A.seller_ads else '10.5.54' if A.aisubs else '10.5.52' if A.rayka_ad else '10.5.51' if A.seller_quotes else '10.5.50' if A.expand_activation else '10.5.49'; EDITION='2026-12-30T13:03:00Z'; NOW=datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
API=P/'api/v1'; AI=P/'ai'; API.mkdir(parents=True,exist_ok=True); AI.mkdir(exist_ok=True)
def write_json(path,x):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n',encoding='utf-8')
def public_url(v):
    if not isinstance(v,str):return None
    try:
        u=urllib.parse.urlsplit(v)
        if u.scheme!='https' or not u.hostname or u.username or u.password:return None
        if u.hostname in ('drive.google.com','docs.google.com') or (u.hostname in ('chatgpt.com','chat.openai.com') and u.path.startswith(('/c/','/g/'))):return None
        q=urllib.parse.parse_qsl(u.query,keep_blank_values=True); q=[(k,v) for k,v in q if not re.search(r'^(ref|referral|ref_code|utm_.*|access_token|token|key|api_key|auth|password|session)$',k,re.I)]
        if len(q)!=len(urllib.parse.parse_qsl(u.query,keep_blank_values=True)):return urllib.parse.urlunsplit((u.scheme,u.netloc,u.path,urllib.parse.urlencode(q),u.fragment))
        return v
    except ValueError:return None
def cleaned(o,fields):
    r={}
    for k in fields:
        if k not in o:continue
        v=o[k]
        if k in ('url','source','link'):v=public_url(v)
        r[k]=v
    return r
def sources(x):
    out=[]
    for y in x or []:
        if isinstance(y,(tuple,list)) and len(y)>=2:label,url=y[0],y[1]
        elif isinstance(y,dict):label,url=y.get('label','منبع'),y.get('url')
        else:label,url='منبع',y
        u=public_url(url)
        if u:out.append({'label':label,'url':u})
    return out
def safe_reviews(x):
    result=[]
    for y in x or []:
        if not isinstance(y,dict) or not public_url(y.get('url')) or 'مالک پروژه' in str(y.get('platform','')):continue
        result.append(cleaned(y,['platform','summary','url','rating','count','positive','negative','scope','metric','date']))
    return result
def dat(name,rows,asof,notice=''):
    o={'schema_version':'1.0','dataset':name,'site_version':VERSION,'source_data_as_of':asof,'count':len(rows),'notice':notice,'results':rows}
    write_json(API/(name+'.json'),o);return o
def csv_export(name,rows,fields):
    with (API/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader()
        for row in rows:
            def cell(v):
                if isinstance(v,(dict,list)):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
                # Spreadsheet injection prevention for text beginning with formula operators.
                if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')):return "'"+v
                return v
            w.writerow({k:cell(row.get(k)) for k in fields})
d=json.loads((P/'core-data-v40.json').read_text(encoding='utf-8'))
from free_offer_v49 import merge as merge_free_offers
free_count=merge_free_offers(d)
activation_count=0
if A.expand_activation:
    from activation_offers_v50 import merge as merge_activation, EXTRA_SOURCES, RELATED_IDS
    activation_count=merge_activation(d)
quote_count=0
if A.seller_quotes:
    assert A.expand_activation
    from seller_quotes_v51 import DATA as BASE_QUOTES,merge as merge_quotes,dataset as quote_dataset
    quote_input=BASE_QUOTES+json.loads(Path(__file__).with_name('rayka_ad_v52.json').read_text(encoding='utf-8')) if A.rayka_ad else BASE_QUOTES
    if A.seller_ads:
        assert A.aisubs and A.rayka_ad
        quote_input=quote_input+json.loads(Path(__file__).with_name('seller_ads_v55.json').read_text(encoding='utf-8'))
    if A.rayka_refresh:
        assert A.free_directory
        quote_input=[dict(r,status_override='quote_expired_recheck',notes=r['notes']+'؛ در ۱ ژانویه ربات محصول فعال ChatGPT نداشت؛ قیمت قدیمی و نیازمند استعلام.') if r['id']=='quote52-rayka-business-seat' else r for r in quote_input]
        quote_input+=json.loads(Path(__file__).with_name('rayka_quotes_v57.json').read_text(encoding='utf-8'))
    if A.market_refresh:
        assert A.rayka_refresh
        quote_input+=json.loads(Path(__file__).with_name('seller_refresh_v58.json').read_text(encoding='utf-8'))
    if A.market_refresh_next:
        assert A.free_opportunities
        quote_input+=json.loads(Path(__file__).with_name('seller_refresh_v61.json').read_text(encoding='utf-8'))
    quote_count=merge_quotes(d,quote_input)
    if A.rayka_refresh:
        for profile in d['LIVE_MARKET']['profiles']:
            if profile['seller']=='رایکا Rayka Net':
                profile['sources']=list(dict.fromkeys(profile.get('sources',[])+['https://t.me/MyRaykaBot','https://t.me/Rayka_Official','https://t.me/Rayka_Net']))
                profile['review']='کانال فروشنده قیمت تاریخی و گارانتی ادعایی دارد؛ ۱ ژانویه ربات هر دو دسته ChatGPT و Gemini را ناموجود نشان داد؛ هیچ خرید یا مجوز مستقل بررسی نشده.'
aisubs_catalog=aisubs_offers=0
if A.aisubs:
    assert A.rayka_ad and A.seller_quotes
    from aisubs_market_v54 import merge as merge_aisubs,dataset as aisubs_dataset,STATS as AISUBS_STATS,body_html as aisubs_html
    aisubs_catalog,aisubs_offers=merge_aisubs(d)
free_directory_added=0
if A.free_directory:
    assert A.seller_ads
    from free_access_v56 import merge as merge_free_directory, dataset as free_directory_dataset, body_html as free_dir_html
    free_directory_added=merge_free_directory(d)
reward_count=0
if A.rewards_directory:
    assert A.market_refresh
    from rewards_v59 import merge as merge_rewards, dataset as reward_dataset, body_html as reward_html
    reward_count=merge_rewards(d)
opp_count=0
if A.free_opportunities:
    assert A.rewards_directory
    from opportunities_v60 import merge as merge_opp,dataset as opp_dataset,body_html as opp_html
    opp_count=merge_opp(d)
    for x in d['CATALOG']:
        if x['id']=='ideogram':
            x['desc']+=' به‌روزرسانی ۲ ژانویه ۲۰۲۷: حساب‌های تازه بدون Creator Badge معمولاً اعتبار صفر دارند؛ سهمیه هفتگی فقط برای افراد واجد شرایط. داده قبلی تاریخی است.'
            x['price']='حساب تازه بدون اعتبار رایگان؛ سهمیه محدود برای واجد شرایط'
            x['amount']=None;x['free']=False;x['date']='۲ ژانویه ۲۰۲۷';x.setdefault('sources',[]).append(['شرایط جدید','https://docs.ideogram.ai/help/frequently-asked-questions'])
            if 'freeAccess' in x:x['freeAccess'].update(mode='previous',quota=x['price'],observed='2027-01-02',evidence_status='restricted_new_accounts',source='https://docs.ideogram.ai/help/frequently-asked-questions',price_toman=None)
# Source-verified sixth Jarvis pack, explicitly not a metered model input/output tariff.
jarvis=d['LIVE_MARKET']['rows']
if not any(r.get('seller')=='جارویس' and r.get('price_toman')==127270000 for r in jarvis):
    jarvis.append({'seller':'جارویس','service':'جارویس Jarvis','plan':'اینترپرایس · 1 میلیارد توکن پایه · 180 روز · ۱۵٪ کش‌بک اعلامی','price_toman':127270000,'observed':'2026-12-30','market':'ایران','source':'https://jarvis.you/pricing','status':'local_provider_advertised_price','articleKey':'jarvis-api','authorization':'not_verified','notes':'مدت اعتبار ۱۸۰ روز؛ ۱ میلیارد توکن پایه و ۱۵۰ میلیون توکن کش‌بک اعلامی (مجموع مؤثر ۱.۱۵ میلیارد). مدل‌های مجاز متفاوت‌اند؛ توکن ممکن است منقضی شود. خرید و مجوز ارائه‌دهندگان مستقل تأیید نشده است.'})
for x in d['CATALOG']:
    if x['id']=='jarvis-api' and 'اینترپرایس' not in x['desc']:
        x['desc']+=' اینترپرایس ۱۲۷٬۲۷۰٬۰۰۰ تومان (۱ میلیارد توکن پایه، ۱۸۰ روز؛ ۱۵٪ کش‌بک اعلامی).'
# Keep the original data dates visible; do not make all observations look fresh.
raw=json.dumps(d,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf-8')
(P/'core-data-v46.json').write_bytes(raw)
(P/'core-data-v46.json.gz').write_bytes(gzip.compress(raw,compresslevel=9,mtime=0))
risk=d['RISK_DB']['profiles']
criteria=['منبع/هویت','قیمت و واحد','شرایط','شواهد بیرونی','اطلاعات تکمیلی']
records=[]; ids=set()
for x in d['CATALOG']:
    rid=x['id'];assert rid and rid not in ids;ids.add(rid)
    r=risk.get(rid,{})
    check=[bool(i) for i in x.get('checks',[])]
    ev={'completed':sum(check),'total':len(check),'percent':round(100*sum(check)/len(check)) if check else None,'flags':check,'definition':'Evidence completeness, not probability of safety or payment success.'}
    record={'id':rid,'name':x['name'],'category':x.get('cat'),'regions':str(x.get('region') or 'جهانی').split(' / '),'price':x.get('price'),'amount':x.get('amount'),'currency':x.get('unit'),'free':bool(x.get('free')),'kind':x.get('kind'),'method':x.get('method'),'description':x.get('desc'),'terms':x.get('terms'),'access_steps':x.get('steps',[]) if x.get('kind')=='official' else [],'observed_raw':x.get('date'),'risk':{'level':r.get('level','unknown'),'reason':r.get('reason'),'advice':r.get('action')},'evidence':ev,'reviews':safe_reviews(x.get('reviews')),'source_url':public_url(x.get('url')),'sources':sources(x.get('sources')),'article_url':BASE+'?article='+urllib.parse.quote(rid,safe='')+'#guide'}
    if x.get('activationSourceType'):record['activation_source_type']=x['activationSourceType']
    if x.get('guideOnly'):record['guide_only']=True
    if x.get('quoteSourceType'):record['quote_source_type']=x['quoteSourceType']
    if x.get('freeAccess'):record['free_access']=x['freeAccess']
    records.append(record)
    if re.fullmatch('[a-zA-Z0-9_-]+',rid):write_json(API/'records'/(rid+'.json'),record)
cat=dat('catalog',records,'Per-record observed_raw','Price claims must be checked at source. Free/conditional does not imply eligibility. Evidence is not a scam probability.')
offers=[]
taxes={'tax_percent','estimated_total_with_tax_toman'}
for x in jarvis:
    # Preserve public plan and native price fields. No internal comments, personal endorsement or login data.
    f=['seller','service','plan','description','market','status','observed','source','source_type','source_verified_only','authorization','guarantee','stock','notes','display_price','price_unit_basis','route','delivery_mode','period_days','advertised_on','reference_price_inr','app_rating','app_rating_count_approx','articleKey']
    f+=sorted(k for k in x if k.startswith('price_') or k in taxes)
    z=cleaned(x,f)
    if z.get('articleKey'):z['article_url']=BASE+'?article='+urllib.parse.quote(str(z['articleKey']),safe='')+'#guide'
    offers.append(z)
off=dat('offers',offers,'Per-record observed','Seller advertisement, official offer, historical or unavailable status are not interchangeable. No transaction verified; preserve period and currency.')
gpufields=['provider','market','gpu','vram_gb','gpu_count','hourly_price','hourly_max_price','currency','billing_type','availability','source','observed','notes','vcpu','ram_gb','storage_gb','location','estimated_toman_per_hour','estimated_toman_per_gpu_hour','review_rating','review_count']
gpu=dat('gpu',[cleaned(x,gpufields) for x in d['GPU_HOURLY']['rows']],d['GPU_HOURLY']['as_of'],'Native hourly rate; converted values are historic estimates. Compare identical GPU, billing basis and machine configuration.')
methods=[dict(zip(('id','title','description','caution'),x)) for x in d['RISK_DB']['methods']]
meth=dat('methods',methods,d['RISK_DB']['asOf'],'General access and risk guidance; do not bypass terms or country eligibility.')
cases=dat('risk-cases',[cleaned(x,['id','kind','description','url','date','scope','link']) for x in d['RISK_DB']['cases']],d['RISK_DB']['asOf'],'Reported cases are contextual and not a statistical probability.')
iran=json.loads((P/'iran-v7.json').read_text(encoding='utf-8'))
irrows=[]
for x in iran['providers']:
    z=cleaned(x,['id','name','kind','price','bonus','risk','reason','evidence','comments']);z['sources']=sources(x.get('sources'));irrows.append(z)
ir=dat('iran-providers',irrows,iran.get('asof'),'Four evidence indicators; not likelihood of safe payment.')
prov=[]
for x in d['LIVE_MARKET']['profiles']:
    z=cleaned(x,['seller','market','risk','review','terms','rating','count','positive','negative','distribution','source_type','price_access','articleKey']);z['sources']=sources(x.get('sources'));prov.append(z)
providers=dat('seller-profiles',prov,d['LIVE_MARKET']['asOf'],'Third-party authorization and actual purchase are not inferred from ads or reviews.')
csv_export('catalog',records,['id','name','category','regions','price','amount','currency','free','kind','method','observed_raw','risk','evidence','source_url','article_url'])
csv_export('offers',offers,sorted(set().union(*(x.keys() for x in offers))))
csv_export('gpu',gpu['results'],gpufields)
refs=[
 {'id':'models-dev','name':'Models.dev','site':'https://models.dev/','repo':'https://github.com/anomalyco/models.dev','api':'https://models.dev/api.json','snapshot':'external/models-dev.json','scope':'مشخصات مدل، ارائه‌دهنده و نرخ API؛ مبالغ متنی به دلار/میلیون توکن','mode':'daily snapshot; public API'},
 {'id':'openrouter','name':'OpenRouter','site':'https://openrouter.ai/models','api':'https://openrouter.ai/api/v1/models','docs':'https://openrouter.ai/docs/api_reference/models','snapshot':'external/openrouter.json','scope':'مدل‌های عرضه‌شده در OpenRouter؛ نرخ توکنی همان سرویس، نه کل بازار','mode':'daily snapshot; public API'},
 {'id':'litellm','name':'LiteLLM pricing map','site':'https://docs.litellm.ai/','repo':'https://github.com/BerriAI/litellm/blob/main/model_prices_and_context_window.json','api':'https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json','scope':'نرخ و پنجره زمینه برای برآورد هزینه؛ منبع تطبیق','mode':'source link; not imported'},
 {'id':'genai-prices','name':'Pydantic GenAI Prices','site':'https://github.com/pydantic/genai-prices','repo':'https://github.com/pydantic/genai-prices','scope':'محاسبه هزینه مصرف؛ تخمین نه فاکتور','mode':'source link; not imported'},
 {'id':'artificial-analysis','name':'Artificial Analysis','site':'https://artificialanalysis.ai/data-api','scope':'بنچمارک کیفیت/سرعت و داده قیمت؛ دسترسی API تابع شرایط و کلید','mode':'source link; not imported'},
 {'id':'ai-api-pricing','name':'AI API Pricing Data','site':'https://github.com/aicostbudget/ai-api-pricing-data','repo':'https://github.com/aicostbudget/ai-api-pricing-data','scope':'دیتابیس نرخ با منبع و تاریخ؛ JSON، CSV و MCP؛ تطبیق با قیمت رسمی','mode':'source link; not imported'},
 {'id':'token-canopy','name':'TokenCanopy Price History','site':'https://github.com/tokencanopy/price','repo':'https://github.com/tokencanopy/price','scope':'سوابق تغییر نرخ API بر مبنای OpenRouter؛ منبع مستقل فروشندگان نیست','mode':'source link; not imported'},
 {'id':'llm-price-index','name':'LLM Price Index','site':'https://github.com/moutsea/llm-price-index','repo':'https://github.com/moutsea/llm-price-index','scope':'مقایسه نرمال‌شده نرخ API از LiteLLM؛ منبع ثانویه','mode':'source link; not imported'},
 {'id':'hormouz','name':'هرمز','site':'https://hormouz.net/','docs':'https://docs.hormouz.net/reference/billing','scope':'تعرفه پولی بر اساس مصرف؛ منشأ و مجوز مستقل بررسی شود','mode':'Nabz curated source'},
 {'id':'jarvis','name':'جارویس','site':'https://jarvis.you/pricing','scope':'بسته‌های پیش‌پرداختی توکن با مدت اعتبار؛ نرخ مدل‌های مجاز متفاوت','mode':'Nabz curated source'}
]
if A.expand_activation: refs+=EXTRA_SOURCES
src=dat('sources',refs,'2026-12-31' if A.expand_activation else '2026-12-30','External data remains separate from curated evidence. Source links are not endorsements.')
def fetch_json(url):
    r=urllib.request.Request(url,headers={'User-Agent':'Nabz-Public-Data/1.0','Accept':'application/json'})
    with urllib.request.urlopen(r,timeout=45) as f:b=f.read(20*1024*1024+1)
    if len(b)>20*1024*1024:raise ValueError('upstream size')
    return json.loads(b)
def nval(v,scale=1):
    if isinstance(v,bool) or v is None or v=='':return None
    try:
        n=Decimal(str(v))*scale
        return float(n) if n.is_finite() and n>=0 and n<Decimal('1000000000') else None
    except (InvalidOperation,ValueError,TypeError):return None
def openrouter(raw):
    rows=[]
    for m in raw['data']:
        p=m.get('pricing') or {};arch=m.get('architecture') or {}; mid=m.get('id')
        if not isinstance(mid,str) or not mid:continue
        rows.append({'id':mid,'name':m.get('name'),'provider':'OpenRouter','context_tokens':m.get('context_length'),'modalities':arch.get('input_modalities'),'input_usd_per_million':nval(p.get('prompt'),1000000),'output_usd_per_million':nval(p.get('completion'),1000000),'cache_read_usd_per_million':nval(p.get('input_cache_read'),1000000),'source_url':'https://openrouter.ai/'+urllib.parse.quote(mid,safe='/'),'is_open_weight':m.get('is_open_weight'),'expiration_date':m.get('expiration_date')})
    return rows
def modelsdev(raw):
    rows=[]
    for pid,p in raw.items():
        if not isinstance(p,dict):continue
        for mid,m in (p.get('models') or {}).items():
            if not isinstance(m,dict):continue
            c=m.get('cost') or {};lim=m.get('limit') or {};modal=m.get('modalities') or {};text_rate='text' in (modal.get('input') or []) and 'text' in (modal.get('output') or [])
            rows.append({'id':pid+'/'+mid,'model':mid,'name':m.get('name'),'canonical_id':m.get('canonical_model_id'),'provider':p.get('name') or pid,'provider_id':pid,'context_tokens':lim.get('context'),'output_tokens':lim.get('output'),'input_usd_per_million':nval(c.get('input')) if text_rate else None,'output_usd_per_million':nval(c.get('output')) if text_rate else None,'cache_read_usd_per_million':nval(c.get('cache_read')) if text_rate else None,'modalities':modal,'status':m.get('status'),'model_updated':m.get('last_updated'),'source_url':public_url(p.get('doc')) or 'https://models.dev/'})
    return rows
external={}
for name,url,parse,basis in [('openrouter','https://openrouter.ai/api/v1/models',openrouter,'USD per 1M tokens: converted from per-token API rates; special modalities, taxes and other pricing dimensions omitted.'),('models-dev','https://models.dev/api.json',modelsdev,'USD per 1M text tokens as reported by Models.dev; tiers and non-text pricing may differ.')]:
    filename=API/'external'/(name+'.json')
    try:
        if not A.refresh_external and filename.exists():
            obj=json.loads(filename.read_text());external[name]=obj;continue
        if not A.refresh_external:raise ValueError('refresh not requested')
        rows=parse(fetch_json(url));assert len(rows)>=50,'upstream unexpectedly small'
        rows.sort(key=lambda r:r['id'])
        obj={'schema_version':'1.0','source':url,'retrieved_at':NOW,'status':'ok','price_basis':basis,'count':len(rows),'notice':'External source snapshot, not an independent Nabz verification. Zero is published zero; null means unknown or omitted. Availability and terms vary.','results':rows}
    except Exception as e:
        if A.external_required:raise
        if filename.exists():
            obj=json.loads(filename.read_text());obj['status']='stale';obj['last_attempt_at']=NOW
        else:obj={'schema_version':'1.0','source':url,'retrieved_at':None,'status':'unavailable','price_basis':basis,'count':0,'results':[]}
        print(name,'external snapshot unavailable',type(e).__name__)
    if name=='models-dev':obj['license']='MIT';obj['license_notice']=BASE+'api/v1/external/LICENSE-models-dev.txt'
    write_json(filename,obj);external[name]=obj
shutil.copyfile(Path(__file__).with_name('LICENSE-models-dev.txt'),API/'external/LICENSE-models-dev.txt')
free_records=[r for r in records if r['id'].startswith('freeoffer-') or r['id'] in ('revolutgo','indiago')]
free_offers=dat('free-offers',free_records,'2026-12-31','Official account offers and partner trials, historical offers, Iranian seller observations and international card-provider limitations. No purchase tested. Fees are not subscription prices.')
csv_export('free-offers',free_records,['id','name','regions','price','amount','currency','kind','method','observed_raw','risk','evidence','source_url','sources','article_url'])
datasets=[cat,off,gpu,meth,cases,ir,providers,src,free_offers]
if A.expand_activation:
    activation_records=[r for r in records if r['id'].startswith(('activation-','freeoffer-')) or r['id'] in RELATED_IDS]
    activation_records.sort(key=lambda r: 0 if r['kind']=='market' and 'ایران' in r['regions'] else 1 if r['kind']=='market' and 'چین' in r['regions'] else 2 if r['kind']=='market' else 4 if r['method']=='expired' else 3)
    activation=dat('activation-offers',activation_records,'Per-record observed_raw','Official trials and partner offers, paid discounts, historical and unverified activation ads, and marketplace comparison sources. Iran then China then international. No purchase was tested. Do not compare activation fees with subscription prices.')
    csv_export('activation-offers',activation_records,['id','name','regions','price','amount','currency','kind','method','observed_raw','risk','evidence','source_url','sources','article_url'])
    datasets.append(activation)
if A.seller_quotes:
    quotes=dat('seller-quotes',quote_dataset(quote_input),'2027-01-02' if A.market_refresh_next else '2027-01-01' if A.seller_ads else '2026-12-31','Dated seller catalog and quotation observations. Business links identify sellers, not published evidence of private quotes. Prices cover stated period; null means unknown. Quote expired or unavailable is not current inventory. No purchase or authorization verified.')
    csv_export('seller-quotes',quotes['results'],['id','seller','service','price_toman','period_days','delivery','delivery_label','guarantee','stock','status','risk','source_type','source_label','source','observed','advertised_on','notes','article_url','market','price_native','price_native_currency','fx_toman_per_unit','fx_observed','price_basis'])
    datasets.append(quotes)
    if A.market_refresh:
        coverage=dat('market-refresh-coverage',json.loads(Path(__file__).with_name('market_coverage_v61.json' if A.market_refresh_next else 'market_coverage_v58.json').read_text(encoding='utf-8')),'2027-01-02' if A.market_refresh_next else '2027-01-01','Coverage ledger: fresh, historical, partial, or pending; not live full market coverage.')
        datasets.append(coverage)
if A.aisubs:
    aisubs=dat('aisubs-market',aisubs_dataset(),'2026-12-31','Telegram bot menu prices and self-reported seller stats. No key, usage, model identity, independent sales or authorization verification. Token package is not metered official API pricing.')
    aisubs['seller_stats']=AISUBS_STATS
    write_json(API/'aisubs-market.json',aisubs)
    csv_export('aisubs-market',aisubs['results'],['id','seller','service','plan','price_usd','price_idr','price_cny','price_rub','token_count','image_count','usd_per_million_claimed_tokens','stock','stock_source','status','observed_local','source','risk','authorization','article_url'])
    datasets.append(aisubs)
if A.free_directory:
    free_dir=dat('free-access',free_directory_dataset(dict(d,CATALOG=[x for x in d['CATALOG'] if not x['id'].startswith(('reward59-','opp60-'))])),'Per-record observed','Provider-published free scopes and historical leads; basic unlimited scope is not unrestricted service, and local hardware and licenses apply. No runtime test, purchase or eligibility verification.')
    if A.free_opportunities:
        for r in free_dir['results']:
            if r['id']=='ideogram':r.update(mode='previous',mode_label='محدود/سابقه',quota='حساب تازه بدون اعتبار؛ فقط برخی کاربران واجد شرایط سهمیه هفتگی دارند',conditions='حساب تازه بدون Creator Badge از صفر شروع می‌کند؛ تریال اشتراک وجود ندارد.',source='https://docs.ideogram.ai/help/frequently-asked-questions',observed='2027-01-02',price_toman=None,evidence_status='restricted_new_accounts')
        write_json(API/'free-access.json',free_dir)
    csv_export('free-access',free_dir['results'],['id','name','category','region','mode','mode_label','quota','conditions','observed','evidence_status','price_toman','price_basis','url','source','risk','article_url'])
    datasets.append(free_dir)
if A.rewards_directory:
    rewards=dat('rewards',reward_dataset(),'2027-01-01','Official conditional offers and community/third-party leads; distinct units; no purchase or redemption tested.')
    csv_export('rewards',rewards['results'],['id','seller','service','mode','benefit','price_toman','conditions','source','url','evidence','region','observed','article_url'])
    datasets.append(rewards)
if A.free_opportunities:
    opportunities=dat('free-opportunities',opp_dataset(),'2027-01-02','Current dated official benefits, third-party claims, and restricted or ended offers. No actual account redemption or purchase tested.')
    csv_export('free-opportunities',opportunities['results'],['id','name','category','mode','benefit','price_toman','conditions','source','url','evidence','region','observed','article_url'])
    datasets.append(opportunities)
entries=[{'id':x['dataset'],'count':x['count'],'as_of':x['source_data_as_of'],'url':BASE+'api/v1/'+x['dataset']+'.json','notice':x['notice']} for x in datasets]
entries += [{'id':'external/'+k,'count':v['count'],'as_of':v['retrieved_at'],'status':v['status'],'url':BASE+'api/v1/external/'+k+'.json','notice':v['price_basis']} for k,v in external.items()]
manifest={'schema_version':'1.0','site_version':VERSION,'title':'Nabz AI Guide / نبض هوش','url':BASE,'ai_readable_html':BASE+'ai/','rss':BASE+'rss.xml','llms_txt':BASE+'llms.txt','openapi':BASE+'api/v1/openapi.json','mcp':{'type':'local_stdio','source': 'https://github.com/Haj-amirreza/nabz-ai-guide/blob/main/tools/nabz_mcp.py','setup':BASE+'ai/#mcp','remote_http_endpoint':None},'source_data_policy':'Dated public evidence. Do not infer safety from completeness; do not compare incomparable units. External snapshots refreshed separately.','datasets':entries}
write_json(API/'index.json',manifest)
# Document exact static GET endpoints; no fictitious query API or mutation routes.
paths={'/index.json':{'get':{'operationId':'getDatasetIndex','summary':'Discover datasets','responses':{'200':{'description':'JSON dataset manifest','content':{'application/json':{'schema':{'type':'object'}}}}}}}}
for x in entries:
    path='/'+x['id']+'.json'; paths[path]={'get':{'operationId':'get_'+x['id'].replace('/','_').replace('-','_'),'summary':'Read '+x['id'],'responses':{'200':{'description':'Dated data, results array','content':{'application/json':{'schema':{'type':'object','properties':{'count':{'type':'integer'},'results':{'type':'array','items':{'type':'object'}}}}}}}}}}
paths['/records/{id}.json']={'get':{'operationId':'getCatalogRecord','parameters':[{'name':'id','in':'path','required':True,'schema':{'type':'string'}}],'responses':{'200':{'description':'Catalog evidence record','content':{'application/json':{'schema':{'type':'object'}}}},'404':{'description':'Unknown record'}}}}
write_json(API/'openapi.json',{'openapi':'3.1.0','info':{'title':'Nabz AI Guide public data','version':'1.0.0','description':'Read-only static JSON; filter on the client or with the local MCP adapter.'},'servers':[{'url':BASE+'api/v1'}],'paths':paths})
# No-JavaScript HTML for web readers and AI agents, split into manageable pages.
E=lambda s:html.escape(str(s if s is not None else '—'),quote=True)
def link(url,label):return '<a href="'+E(url)+'">'+E(label)+'</a>'
def page(title,body,canonical):
    return '<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+E(title)+' | نبض هوش</title><link rel="canonical" href="'+BASE+canonical+'"><link rel="alternate" type="application/rss+xml" href="'+BASE+'rss.xml"><style>:root{color-scheme:light dark;--bg:#f4f4f1;--panel:#fff;--line:#dce1e5;--ink:#17202b;--muted:#586472;--accent:#375eae} @media(prefers-color-scheme:dark){:root{--bg:#15191f;--panel:#1d242d;--line:#353f4d;--ink:#e7edf4;--muted:#b1bdcb;--accent:#a8bee6}}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.85 Tahoma,Arial,sans-serif}main{max-width:1000px;margin:auto;padding:20px 16px 70px}header{display:flex;align-items:center;gap:12px;padding:12px 0;border-bottom:1px solid var(--line)}h1{font-size:clamp(24px,4vw,36px);line-height:1.5}h2{font-size:21px}a{color:var(--accent);overflow-wrap:anywhere}p{margin:.5em 0;color:var(--muted)}article,section{margin:12px 0;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:16px;overflow-wrap:anywhere}ul{padding-inline-start:25px}li{margin:6px 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:10px}.grid a{display:block;border:1px solid var(--line);border-radius:12px;padding:12px;font-weight:bold;background:var(--panel)}small{color:var(--muted)}pre{direction:ltr;white-space:pre-wrap;overflow-wrap:anywhere;background:var(--bg);padding:10px;border-radius:8px}code{direction:ltr;unicode-bidi:isolate}nav{display:flex;flex-wrap:wrap;gap:10px}.tag{display:inline-block;padding:3px 8px;border-radius:6px;background:var(--bg);font-size:.86em}</style><main><header><img src="'+BASE+'media/nabz42-heart.svg" width="36" height="36" alt="">'+link(BASE,'نبض هوش · سایت اصلی')+'<span> / </span>'+link(BASE+'ai/','داده‌های عمومی و AI')+'</header><h1>'+E(title)+'</h1>'+body+'<footer><p>منبع: نبض هوش؛ داده‌های ثبت‌شده، نه تضمین امنیت یا موجودی.</p></footer></main></html>'
def record_html(r):
    ev=r['evidence']; b='<article id="'+E(r['id'])+'"><h2>'+E(r['name'])+'</h2><span class="tag">'+E(r['category'])+'</span> <span class="tag">'+E(' / '.join(r['regions']))+'</span><p><strong>قیمت یا سهمیه: </strong>'+E(r['price'])+' · '+E(r['observed_raw'])+'</p><p>'+E(r['description'])+'</p><p><strong>ریسک: </strong>'+E(r['risk']['level'])+'؛ '+E(r['risk']['reason'])+'</p><p>پوشش شواهد: '+E(ev['completed'])+' از '+E(ev['total'])+'؛ نه احتمال امنیت.</p><p>'+E(r['terms'])+'</p>'
    if r['access_steps']:b+='<ul>'+''.join('<li>'+E(x)+'</li>' for x in r['access_steps'])+'</ul>'
    urls=([{'label':'مرجع ثبت‌شده','url':r['source_url']}] if r['source_url'] else [])+r['sources'];b+='<p>'+ ' · '.join(link(x['url'],x['label']) for x in urls)+'</p><p>'+link(r['article_url'],'پروندهٔ کامل در سایت')+'</p></article>';return b
if A.free_opportunities:
    (AI/'free-opportunities.html').write_text(page('حساب، اعتبار، API و تریال رایگان · همه دسته‌ها',opp_html(),'ai/free-opportunities.html'),encoding='utf-8')
if A.rewards_directory:
    (AI/'rewards.html').write_text(page('شارژ توکن، دعوت، کد هدیه و Redeem',reward_html(),'ai/rewards.html'),encoding='utf-8')
if A.aisubs:
    (AI/'aisubs-market.html').write_text(page('AISUBS GLOBAL · آمار و قیمت‌های ثبت‌شده',aisubs_html(),'ai/aisubs-market.html'),encoding='utf-8')
if A.free_directory:
    (AI/'free-access.html').write_text(page('هوش مصنوعی رایگان · بدون سقف پایه، سهمیه و تریال',free_dir_html(free_dir['results']),'ai/free-access.html'),encoding='utf-8')
# Dedicated, linkable directory. All records also occur in normal catalog and offers.
sections=[
 ('پیشنهادهای رسمی و شرکای واجد شرایط',[r for r in free_records if r['kind']=='official' and r['method']!='expired']),
 ('ایران · آگهی‌ها و سرنخ‌های بازار',[r for r in free_records if r['kind']=='market' and 'ایران' in r['regions']]),
 ('بازار بین‌المللی · خدمات پرداخت و محدودیت‌ها',[r for r in free_records if r['kind']=='market' and 'ایران' not in r['regions']]),
 ('کمپین‌های پایان‌یافته',[r for r in free_records if r['kind']=='official' and r['method']=='expired'])
]
intro='<section><p>Free Offer به معنی پیشنهاد مشروط و موقت در یک حساب واجد شرایط است، نه طرح Free و نه اشتراک تضمینی. قیمت ۰ دلار فقط در تأیید رسمی حساب معتبر است. مبلغ ۲٫۵ دلار کوثر پی ادعای کارمزد واسطه است؛ خرید، هویت و اعتبار آن تأیید نشده. برای استفاده از آفر، شرایط کشور، کارت و حساب واقعی باید رعایت شود.</p><p>رمز، کد تأیید، نشست و دسترسی از راه دور را به فروشنده نده. اگر قیمت مورد انتظار در تسویه رسمی نیست، خرید را متوقف کن. درصد پوشش شواهد احتمال بی‌خطر بودن نیست.</p><p>'+link('../api/v1/free-offers.json','دیتاست JSON')+' · '+link('../api/v1/free-offers.csv','CSV')+'</p><nav>'+''.join(link('#group-'+str(i),title) for i,(title,_) in enumerate(sections))+'</nav></section>'
body_free=intro+''.join('<h2 id="group-'+str(i)+'">'+E(title)+' · '+str(len(rows))+'</h2>'+''.join(record_html(r) for r in rows) for i,(title,rows) in enumerate(sections))
(AI/'free-offers.html').write_text(page('ChatGPT Free Offer · راه‌ها، قیمت و شواهد',body_free,'ai/free-offers.html'),encoding='utf-8')
if A.expand_activation:
    def group(r):
        if r['kind']=='market' and 'ایران' in r['regions']:return 0
        if r['kind']=='market' and 'چین' in r['regions']:return 1
        if r['kind']=='market':return 2
        if r['method']=='expired':return 4
        return 3
    groups=[('ایران: فروشنده، ربات و آگهی',0),('چین: فروشنده و مقایسه‌گر',1),('بازار بین‌المللی: واسطه و محدودیت‌ها',2),('پیشنهاد رسمی، تخفیف و شرایط احراز',3),('آفر پایان‌یافته: فقط آرشیو',4)]
    body_activation='<section><p>پیشنهاد رایگان، تخفیف پولی، هزینه فعال‌سازی، فروش کد و حساب آماده یکسان نیستند. آگهی فروشنده و قیمت مقایسه‌گر سند رسمی یا نتیجه خرید نیست. آفر را فقط در حساب، کشور و دستگاه واقعی واجد شرایط بررسی کنید. هیچ رمز، کد ورود یا نشست حساب برای واسطه ارسال نکنید.</p><p>'+link('free-offers.html','بخش اختصاصی ChatGPT Free Offer')+' · '+link('../api/v1/activation-offers.json','دیتاست JSON')+' · '+link('../api/v1/activation-offers.csv','CSV')+'</p><nav>'+''.join(link('#activation-group-'+str(i),name) for name,i in groups)+'</nav></section>'
    body_activation+=''.join('<h2 id="activation-group-'+str(i)+'">'+E(name)+' · '+str(sum(group(r)==i for r in activation_records))+'</h2>'+''.join(record_html(r) for r in activation_records if group(r)==i) for name,i in groups)
    (AI/'activation-offers.html').write_text(page('آفر و فعال‌سازی حساب‌های هوش مصنوعی',body_activation,'ai/activation-offers.html'),encoding='utf-8')
if A.seller_quotes:
    from seller_quotes_v51 import LABEL, SOURCE
    quote_rows=quotes['results']
    risk_names={'high':'ریسک بالا / حساب واسطه','unknown':'ریسک نامشخص؛ نیازمند بررسی'}
    status_names={'not_available':'ناموجود','quote_expired_recheck':'اعتبار استعلام گذشته؛ قیمت جدید بگیرید','price_unknown':'قیمت ثبت نشده','bot_catalog_observed':'مشاهده منو؛ موجودی ممکن است تغییر کند','advertised_website_price':'صفحه فروشگاه؛ نه خرید تاییدشده','direct_quote_unverified':'اعلام فروشنده؛ بدون تایید مستقل','user_supplied_ad_unverified':'آگهی ارسالی؛ قیمت و موجودی مستقلاً تأیید نشده'}
    quote_intro='<section><p>استعلام '+('۱۰ تا ۱۲ دی ۱۴۰۵؛ ایران و جهان' if A.market_refresh_next else '۱۰ تا ۱۱ دی ۱۴۰۵؛ ایران و جهان' if A.market_refresh else '۱۰ و ۱۱ دی ۱۴۰۵' if A.seller_ads else '۱۰ دی ۱۴۰۵')+'؛ قیمت‌ها به تومان برای دوره اعلام‌شده هستند. این‌ها قیمت‌های مشاهده‌شده در منوی فروشگاه، آگهی ارسالی یا اعلام مستقیم فروشنده‌اند، نه نتیجه خرید، مجوز رسمی یا تضمین امنیت. دسترسی به Codex، مدت ضمانت و مالکیت حساب آماده را جدا بررسی کنید. لینک‌ها نشانی عمومی فروشنده‌اند؛ پیام‌های خصوصی یا اطلاعات پرداخت منتشر نشده‌اند.</p><p>'+link('../api/v1/seller-quotes.json','JSON')+' · '+link('../api/v1/seller-quotes.csv','CSV')+' · '+link('activation-offers.html','آفرها و روش‌های رسمی و مشروط')+'</p><form id="quote-filter" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center"><label>جستجو <input id="qs" type="search" placeholder="فروشنده یا مدل" style="font:inherit;max-width:100%;padding:6px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink)"></label><label>روش تحویل <select id="qd" style="font:inherit;background:var(--panel);color:var(--ink);border:1px solid var(--line);padding:7px;border-radius:8px"><option value="">همه</option>'+''.join('<option value="'+E(k)+'">'+E(v)+'</option>' for k,v in LABEL.items())+'</select></label><label>دوره <select id="qp" style="font:inherit;background:var(--panel);color:var(--ink);border:1px solid var(--line);padding:7px;border-radius:8px"><option value="">همه</option><option value="30">۳۰ روز</option><option value="60">۶۰ روز</option><option value="90">۹۰ روز</option><option value="365">یک سال</option><option value="unknown">نامشخص</option></select></label><label>ترتیب <select id="qsort" style="font:inherit;background:var(--panel);color:var(--ink);border:1px solid var(--line);padding:7px;border-radius:8px"><option value="default">فروشنده / ثبت</option><option value="asc">ارزان‌تر؛ فقط همان دوره</option><option value="desc">گران‌تر؛ فقط همان دوره</option></select></label></form><p id="qcount" aria-live="polite">'+str(len(quote_rows))+' مشاهدهٔ قیمت/موجودی</p><p><small>برای مقایسه قیمت، ابتدا مدل، دوره و روش تحویل را یکسان کنید. گزینه‌های ناموجود یا استعلام منقضی همیشه جدا علامت‌گذاری شده‌اند.</small></p></section>'
    def quote_card(r,i):
        a='<article data-quote="" data-order="'+str(i)+'" data-price="'+str(r['price_toman'] if r['price_toman'] is not None else -1)+'" data-delivery="'+E(r['delivery'])+'" data-period="'+str(r['period_days'] or 'unknown')+'" data-status="'+E(r['status'])+'" style="margin:0;min-width:0"><h2 style="font-size:18px;margin:0">'+E(r['service'])+'</h2><p style="margin:.15em 0">'+E(r['seller'])+'</p><p><strong style="color:var(--ink);font-size:1.12rem">'+E(r['display_price'])+'</strong></p><span class="tag">'+E(r['delivery_label'])+'</span> <span class="tag">'+E(r['source_label'])+'</span><p><strong>ضمانت:</strong> '+E(r['guarantee'])+'</p><p><strong>وضعیت:</strong> '+E(status_names[r['status']])+'</p><p><strong>ریسک:</strong> '+E(risk_names[r['risk']])+'</p>'
        if type(r['stock']) is int:a+='<p>موجودی اعلام‌شده هنگام مشاهده: '+str(r['stock'])+' عدد</p>'
        if r['notes']:a+='<p>'+E(r['notes'])+'</p>'
        a+='<small>'+E(r['observed'])+'</small><p>'+ (link(r['source'],'نشانی عمومی فروشنده')+' · ' if r['source'] else 'نشانی خصوصی منتشر نشده · ')+link(r['article_url'],'پرونده در نبض')+'</p></article>'
        return a
    if A.market_refresh:
        quote_intro='<section><p><strong>پوشش این نوبت:</strong> '+link('../api/v1/market-refresh-coverage.json','فهرست بررسی منابع، موارد ناقص و در انتظار')+'؛ قیمت‌های قدیمی حذف نشده‌اند. برای بسته‌ها و ارز خارجی، تاریخ تبدیل و واحد را بررسی کنید.</p></section>'+quote_intro
    quote_cards='<div id="quotes" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,285px),1fr));gap:12px">'+''.join(quote_card(r,i) for i,r in enumerate(quote_rows))+'</div>'
    quote_js="""<script>(()=>{const wrap=document.getElementById('quotes'),cards=Array.from(wrap.children),q=document.getElementById('qs'),d=document.getElementById('qd'),p=document.getElementById('qp'),sort=document.getElementById('qsort'),count=document.getElementById('qcount');const norm=x=>x.toLowerCase().replace(/ي/g,'ی').replace(/ك/g,'ک').trim();function render(){let n=0;for(const e of cards){const match=(!q.value||norm(e.textContent).includes(norm(q.value)))&&(!d.value||d.value===e.dataset.delivery)&&(!p.value||p.value===e.dataset.period);e.hidden=!match;e.style.display=match?'':'none';if(match)n++;}const mode=sort.value;const z=[...cards].sort((a,b)=>{if(mode==='default')return +a.dataset.order-+b.dataset.order;const ap=+a.dataset.price,bp=+b.dataset.price;const aa=a.dataset.status==='not_available'||a.dataset.status==='quote_expired_recheck'||ap<0,bb=b.dataset.status==='not_available'||b.dataset.status==='quote_expired_recheck'||bp<0;if(aa!==bb)return aa?1:-1;if(a.dataset.period!==b.dataset.period)return (parseInt(a.dataset.period)||999)-(parseInt(b.dataset.period)||999);return (mode==='desc'?bp-ap:ap-bp)||+a.dataset.order-+b.dataset.order});z.forEach(e=>wrap.appendChild(e));count.textContent=n.toLocaleString('fa-IR')+' مشاهده';}document.getElementById('quote-filter').addEventListener('submit',e=>{e.preventDefault();render()});[q,d,p,sort].forEach(e=>e.addEventListener(e===q?'input':'change',render));})();</script>"""
    (AI/'seller-quotes.html').write_text(page('استعلام قیمت فروشندگان ایران و جهان' if A.market_refresh else 'استعلام قیمت امروز فروشندگان ایرانی',quote_intro+quote_cards+quote_js,'ai/seller-quotes.html'),encoding='utf-8')
categories=sorted(set(r['category'] for r in records))
category_links=[]
for i,c in enumerate(categories,1):
    rows=[r for r in records if r['category']==c]
    # Keep individual readable pages small enough for retrieval clients.
    for j in range(0,len(rows),30):
        slug=f'catalog-{i}-{j//30+1}.html'
        title=f'{c} · بخش {j//30+1} ({len(rows[j:j+30])} مورد)'
        (AI/slug).write_text(page(title,''.join(record_html(r) for r in rows[j:j+30]),'ai/'+slug),encoding='utf-8')
        category_links.append(link(slug,title))
def price_text(r):
    return '؛ '.join(k.replace('price_','')+': '+str(v) for k,v in r.items() if k.startswith('price_') and isinstance(v,(int,float))) or str(r.get('display_price') or 'قیمت عددی ثبت نشده')
offer_links=[]
for i in range(0,len(offers),40):
    slug=f'offers-{i//40+1}.html'; rows=offers[i:i+40]
    body=''.join('<article><h2>'+E(r.get('service'))+' · '+E(r.get('seller'))+'</h2><p>'+E(r.get('plan'))+' · '+E(r.get('market'))+'</p><p>'+E(price_text(r))+' · '+E(r.get('observed'))+' · '+E(r.get('status'))+'</p><p>'+E(r.get('notes'))+'</p><p>'+(link(r['source'],'منبع ثبت‌شده') if r.get('source') else 'بدون پیوند عمومی')+'</p></article>' for r in rows)
    (AI/slug).write_text(page('مشاهدات قیمت و فروشندگان · '+str(i//40+1),body,'ai/'+slug),encoding='utf-8');offer_links.append(link(slug,'ردیف‌های '+str(i+1)+' تا '+str(i+len(rows))))
method_html=''.join('<article><h2>'+E(r['title'])+'</h2><p>'+E(r['description'])+'</p><p>'+E(r['caution'])+'</p></article>' for r in methods)
(AI/'methods.html').write_text(page('روش‌های دسترسی و بررسی ریسک',method_html,'ai/methods.html'),encoding='utf-8')
source_html=''.join('<article><h2>'+link(r['site'],r['name'])+'</h2><p>'+E(r['scope'])+'</p><p>'+' · '.join(link(r[k],{'repo':'مخزن','api':'API عمومی','docs':'مستندات'}[k]) for k in ('repo','api','docs') if k in r)+((' · '+link('../api/v1/'+r['snapshot'],'آخرین snapshot')) if 'snapshot' in r else '')+'</p><small>'+E(r['mode'])+'</small></article>' for r in refs)
(AI/'sources.html').write_text(page('منابع مکمل، API و پروژه‌های مشابه',source_html,'ai/sources.html'),encoding='utf-8')
# Friendly index; links resolve on both hosts using relative paths.
datasets_html='<div class="grid">'+''.join(link('../api/v1/'+r['id']+'.json',r['id']+' · '+str(r['count'])+' رکورد') for r in entries)+'</div>'
external_html=''.join('<li>'+E(k)+' · '+E(v['count'])+' رکورد؛ '+E(v['retrieved_at'])+' · '+E(v['status'])+'</li>' for k,v in external.items())
prompt='با استفاده از داده‌های عمومی نبض هوش در '+BASE+'ai/ و '+BASE+'api/v1/index.json، جدیدترین روش‌های قانونی و مشروط دسترسی به ابزارهای هوش مصنوعی را پیدا کن. برای هر مورد قیمت، واحد، کشور، تاریخ مشاهده، محدودیت، سطح ریسک و URL منبع را بیاور. قیمت اشتراک، بسته توکن، API ورودی/خروجی و GPU را جدا بررسی کن. قبل از نتیجه‌گیری قیمت روز را از منبع اصلی تطبیق بده؛ اگر دسترسی نداری صریح بگو.'
body='<p>این صفحه و صفحات داده بدون JavaScript قابل خواندن‌اند. لینک اصلی سایت را می‌توان به یک مدل دارای دسترسی وب داد؛ این صفحه و API به آن امکان می‌دهند منابع، قیمت‌ها و تاریخ‌ها را مستقیم ببیند. دسترسی مدل به اینترنت و مجوز ابزارهایش لازم است.</p><section><h2>شروع سریع برای هوش مصنوعی</h2><p>'+link('../llms.txt','راهنمای ماشین‌خوان llms.txt')+' · '+link('../api/v1/index.json','فهرست API')+' · '+link('../api/v1/openapi.json','OpenAPI')+' · '+link('../rss.xml','RSS به‌روزرسانی‌ها')+'</p><pre dir="rtl" style="direction:rtl">'+E(prompt)+'</pre></section><section><h2>دیتاست‌های نبض</h2>'+datasets_html+'<p>'+link('../api/v1/catalog.csv','CSV ابزارها')+' · '+link('../api/v1/offers.csv','CSV قیمت‌ها')+' · '+link('../api/v1/gpu.csv','CSV GPU')+'</p><p>در API فایل‌های GET ثابت‌اند؛ جستجو و فیلتر سمت برنامه یا MCP انجام می‌شود. کلید یا ورود لازم نیست. درصد پوشش شواهد، احتمال امنیت یا کلاهبرداری نیست.</p></section><section><h2>مقاله‌های بدون JavaScript</h2><div class="grid">'+''.join(category_links)+'</div><h2>فهرست مشاهدات قیمت</h2><div class="grid">'+''.join(offer_links)+'</div><p>'+link('methods.html','روش‌های دسترسی و ارزیابی ریسک')+'</p></section><section><h2>منابع مشابه و به‌روز</h2><ul>'+external_html+'</ul><p>این دو snapshot از منابع عمومی دریافت می‌شوند و با آرشیو نبض ادغام قیمتی نشده‌اند. نسخه GitHub برای دو منبع بیرونی بازسازی روزانه دارد؛ ردیف‌های اختصاصی نبض فقط با ارائه شواهد جدید تغییر می‌کنند. تاریخ دریافت هر snapshot مستقل است.</p><p>'+link('sources.html','همه منابع، ریپوها و APIهای مرتبط')+'</p></section><section id="mcp"><h2>MCP برای برنامه‌های سازگار</h2><p>GitHub Pages اجرای POST MCP ندارد. رابط خواندنی محلی با SDK رسمی MCP از همین API عمومی استفاده می‌کند و بدون کلید یا خرید کار می‌کند. سرور HTTP عمومی روی GitHub نیست.</p><pre>git clone https://github.com/Haj-amirreza/nabz-ai-guide.git\ncd nabz-ai-guide\nuv run --with "mcp==1.29.0" python tools/nabz_mcp.py</pre><p>برای کلاینت MCP، فرمان uv و آرگومان‌های بالا را در پیکربندی stdio تنظیم کنید. '+link('nabz_mcp.py','دانلود فایل رابط MCP')+' · '+link('mcp-config.json','نمونه پیکربندی')+'</p></section><section><h2>محدودیت‌های داده</h2><p>قیمت ثبت‌شده ممکن است قدیمی باشد. قیمت تبلیغاتی، نظر کاربران، نرخ رسمی، API و GPU را با هم مقایسه نکن. آفرهای مشروط به کشور و حساب معتبر وابسته‌اند. عدم وجود شاهد مستقل نه نشانهٔ تقلب است و نه تضمین امنیت. مراجعه به منبع اصلی پیش از پرداخت ضروری است.</p></section>'
(AI/'index.html').write_text(page('نبض هوش برای AI و توسعه‌دهندگان',('<section><h2>'+link('free-opportunities.html','فرصت‌های حساب و اعتبار رایگان همه دسته‌ها')+'</h2><p>متن، کد، تصویر، ویدیو، صدا، سه‌بعدی و API؛ شرایط دریافت و آفرهای غیرفعال.</p></section>' if A.free_opportunities else '')+('<section><h2>'+link('rewards.html','شارژ توکن، دعوت و Redeem')+'</h2><p>موز، ChatGPT، Manus، Meshy، Qoder و منابع دیگر؛ رسمی و واسطه جدا.</p></section>' if A.rewards_directory else '')+('<section><h2>'+link('free-access.html','دایرکتوری هوش مصنوعی رایگان')+'</h2><p>نامحدود پایه، بدون سقف اعلام‌شده، سهمیه‌دار، آزمایشی، محلی و سابقه نیازمند بررسی.</p></section>' if A.free_directory else '')+('<section><h2>'+link('aisubs-market.html','AISUBS GLOBAL · آمار و قیمت')+'</h2><p>منوی ربات و آمار ادعایی؛ کلید غیررسمی و ریسک مستقل از قیمت.</p></section>' if A.aisubs else '')+('<section><h2>'+link('seller-quotes.html','استعلام فروشندگان ایران و جهان' if A.market_refresh else 'استعلام فروشندگان ایران · ۱۰ دی')+'</h2><p>قیمت، مدت، ضمانت و نوع حساب؛ شواهد مستقل از اعتماد.</p></section>' if A.seller_quotes else '')+('<section><h2>'+link('activation-offers.html','آفر و فعال‌سازی همه سرویس‌ها')+'</h2><p>ایران، چین و جهان؛ رسمی، بازار و آرشیو.</p></section>' if A.expand_activation else '')+'<section><h2>جدید: '+link('free-offers.html','ChatGPT Free Offer')+'</h2><p>پیشنهادهای رسمی، کارمزدها و شواهد بازار ایران و جهان به تفکیک.</p></section>'+body,'ai/'),encoding='utf-8')
shutil.copyfile(Path(__file__).with_name('nabz_mcp.py'),AI/'nabz_mcp.py')
write_json(AI/'mcp-config.json',{'mcpServers':{'nabz-ai-guide':{'command':'uv','args':['run','--with','mcp==1.29.0','python','/ABSOLUTE/PATH/nabz-ai-guide/tools/nabz_mcp.py']}}})
(P/'llms.txt').write_text('# Nabz AI Guide (نبض هوش)\n\n> Persian AI access, offers, GPU, and public evidence directory. Prices are dated observations, not purchase or trust guarantees.\n\n## Start\n- [Readable HTML without JavaScript]('+BASE+'ai/)\n- [Public API manifest]('+BASE+'api/v1/index.json)\n- [Access methods]('+BASE+'ai/methods.html)\n- [Sources and comparable projects]('+BASE+'ai/sources.html)\n- [RSS updates]('+BASE+'rss.xml)\n\n## Datasets\n'+''.join('- ['+x['id']+']('+x['url']+'): '+str(x['count'])+' records; date '+str(x['as_of'])+'\n' for x in entries)+'\n## Interpretation\nAlways cite each record source and observation date. Evidence completeness does not estimate probability of fraud. Do not turn star ratings into satisfaction or compare API token prices with expiring credit packs or subscription prices. External model snapshots are not Nabz verification; verify source pricing and eligibility. Use the HTML index for category/offer pages, API files for structured extraction, and local MCP with compatible clients.\n',encoding='utf-8')
# Actual RSS release items; daily refresh keeps distinct snapshot date and stable GUID by content.
rss=ET.Element('rss',version='2.0'); ch=ET.SubElement(rss,'channel')
for k,v in [('title','نبض هوش · به‌روزرسانی داده‌های عمومی'),('link',BASE),('description','انتشارهای داده، قیمت‌های ثبت‌شده و منابع مکمل؛ نه خبر تضمین‌شده خرید'),('language','fa'),('lastBuildDate',format_datetime(datetime.now(timezone.utc),usegmt=True))]:ET.SubElement(ch,k).text=v
def item(title,description,guid,url,date):
    i=ET.SubElement(ch,'item')
    for k,v in [('title',title),('description',description),('link',url),('pubDate',format_datetime(datetime.fromisoformat(date.replace('Z','+00:00')),usegmt=True))]:ET.SubElement(i,k).text=v
    ET.SubElement(i,'guid',isPermaLink='false').text=guid
item('نسخه ۱۰.۵.۴۶ · API، RSS و MCP','دسترسی ماشین‌خوان به دیتاست نبض، روش‌ها، قیمت‌ها و شواهد با تاریخ و منبع.','nabz-release-10.5.46',BASE+'ai/',EDITION)
item('به‌روزرسانی پلن جارویس اینترپرایس','قیمت اعلامی ۱۲۷٬۲۷۰٬۰۰۰ تومان برای ۱۸۰ روز و یک میلیارد توکن پایه؛ ۱۵٪ کش‌بک اعلامی. خرید آزمایش نشده.','jarvis-enterprise-2026-12-30',BASE+'?article=jarvis-api#guide',EDITION)
item('Free Offer چت‌جی‌پی‌تی · رصد ایران و جهان','۱۸ پرونده جدید؛ پیشنهادهای رسمی، تاریخی و آگهی‌های واسطه با کارمزد جدا و شواهد محدود.','free-offers-2026-12-31',BASE+'ai/free-offers.html','2026-12-31T14:30:00Z')
if A.expand_activation: item('آفر و فعال‌سازی سایر سرویس‌های هوش مصنوعی','۴۲ پرونده تازه؛ ایران، چین و پیشنهادهای رسمی جهان. شواهد و تاریخ مستقل؛ بدون آزمون خرید.','activation-offers-2026-12-31',BASE+'ai/activation-offers.html','2026-12-31T14:41:00Z')
if A.seller_quotes: item('استعلام قیمت فروشندگان ایرانی · ۱۰ دی',str(quote_count)+' مشاهده قیمت و موجودی؛ پلاس، پرو، گو، بیزنس و جمنای؛ شرط و ریسک جدا.','seller-quotes-2026-12-31',BASE+'ai/seller-quotes.html','2026-12-31T16:44:00Z')
if A.free_opportunities: item('حساب و اعتبار رایگان همه دسته‌ها','۳۴ فرصت و یافته تازه؛ مستند رسمی و واسطه و محدودیت به تفکیک.','free-opportunities-2027-01-02',BASE+'ai/free-opportunities.html','2027-01-01T21:08:00Z')
if A.rewards_directory: item('شارژ توکن، دعوت و Redeem','۳۲ مسیر با پاداش، قیمت، شرایط و منبع؛ آگهی واسطه جدا از مستند رسمی.','rewards-2027-01-01',BASE+'ai/rewards.html','2027-01-01T20:45:00Z')
if A.market_refresh_next: item('رصد قیمت فروشگاه‌های ایران','۷۵ مشاهده کاتالوگ عمومی؛ قیمت پایه، نوع حساب و مدت نامشخص جدا؛ خرید یا موجودی مستقل تأیید نشده.','market-refresh-2027-01-02',BASE+'ai/seller-quotes.html','2027-01-01T21:28:00Z')
if A.market_refresh: item('رصد بازار ایران و جهان','۱۱۵ مشاهده جدید از منوها و فروشگاه‌ها؛ تاریخ، موجودی و ارز ثبت شده؛ پوشش کامل هنوز تأیید نشده.','market-refresh-2027-01-01',BASE+'ai/seller-quotes.html','2027-01-01T20:34:00Z')
if A.rayka_refresh: item('رایکا · رصد ربات و کانال','دو دسته ربات ناموجود؛ آگهی‌های قبلی Plus، Business و Gemini با تاریخ و وضعیت استعلام مجدد.','rayka-refresh-2027-01-01',BASE+'ai/seller-quotes.html','2027-01-01T13:50:00Z')
if A.free_directory: item('هوش مصنوعی رایگان و آزمایشی · ۱۱ دی','۴۹ بررسی تازه مستندات ارائه‌دهنده و سوابق، به تفکیک دامنه رایگان و محدودیت؛ بدون آزمون خرید.','free-access-2027-01-01',BASE+'ai/free-access.html','2027-01-01T13:20:00Z')
if A.seller_ads: item('پرایم‌ایجنت و FORTH VPN · ۱۱ دی','دو آگهی ارسالی بازار؛ قیمت پلاس ۲ و ۲٫۵ میلیون تومان؛ ضمانت و مجوز مستقل بررسی نشده.','seller-ads-2027-01-01',BASE+'ai/seller-quotes.html','2027-01-01T11:38:00Z')
if A.aisubs: item('AISUBS GLOBAL · آمار و منوی قیمت ثبت‌شده','۲۸ مشاهده منو، ۶ بسته Astra؛ آمار ادعایی و منشأ کلید تأیید نشده.','aisubs-2026-12-31',BASE+'ai/aisubs-market.html','2026-12-31T20:36:00Z')
for k,v in external.items():
    if v['status']=='ok':
        fingerprint=hashlib.sha256(json.dumps(v['results'],ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:20]
        item('Snapshot بیرونی '+k,str(v['count'])+' رکورد منبع بیرونی. تاریخ دریافت: '+v['retrieved_at']+'. نرخ‌ها مستقل از دادهٔ نبض‌اند.','external-'+k+'-'+fingerprint,BASE+'api/v1/external/'+k+'.json',v['retrieved_at'])
ET.ElementTree(rss).write(P/'rss.xml',encoding='utf-8',xml_declaration=True)
# A separate sitemap; do not claim control over GitHub's domain-root robots policy.
ns='http://www.sitemaps.org/schemas/sitemap/0.9';root=ET.Element('urlset',xmlns=ns)
for slug in ['', 'ai/', *['ai/'+p.name for p in sorted(AI.glob('*.html')) if p.name!='index.html']]:
    el=ET.SubElement(root,'url');ET.SubElement(el,'loc').text=BASE+slug
ET.ElementTree(root).write(P/'sitemap.xml',encoding='utf-8',xml_declaration=True)
# Main app link + machine-readable discovery. Preserve existing layout and source bundle.
h=(P/'index.html').read_text(encoding='utf-8')
if not A.expand_activation and 'core-data-v46.json' not in h:
    h=h.replace('core-data-v40.json','core-data-v46.json').replace('sw-v45.js','sw-v46.js')
    h=h.replace('styles-v45.bundle.css?v=10.5.45','styles-v46.bundle.css?v=10.5.46').replace('app-v45.bundle.js?v=10.5.45','app-v45.bundle.js?v=10.5.46')
    discover='<meta name="description" content="نبض هوش، دیتابیس عمومی ابزارها، روش‌های دسترسی، قیمت و شواهد با API و RSS"><link rel="alternate" type="application/rss+xml" title="نبض هوش RSS" href="rss.xml"><link rel="alternate" type="application/json" title="Public API" href="api/v1/index.json"><link rel="alternate" type="text/plain" title="LLM guide" href="llms.txt"><link rel="alternate" type="text/html" title="AI-readable data" href="ai/">'
    schema={'@context':'https://schema.org','@type':'Dataset','name':'Nabz AI Guide','description':'Persian AI tools, dated offers, access methods and risk/evidence directory','url':BASE,'distribution':[{'@type':'DataDownload','contentUrl':x['url'],'encodingFormat':'application/json','name':x['id']} for x in entries]}
    discover+='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')+'</script>'
    h=h.replace('</head>',discover+'</head>',1)
    h=h.replace('برای استفاده از نبض هوش جاوااسکریپت مرورگر را فعال کنید.</p>','برای رابط تعاملی نبض هوش JavaScript را فعال کنید. داده‌ها بدون JavaScript: <a href="ai/">فهرست عمومی و روش‌های دسترسی</a> · <a href="api/v1/index.json">API</a> · <a href="rss.xml">RSS</a>.</p>',1)
    h=h.replace('</section>\n<section id="reels"','<a class="nabz-ai-access" href="ai/"><span>داده‌های عمومی نبض برای هوش مصنوعی</span><small>API · RSS · MCP</small></a>\n</section>\n<section id="reels"',1)
    (P/'index.html').write_text(h,encoding='utf-8')
css=(P/'styles-v45.bundle.css').read_text(encoding='utf-8')+'\n.nabz-ai-access{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:16px;margin:14px 0;border:1px solid var(--nb44-line);border-radius:14px;background:var(--nb44-surface);color:var(--nb44-ink);text-decoration:none;font-weight:700;min-height:48px}.nabz-ai-access small{color:var(--nb44-link);font-size:.78rem}.nabz-ai-access:hover,.nabz-ai-access:focus-visible{outline:2px solid var(--nb44-button);outline-offset:2px}\n'
(P/'styles-v46.bundle.css').write_text(css,encoding='utf-8')
# Service worker never substitutes main index for the new independent HTML/API endpoints.
sw=(P/'sw-v45.js').read_text().replace('nabz-assets-v45','nabz-assets-v46')
sw=sw.replace("const nav=r.mode==='navigate';","const relative=u.pathname.slice(SCOPE.pathname.length);if(relative.startsWith('ai/')||relative.startsWith('api/')||['rss.xml','llms.txt','sitemap.xml'].includes(relative))return;\n const nav=r.mode==='navigate';")
(P/'sw-v46.js').write_text(sw,encoding='utf-8')
assert len(records)==357+free_count+activation_count+quote_count+aisubs_catalog+free_directory_added+reward_count+opp_count and len(offers)==534+free_count+activation_count+quote_count+aisubs_offers+reward_count+opp_count and len(gpu['results'])==132
assert len(d['NARRATION'])==447 and all((API/'records'/(rid+'.json')).exists() for rid in ids if re.fullmatch('[a-zA-Z0-9_-]+',rid))
print('API export:',[(x['id'],x['count']) for x in entries])


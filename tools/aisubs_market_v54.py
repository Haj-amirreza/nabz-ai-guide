"""Public bot menu observation + user-provided restock advert; no purchased keys."""
import html,json
SELLER='AISUBS GLOBAL'
BOT='https://t.me/Aisubsglobalbot'
SITE='https://aisubs.id/'
CHANNEL='https://t.me/aisubsdotid'
OBS='2026-12-31'
DISPLAY='۱۱ دی ۱۴۰۵ · ۱ ژانویه ۲۰۲۷ (تهران)'
POLICY='https://openai.com/policies/services-agreement/'
RISK='هویت مدل، منشأ کلید، پرداخت، ضمانت، محدودیت مصرف و مجوز فروش مستقل تأیید نشده. فروش یا انتقال کلید رسمی OpenAI شخص ثالث خلاف قرارداد آن است. کلید رله با API رسمی یکسان نیست؛ پژوهش بازار، نه پیشنهاد خرید.'
STATS={'observed_utc':'2026-12-31T20:36:00Z','telegram_profile_users_displayed':3755,'self_reported':{'chatgpt_sold':64277,'gemini_pro_sold':11609,'api_keys_sold':10069,'revenue_usd':65598,'revenue_idr':1198162578,'bot_users':4350,'website_users':22263},'verification':'Telegram profile displayed 3,755 users; bot dashboard self-reports 4,350 separately. Definitions may differ; no sales or revenue independently verified.','website_listed_by_bot':SITE,'channel_listed_by_bot':CHANNEL}
def row(key,service,plan,usd=None,idr=None,stock=None,tokens=None,images=None,cny=None,rub=None,ad_stock=False,soldout=False):
    return dict(id='ais54-'+key,seller=SELLER,service=service,plan=plan,price_usd=usd,price_idr=idr,price_cny=cny,price_rub=rub,token_count=tokens,image_count=images,stock=0 if soldout else stock,stock_source='user_supplied_restock_ad' if ad_stock else 'bot_catalog' if stock is not None or soldout else None,source=BOT,source_type='bot_catalog_observed',status='not_available' if soldout else 'bot_catalog_observed',observed=OBS,observed_local=DISPLAY,authorization='not_verified',risk='high',period_days=None,guarantee=None)
PRODUCTS=[]
for key,service in [('plus-upi','ChatGPT Plus (UPI, email access)'),('plus-gopay','ChatGPT Plus (GoPay, email access)'),('plus-gopay-codex','ChatGPT Plus (GoPay, Codex claimed)'),('plus-upi-codex','ChatGPT Plus (UPI, Codex claimed)')]:PRODUCTS.append(row(key,service,'حساب آماده؛ دوره نامشخص',soldout=True))
PRODUCTS.extend([
 row('free-codex','ChatGPT Free (Codex verified ادعایی)','حساب آماده؛ پلن Free نه Plus',.25,4600,516),
 row('business-head','ChatGPT Team / Business (Head)','فضای کاری؛ مالکیت نامشخص',soldout=True),
 row('plus-cdk','ChatGPT Plus CDK (ادعای رسمی فروشنده)','کد عرضه‌شده؛ مدت و مجوز نامشخص',11,203500,31),
 row('gemini-18m','Gemini Pro','۱۸ ماه ادعایی؛ شرایط صلاحیت مستقل بررسی نشده',soldout=True),
 row('muse-1b','Muse AI','یک میلیارد توکن؛ حساب آماده',tokens=1000000000,soldout=True)
])
for key,service,arr in [
 ('plus-route','ChatGPT Plus route',[(100,.46,8600),(250,1.16,21500),(500,2.31,43000),(1000,4.62,86000),(2000,9.25,172100),(5000,23.12,430100)]),
 ('ultrafast','GPT UltraFast',[(100,2.02,37600),(250,5.06,94100),(500,10.12,188200)]),
 ('relay','Relay Official OpenAI (ادعای فروشنده)',[(100,2.51,46600),(250,6.26,116400)]),
 ]:
    for m,usd,idr in arr:PRODUCTS.append(row(key+'-'+str(m),service,str(m)+'M توکن ادعایی؛ بسته کل',usd,idr,tokens=m*1000000))
for m,usd,idr,cny,rub,stock in [(25,.54,10100,3.60,45,200),(50,1.09,20200,7.28,90,150),(100,2.18,40500,14.55,180,100),(250,5.44,101200,36.31,449,50),(500,10.88,202400,72.63,899,25),(1000,21.76,404800,145.26,1797,15)]:
    PRODUCTS.append(row('astra-'+str(m),'GPT 6.3 Astra only (عنوان فروشنده)',str(m)+'M توکن ادعایی؛ بسته کل',usd,idr,stock,tokens=m*1000000,cny=cny,rub=rub,ad_stock=True))
PRODUCTS.extend([row('image-200','GPT Image','۲۰۰ تصویر ادعایی',images=200,soldout=True),row('image-1000','GPT Image','۱٬۰۰۰ تصویر ادعایی',4.95,92100,images=1000)])
assert len(PRODUCTS)==28 and len({r['id'] for r in PRODUCTS})==28
DIGITS=str.maketrans('0123456789,.','۰۱۲۳۴۵۶۷۸۹٬٫')
def fa(x):return str(x).translate(DIGITS)
def price(r):
    if r['price_usd'] is None:return 'ناموجود؛ قیمت اعلام نشده'
    return '$'+str(r['price_usd'])+' · '+fa(f"{r['price_idr']:,}")+' روپیه اندونزی / کل '+('بسته' if r['token_count'] or r['image_count'] else 'پیشنهاد')+'؛ مدت نامشخص'
def dataset():
    return [dict(r,display_price=price(r),usd_per_million_claimed_tokens=round(r['price_usd']*1000000/r['token_count'],6) if r['price_usd'] and r['token_count'] else None,notice=RISK,article_url='https://haj-amirreza.github.io/nabz-ai-guide/?article='+r['id']+'#guide') for r in PRODUCTS]
def merge(d):
    known={x['id'] for x in d['CATALOG']}
    stats_desc='آمار ادعایی ربات: '+fa('64,277')+' فروش ChatGPT؛ '+fa('11,609')+' Gemini Pro؛ '+fa('10,069')+' کلید API؛ '+fa('$65,598')+' درآمد. Telegram در نمایه ربات '+fa('3,755')+' کاربر نشان داد؛ ربات '+fa('4,350')+' کاربر و '+fa('22,263')+' کاربر وب‌سایت ادعا می‌کند؛ تعریف، دوره و خریداران مستقل بررسی نشده.'
    def record(rid,name,desc,amount,price_text,extra):
        assert rid not in known
        d['CATALOG'].append(dict(id=rid,name=name,cat='بازار و اعتبارسنجی',region='اندونزی / بازار خارجی',method='risk',kind='market',price=price_text,amount=amount,unit='USD',free=False,desc=desc,terms=RISK,steps=['روش پرداخت و مجوز رسمی را جدا بررسی کنید.','از کلید ناشناس و اطلاعات محرمانه استفاده نکنید.'],url=BOT,sources=[['سیاست رسمی OpenAI درباره کلید API',POLICY],['وب‌سایت معرفی‌شده توسط ربات',SITE]],checks=[1,int(amount is not None),0,0,0],reviews=[],img='market',visual='تصویر مفهومی؛ سند خرید نیست',visualSource='',date=DISPLAY,guideOnly=True,quoteSourceType=extra))
        d['RISK_DB']['profiles'][rid]=dict(level='high',reason=desc+'؛ '+RISK,action='از API رسمی یا ارائه‌دهنده دارای مجوز قابل بررسی استفاده کنید؛ این رکورد صرفاً مشاهده بازار است.',caseCount=0,scamProbability=None)
    record('ais54-profile','AISUBS GLOBAL · آمار و موجودی فروشنده',stats_desc,None,'۲۸ مشاهده منو؛ آمار ادعایی', 'bot_dashboard_self_reported')
    for r in PRODUCTS:
        desc='قیمت از منوی ربات؛ '+r['plan']
        if r['stock'] is not None:desc+='؛ تعداد '+fa(r['stock'])+' '+('در آگهی ارسالی کاربر، نه تایید زنده موجودی' if r['stock_source']=='user_supplied_restock_ad' else 'در منوی ربات')
        if r['price_cny'] is not None:desc+='؛ قیمت آگهی ارسالی ¥'+str(r['price_cny'])+' / ₽'+fa(r['price_rub'])
        record(r['id'],r['service']+' · AISUBS',desc,r['price_usd'],price(r),'bot_catalog_observed')
        item=dict(seller=SELLER,service=r['service'],market='اندونزی / بازار خارجی',plan=r['plan'],description=desc,observed=OBS,source=BOT,source_type=r['source_type'],status=r['status'],notes=RISK,display_price=price(r),authorization='not_verified',guarantee='نامشخص',stock=r['stock'],articleKey=r['id'],route='بازار؛ منشأ و مجوز تأیید نشده',delivery_mode='unknown',period_days=None,price_unit_basis='total_advertised_pack_not_metered_api_rate',price_usd=r['price_usd'],price_idr=r['price_idr'],price_cny=r['price_cny'],price_rub=r['price_rub'])
        if r['price_usd'] is None:
            for k in ['price_usd','price_idr','price_cny','price_rub']: item.pop(k,None)
        else:
            for k in ['price_cny','price_rub']:
                if item[k] is None:del item[k]
        d['LIVE_MARKET']['rows'].append(item)
    d['LIVE_MARKET']['profiles'].append(dict(seller=SELLER,market='اندونزی / بازار خارجی',risk='احتیاط بالا · منشأ کلید و مجوز نامشخص',review='آمار خود فروشنده، نه نظر مستقل یا تضمین؛ عدد Telegram '+fa('3,755')+' با رقم ادعایی ربات متفاوت است.',terms=stats_desc+' '+RISK,sources=[BOT,SITE,CHANNEL,POLICY],articleKey='ais54-profile'))
    return 29,28
def body_html():
    e=lambda x:html.escape(str(x),quote=True)
    stats=STATS['self_reported']
    boxes=[('ChatGPT فروخته‌شده',stats['chatgpt_sold']),('Gemini Pro فروخته‌شده',stats['gemini_pro_sold']),('کلید API فروخته‌شده',stats['api_keys_sold']),('درآمد ادعایی (دلار)',stats['revenue_usd']),('کاربر ربات (ادعا)',stats['bot_users']),('کاربر سایت (ادعا)',stats['website_users']),('کاربر نمایش‌داده‌شده در Telegram',STATS['telegram_profile_users_displayed'])]
    s='<section><p>مشاهدهٔ منوی AISUBS GLOBAL در '+DISPLAY+'؛ بازار با قیمت IDR، محل ثبت شرکت تأیید نشده. آمار خوداظهاری فروشنده است و خرید یا کارکرد کلید آزمایش نشده.</p><div class="grid">'+''.join('<div style="border:1px solid var(--line);border-radius:12px;padding:12px"><small>'+e(k)+'</small><h2>'+fa(f'{v:,}')+'</h2></div>' for k,v in boxes)+'</div><p>درآمد دوم ادعایی: '+fa('1,198,162,578')+' IDR؛ تعریف و تفاوت اعداد بررسی مستقل نشده. '+e(RISK)+'</p><p><a href="../api/v1/aisubs-market.json">JSON</a> · <a href="../api/v1/aisubs-market.csv">CSV</a> · <a href="'+POLICY+'">شرایط رسمی API</a></p></section>'
    s+='<section><h2>شش بسته Astra (عنوان ادعایی فروشنده)</h2><p>قیمت USD و IDR با منوی ربات تطبیق داشت؛ CNY، RUB و موجودی از آگهی ارسالی کاربر است. هزینه به ازای میلیون سهمیه ادعایی است، نه نرخ ورودی/خروجی API رسمی.</p>'
    s+='<div style="overflow:auto"><table style="border-collapse:collapse;min-width:540px;width:100%;text-align:right"><thead><tr>'+''.join('<th scope="col" style="padding:8px;border-bottom:1px solid var(--line)">'+e(k)+'</th>' for k in ['بسته','دلار','IDR','CNY / RUB (آگهی)','موجودی آگهی','دلار / M'])+'</tr></thead><tbody>'
    for r in PRODUCTS:
        if not r['id'].startswith('ais54-astra-'):continue
        s+='<tr>'+''.join('<td style="padding:8px;border-bottom:1px solid var(--line)">'+e(v)+'</td>' for v in [r['plan'].split('؛')[0],r['price_usd'],f"{r['price_idr']:,}",f"{r['price_cny']} / {r['price_rub']}",r['stock'],round(r['price_usd']*1000000/r['token_count'],4)])+'</tr>'
    s+='</tbody></table></div></section><section><h2>مشاهدات منو (۲۸ ردیف)</h2><p>حساب، اعتبار و قیمت API را با هم رتبه‌بندی نکنید؛ هیچ‌کدام از این ردیف‌ها توصیه خرید نیست.</p></section>'
    for r in PRODUCTS:
        s+='<article><h2>'+e(r['service'])+'</h2><p>'+e(r['plan'])+' · '+e(price(r))+'</p><p>'+('ناموجود' if r['status']=='not_available' else 'قیمت منو؛ اعتبار، مدت و موجودی مستقل نامشخص')+'</p><small>'+('موجودی از آگهی کاربر: '+fa(r['stock']) if r['stock_source']=='user_supplied_restock_ad' else 'موجودی در منو: '+fa(r['stock']) if r['stock'] is not None else 'تعداد موجودی اعلام نشده')+'</small><p><a href="../?article='+r['id']+'#guide">پرونده بررسی ریسک</a></p></article>'
    return s

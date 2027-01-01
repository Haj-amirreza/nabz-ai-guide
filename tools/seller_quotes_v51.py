"""Dated seller price observations. Public business reference links are not proof of private quotes.
No message bodies, financial identifiers, personal chat links or customer identifiers are stored.
"""
import json
from pathlib import Path
DATA = json.loads(Path(__file__).with_name('seller_quotes_v51.json').read_text(encoding='utf-8'))
DATE='2026-12-31'
DISPLAY='۱۰ دی ۱۴۰۵ · ۳۱ دسامبر ۲۰۲۶'
LABEL={'ready':'پیش‌ساخته / آماده','personal':'فعال‌سازی حساب شخصی','shared':'اشتراکی','unknown':'روش اعلام نشده','workspace_seat':'اسلات فضای کاری شخص ثالث','family_seat':'عضویت Family شخص ثالث','api':'بسته API / اعتبار واسطه'}
SOURCE={'bot_catalog':'مشاهده منوی ربات','direct_seller_quote':'استعلام قیمت از فروشنده','seller_website':'صفحه فروشگاه','user_supplied_ad':'آگهی ارسال‌شده توسط کاربر؛ بازبینی مستقل نشده','seller_channel_ad':'آگهی کانال فروشنده؛ نه استعلام مستقیم یا خرید'}
WARN='قیمت مشاهده‌شده و ادعای فروشنده، نه تأیید خرید یا مجوز فروش. قیمت و موجودی را دوباره بررسی کنید. رمز عبور، کد تأیید، اطلاعات بازیابی یا نشست حساب را به واسطه ندهید.'
OK='https://help.openai.com/en/articles/10471989-openai-account-sharing-policy'
REGION='https://help.openai.com/en/articles/7947663-chatgpt-and-openai-api-supported-countries-and-territories'
G='https://one.google.com/terms-of-service'
DIGITS=str.maketrans('0123456789,','۰۱۲۳۴۵۶۷۸۹٬')
def fa(n):return str(n).translate(DIGITS)
def amount(n):return f'{n:,}'.translate(DIGITS)+' تومان' if n is not None else 'قیمت ثبت نشده'
def status(r):
    if r['stock'] is False:return 'not_available'
    if r.get('status_override')=='quote_expired_recheck':return 'quote_expired_recheck'
    if r['seller']=='Space Shop':return 'quote_expired_recheck'
    if r['price_toman'] is None:return 'price_unknown'
    return {'bot_catalog':'bot_catalog_observed','seller_website':'advertised_website_price','direct_seller_quote':'direct_quote_unverified','user_supplied_ad':'user_supplied_ad_unverified','seller_channel_ad':'quote_expired_recheck'}[r['source_type']]
def display(r):
    p=amount(r['price_toman'])
    if r.get('price_basis')=='starting_from':p='از '+p
    days=r['period_days']
    if days:p+=' · '+fa(days)+' روز'
    else:p+=' · مدت نامشخص'
    if r['stock'] is False:p+=' · ناموجود'
    if r['seller']=='Space Shop' or r.get('status_override')=='quote_expired_recheck':p+=' · استعلام مجدد'
    return p
def merge(d, rows=DATA):
    ids={x['id'] for x in d['CATALOG']}
    known={p['seller'] for p in d['LIVE_MARKET']['profiles']}
    assert len(rows)==len(set(r['id'] for r in rows)) and len(rows)>=67
    for r in rows:
        assert r['id'] not in ids
        policy=[['شرایط Google One',G]] if r['service'].startswith('Gemini') else [['قواعد اشتراک حساب',OK],['کشورهای پشتیبانی‌شده',REGION]]
        if r['id'].startswith(('quote58-','quote61-')):
            policy=[['شرایط Google One',G]] if r['service'].startswith('Gemini') else ([['قواعد اشتراک حساب',OK],['کشورهای پشتیبانی‌شده',REGION]] if r['service'].startswith(('ChatGPT','Codex')) else [])
            if r.get('price_native_currency'):policy.append(['نرخ ارز مبنا','https://alanchand.com/currencies-price'])
        detail='روش: '+LABEL[r['delivery']]+'؛ ضمانت اعلامی: '+r['guarantee']+'؛ منبع: '+SOURCE[r['source_type']]+'. '+r['notes']
        if type(r['stock']) is int:detail+=' موجودی اعلام‌شده: '+fa(r['stock'])+' عدد در زمان مشاهده.'
        if r['source_type']=='direct_seller_quote':detail+=' لینک تنها نشانی عمومی فروشنده است؛ متن خصوصی استعلام منتشر نمی‌شود.'
        advice='شرایط پلن رسمی و مالکیت و بازیابی حساب را جداگانه بررسی کنید. '+WARN
        if r['delivery']=='shared':advice+=' حساب اشتراکی شخصی با قواعد اشتراک حساب ناسازگار است و محرمانگی مکالمات تضمین نیست.'
        if r['delivery']=='workspace_seat':
            advice+=' اسلات عضویت مستقل در فضای کاری فروشنده است؛ ممکن است مدیر دسترسی را قطع کند. داده شخصی را ادغام نکنید. نوع Seat و سهمیه Codex را بررسی کنید.'
            policy.append(['مدیریت عضویت Business','https://help.openai.com/en/articles/8542216-managing-members-seat-types-and-roles-in-chatgpt-business'])
        if r['delivery']=='family_seat':advice+=' اشتراک خانواده شخص ثالث، نه مالکیت اشتراک؛ شرایط کشور، عضویت واقعی و کنترل مدیر خانواده بررسی شود.'
        if r['delivery']=='ready':advice+=' کنترل بازیابی و اصل پرداخت حساب آماده مستقل تأیید نشده است.'
        if r.get('price_basis')=='starting_from':advice+=' قیمت شروع است؛ پلن و هزینه نهایی مشخص نیست و با قیمت دقیق مقایسه نشود.'
        if r['period_days'] is None:advice+=' دوره اشتراک اعلام نشده؛ در مقایسه ماهانه لحاظ نشود.'
        x=dict(id=r['id'],name=r['service']+' · '+r['seller'],cat='بازار و اعتبارسنجی',region=r.get('market','ایران'),method='risk',kind='market',price=display(r),amount=r['price_toman'],unit='IRT',free=False,desc=detail,terms=advice,steps=['قیمت، نوع اشتراک و ضمانت را با فروشنده تطبیق دهید.','اطلاعات ورود و تأیید را به طرف ثالث ندهید.'],url=r['source'] or '',sources=policy,checks=[int(bool(r['source'])),int(r['price_toman'] is not None),int(r['period_days'] is not None),0,0],reviews=[],img='market',visual='تصویر مفهومی؛ نه سند رسمی',visualSource='',date=('۱۲ دی ۱۴۰۵ · ۲ ژانویه ۲۰۲۷' if r.get('observed')=='2027-01-02' else '۱۱ دی ۱۴۰۵ · ۱ ژانویه ۲۰۲۷' if r.get('observed')=='2027-01-01' else DISPLAY),guideOnly=True,quoteSourceType=r['source_type'])
        d['CATALOG'].append(x)
        d['RISK_DB']['profiles'][r['id']]=dict(level=r['risk'],reason=detail+'؛ مجوز، خرید و رضایت مستقل تأیید نشده.',action=advice,caseCount=0,scamProbability=None)
        row=dict(seller=r['seller'],service=r['service'],market=r.get('market','ایران'),plan=display(r),description=detail,observed=r.get('observed',DATE),source=r['source'],source_type=r['source_type'],status=status(r),notes=advice,display_price=display(r),authorization='not_verified',guarantee=r['guarantee'],stock=r['stock'],articleKey=r['id'],route=LABEL[r['delivery']],delivery_mode=r['delivery'],period_days=r['period_days'],price_unit_basis='total_for_stated_period' if r['period_days'] else 'unknown_period')
        if r.get('price_basis')=='starting_from':row['price_unit_basis']='starting_from'
        if r.get('price_basis'):row['price_basis']=r['price_basis']
        if r['price_toman'] is not None:row['price_toman']=r['price_toman']
        if r.get('price_native_currency'):
            for k in ('price_native','price_native_currency','fx_toman_per_unit','fx_observed'):row[k]=r[k]
        if r.get('advertised_on'):row['advertised_on']=r['advertised_on']
        d['LIVE_MARKET']['rows'].append(row)
        if r['seller'] not in known:
            d['LIVE_MARKET']['profiles'].append(dict(seller=r['seller'],market=r.get('market','ایران'),risk='استعلام / آگهی؛ بدون تأیید خرید',review='نظر مستقل معتبر برای این پیشنهاد ثبت نشده.',terms=WARN,sources=[r['source']] if r['source'] else [],articleKey=r['id']))
            known.add(r['seller'])
    return len(rows)
def dataset(rows=DATA):
    return [dict(r,status=status(r),display_price=display(r),delivery_label=LABEL[r['delivery']],source_label=SOURCE[r['source_type']],article_url='https://haj-amirreza.github.io/nabz-ai-guide/?article='+r['id']+'#guide') for r in rows]

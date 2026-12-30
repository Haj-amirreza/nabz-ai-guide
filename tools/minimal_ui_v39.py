"""Nabz 10.5.39: compact navigation and non-sticky Explore; no data or audio changes.

Apply to the verified v10.5.38 public release or the Site's dist directory.
"""
from pathlib import Path
import sys,re
P=Path(sys.argv[1] if len(sys.argv)>1 else 'dist')
html=(P/'index.html').read_text()
if 'app-v39.bundle.js' in html:
 print('Nabz 10.5.39 already applied');sys.exit(0)
assert 'app-v38.bundle.js' in html, 'Unexpected base version'
def one(s,a,b):
 if s.count(a)!=1:raise RuntimeError('Expected exactly one occurrence of '+a[:120]+'; found '+str(s.count(a)))
 return s.replace(a,b,1)
home='<div id="home-dashboard-slot"><section id="pb-lab" aria-label="داشبورد انتخاب و مقایسه شخصی"></section></div>'
html=one(html,home,'')
html=one(html,'<details class="fold home-cats-fold"><summary>پیدا کردن براساس کاربرد</summary><div id="quick" class="news-sections"></div></details>','<div id="quick" hidden></div>')
html=one(html,'<section id="nabz-quick-rank" aria-label="قیمت‌ها و ترین‌ها"></section>','')
html=one(html,'<details class="fold news-stats"><summary>آمار و پوشش پژوهش</summary><div class="stats" id="stats"></div></details>','<div id="stats" hidden></div>')
html=one(html,'<details class="fold"><summary>تمام موضوع‌ها</summary><div class="category-grid" id="categories"></div></details>','<div id="categories" hidden></div>')
html=one(html,'<div class="articles-entry"><div><b>مقاله‌ها و پرونده‌های فروشندگان</b><p>کشور، ریسک، تعرفه، نقد و پرسش‌وپاسخ؛ جدول و داشبورد تعاملی.</p></div><button data-articles-open class="primary">مشاهدهٔ مقاله‌ها</button></div>','')
# The comparison workspace lives in the comparison tab only. The exact ranking bank
# is reachable from the existing cheapest shortcut; it is no longer repeated on Home.
html=one(html,'<button class="primary articles-summary-entry" data-articles-open>مقایسه تعاملی مقاله‌ها و فروشندگان</button><div id="summary-dashboard-slot"></div>','<div id="summary-dashboard-slot"><section id="pb-lab" aria-label="داشبورد انتخاب و مقایسه شخصی"></section></div><details class="fold summary-fold" id="summary-price-rank"><summary>رتبه‌بندی قیمت‌ها و مسیرهای معتبر</summary><section id="nabz-quick-rank" aria-label="قیمت‌ها و ترین‌ها"></section></details>')
html=one(html,'<div class="explore-chips" id="explore-chips"','<div class="explore-control-group"><div class="explore-chips" id="explore-chips"')
html=one(html,'<select id="risk-filter" aria-label="سطح ریسک"></select></div></div></div>','<select id="risk-filter" aria-label="سطح ریسک"></select></div></div></div></div>')
html=html.replace('styles-v38.bundle.css?v=10.5.38&rev=3','styles-v39.bundle.css?v=10.5.39').replace('app-v38.bundle.js?v=10.5.38','app-v39.bundle.js?v=10.5.39').replace('sw-v38.js','sw-v39.js')
(P/'index.html').write_text(html)
# Keep same prices, 355 reels, audio, text, search and article records.
js=(P/'app-v38.bundle.js').read_text()
move="if(['guide','summary'].includes(p)){const h=$('#'+(p==='guide'?'home-dashboard-slot':'summary-dashboard-slot')),lab=$('#pb-lab');if(h&&lab&&lab.parentElement!==h)h.appendChild(lab)}"
oldprice="""if(t==='price'){document.querySelector('#nabz-quick-rank [data-group="cheap"]')?.setAttribute('open','');el('nabz-quick-rank').scrollIntoView({block:'start',behavior:'smooth'})}"""
newprice="""if(t==='price'){go('summary');const rank=el('summary-price-rank');rank.open=true;document.querySelector('#nabz-quick-rank [data-group="cheap"]')?.setAttribute('open','');requestAnimationFrame(()=>rank.scrollIntoView({block:'start',behavior:'smooth'}))}"""
js=one(js,move,'')
js=one(js,oldprice,newprice)
# The outer summary already describes the ranking; no repeated marketing-style heading in the fold.
js=one(js,'<h2>مدل‌ها و ترین‌ها؛ سریع ببین</h2>','<h2 class="sr-only">رتبه‌بندی قیمت‌ها</h2>')
(P/'app-v39.bundle.js').write_text(js)
# Keep standalone source counterparts available for maintenance.
if (P/'app-v38.js').exists():(P/'app-v39.js').write_text(one((P/'app-v38.js').read_text(),move,''))
if (P/'minimal-v34.js').exists():(P/'minimal-v39.js').write_text(one((P/'minimal-v34.js').read_text(),oldprice,newprice))
if (P/'articles-v35.js').exists():(P/'articles-v39.js').write_text(one((P/'articles-v35.js').read_text(),'<h2>مدل‌ها و ترین‌ها؛ سریع ببین</h2>','<h2 class="sr-only">رتبه‌بندی قیمت‌ها</h2>'))
css='''

/* v10.5.39 — one purpose per section; controls scroll with the Explore page. */
#guide #quick[hidden],#guide #stats[hidden],#guide #categories[hidden]{display:none!important}
#explore .filter-panel{position:static!important;inset:auto!important;z-index:auto!important;transform:none!important;display:grid;gap:8px;margin-block-end:12px}
#explore .explore-control-group{min-width:0;background:var(--layer);border:1px solid var(--line);border-radius:16px;padding:12px;display:grid;gap:10px;overflow:hidden}
#explore .explore-control-group .explore-chips{min-width:0;max-width:100%;margin:0;padding:2px 0 6px;gap:7px;overscroll-behavior-inline:contain}
#explore .explore-control-group .explore-filterline{margin:0;padding:0;gap:8px;align-items:center;flex-wrap:wrap}
#explore .explore-filterline button{background:var(--raised);min-height:40px;padding:8px 13px}
#explore #advanced-filters:not([hidden]){border-top:1px solid var(--line);padding-top:8px}
#explore #advanced-filters[hidden]{display:none!important}
#explore .search-wrap{margin:0;min-height:46px}
#summary-price-rank,#summary #nabz-quick-rank{scroll-margin-block-start:90px}
#summary-price-rank #nabz-quick-rank{margin:0;padding:12px}
#summary-price-rank .qr-head{margin-bottom:10px}
#summary-price-rank .qr-head p{line-height:1.75}
#summary #pb-lab{margin:14px 0 18px}
#summary #summary-dashboard-slot{min-width:0}
#summary .section-head.big{margin-bottom:14px}
#summary #pb-lab .pb-heading h2{font-size:clamp(1.15rem,3vw,1.5rem)}

/* Product/seller dialog — enough visual breathing room without losing mobile content. */
#articles-dialog #article-product-view{padding:16px 14px 28px;display:grid;gap:16px}
#articles-dialog #article-product-view[hidden]{display:none!important}
#article-product-view .mp-product-top{padding:20px;display:grid;gap:20px}
#article-product-view .mp-top-actions{gap:12px;margin:0}
#article-product-view .mp-top-actions .mp-back{margin:0;min-height:44px;padding:10px 14px}
#article-product-view .mp-product-hero{gap:20px;grid-template-columns:minmax(0,.95fr) minmax(0,1.15fr);align-items:center}
#article-product-view .mp-product-hero>div:last-child{min-width:0;display:grid;gap:10px;align-content:center}
#article-product-view .mp-product-hero h1,#article-product-view .mp-product-hero p{margin:0;line-height:1.48}
#article-product-view .mp-product-art{min-height:0;width:100%;aspect-ratio:1;border-radius:20px}
#article-product-view .mp-hero-price{margin:0;padding:13px 15px;gap:6px;border-radius:14px}
#article-product-view .mp-hero-price strong{font-size:clamp(.94rem,3.8vw,1.45rem);line-height:1.55}
#article-product-view .mp-source-note{font-size:.77rem;line-height:1.65}
#article-product-view .mp-summary{gap:10px;margin:0}
#article-product-view .mp-summary>div{padding:14px 10px;gap:8px}
#article-product-view .mp-summary>div small{font-size:.76rem;line-height:1.55}
#article-product-view .mp-summary>div b{font-size:clamp(.76rem,2.7vw,1.1rem);line-height:1.55}
#article-product-view .mp-caveat{margin:0;padding:13px 14px;line-height:1.8}
#article-product-view .mp-selects{margin:0;gap:12px;grid-template-columns:minmax(0,1.75fr) minmax(0,1fr)}
#article-product-view .mp-selects label{gap:8px;font-size:.81rem}
#article-product-view .mp-selects select,#article-product-view .mp-sellers-top select{min-height:46px;padding:10px 12px}
#article-product-view .mp-tabs{margin:0;padding:8px;gap:8px;position:static!important;inset:auto!important;z-index:auto!important;overflow:visible;display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
#article-product-view .mp-tabs button{min-width:0;white-space:normal;min-height:46px;padding:9px 5px;line-height:1.45;font-size:.78rem}
#article-product-view .mp-sellers-top{margin:0 0 12px;gap:10px;flex-wrap:wrap}
#article-product-view .mp-sellers-top label{gap:8px}
#article-product-view .mp-risk-filters{margin:0 0 13px;gap:8px;padding:6px 0;flex-wrap:wrap;white-space:normal;overflow:visible}
#article-product-view .mp-risk-filters button{min-height:44px;padding:10px 13px}
#article-product-view .mp-seller{padding:16px;margin-bottom:12px}
#article-product-view .mp-seller-head{gap:12px;padding-bottom:13px}
#article-product-view .mp-offer{padding:14px 0;gap:12px}
#article-product-view .mp-seller-meta{gap:9px}
#article-product-view .mp-seller-meta>div{padding:11px}
#article-product-view .mp-seller-actions{gap:10px}
@media(min-width:740px){#articles-dialog #article-product-view{padding:22px 24px 36px;gap:20px}#article-product-view .mp-product-top{padding:26px}#article-product-view .mp-product-hero{gap:34px}}
@media(max-width:440px){#articles-dialog #article-product-view{padding:12px 10px 24px;gap:13px}#article-product-view .mp-product-top{padding:15px;gap:16px}#article-product-view .mp-product-hero{gap:13px;grid-template-columns:minmax(0,.88fr) minmax(0,1.12fr)}#article-product-view .mp-product-hero>div:last-child{gap:8px}#article-product-view .mp-product-hero h1{font-size:clamp(1.05rem,4.4vw,1.5rem)}#article-product-view .mp-hero-price{padding:11px 9px}#article-product-view .mp-summary>div{padding:12px 7px}#article-product-view .mp-selects{gap:8px}#article-product-view .mp-tabs{gap:5px;padding:6px}#article-product-view .mp-tabs button{font-size:.72rem}#explore .explore-control-group{padding:9px;gap:8px}}
@media(max-width:360px){#article-product-view .mp-product-hero{grid-template-columns:minmax(0,1fr);justify-items:center}#article-product-view .mp-product-hero>div:last-child{width:100%}#article-product-view .mp-product-art{width:58%;max-width:170px}#article-product-view .mp-selects{grid-template-columns:1fr}#article-product-view .mp-tabs{grid-template-columns:1fr 1fr}}
'''
(P/'minimal-cleanup-v39.css').write_text(css)
(P/'styles-v39.bundle.css').write_text((P/'styles-v38.bundle.css').read_text()+css)
(P/'sw-v39.js').write_text((P/'sw-v38.js').read_text().replace('nabz-assets-v38','nabz-assets-v39'))
print('Nabz v10.5.39: UI cleanup complete; original data and music unchanged.')

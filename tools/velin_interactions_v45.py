"""Nabz v10.5.45. Adapt Velin's MIT filter chips, metrics, and chart legend
interaction patterns to the existing static RTL application.
Reference: taymakz/velin@880c4ba2f1403c59925c4c13dfdaace7a4487f9d
packages/ui/src/components/{filters/filters-chip.tsx,metric.tsx,
progress.tsx,charts/chart-legend-hover.tsx,charts/series-hover-dim.tsx}.
No admin demo data, React runtime, or fictitious trend metrics imported.
MIT notice: vendor/LICENSE-velin.txt.
"""
from pathlib import Path
import sys
P=Path(sys.argv[1] if len(sys.argv)>1 else 'dist')
def one(s,a,b):
    if s.count(a)!=1: raise RuntimeError(f'{s.count(a)} matches: {a[:160]}')
    return s.replace(a,b,1)
h=(P/'index.html').read_text()
if 'app-v45.bundle.js' in h:
    print('Already v45');sys.exit(0)
assert 'app-v44.bundle.js' in h
s=(P/'app-v44.bundle.js').read_text()
# One shared percent formatter; an unmeasured denominator never becomes a percentage.
prefix="""/* Velin-inspired metric/legend/filter adaptation; MIT notice in vendor/LICENSE-velin.txt. */
window.NabzVelin45=(()=>{
 const ratio=(n,total)=>Number.isFinite(n)&&Number.isFinite(total)&&total>0?Math.max(0,Math.min(100,n/total*100)):null;
 const percent=(n,total)=>{const x=ratio(n,total);return x===null?'—':new Intl.NumberFormat('fa-IR',{maximumFractionDigits:1}).format(x)+'٪'};
 return {ratio,percent};
})();
"""
s=prefix+s
# Article-local cover history. Stable within a rendered results list, isolated from reel/Explore.
s=one(s,"function previewOf(x,e,p){const a=prev.slice(),b=prevHue.slice();prev=[];prevHue=[];try{return choose(x,e,p)}finally{prev=a;prevHue=b}}",
"""let articlePrev=[],articleHue=[];
 function resetArticle(){articlePrev=[];articleHue=[]}
 function previewOf(x,e,p,article=false){const a=prev.slice(),b=prevHue.slice();prev=article?articlePrev.slice():[];prevHue=article?articleHue.slice():[];try{const result=choose(x,e,p);if(article){articlePrev=prev.slice();articleHue=prevHue.slice()}return result}finally{prev=a;prevHue=b}}""")
s=one(s,"return {reset,choose,previewOf,metaphorArt};","return {reset,choose,previewOf,metaphorArt,resetArticle};")
s=one(s,"function mark(r){if(r.x)","function mark(r,article=false){if(r.x)")
s=one(s,"cover=window.NabzCover42.previewOf(r.x,e,p);","cover=window.NabzCover42.previewOf(r.x,e,p,article);")
s=one(s,"const list=rows.slice(0,limit);by('article-list')","const list=rows.slice(0,limit);window.NabzCover42.resetArticle();by('article-list')")
s=one(s,"+mark(r)+'<span class=\"a-list-copy\">","+mark(r,true)+'<span class=\"a-list-copy\">")
# Different brand aliases can point to the exact same artwork; compare actual source too.
s=one(s,"let selected=methods.find(v=>!prev.includes(v.key))||methods[0]||obj;\n  prev.push(selected.key);","const identity=v=>v.key.startsWith('obj:')?v.key:v.src;let selected=methods.find(v=>!prev.includes(identity(v)))||methods[0]||obj;\n  prev.push(identity(selected));")
# Match the summary's 'unknown' fallback for missing risk profiles.
s=one(s,"(!risk||window.RISK_DB.profiles[x.id]?.level===risk)","(!risk||(window.RISK_DB.profiles[x.id]?.level||'unknown')===risk)")
# Better search: same normalization and split-token semantics across the entire directory.
s=one(s,"(!q||normalize([r.name,r.desc,r.region,r.price].join(' ')).includes(q))","NabzVelin40.matches([r.name,r.desc,r.region,r.price,r.cat,r.kind,r.method].join(' '),by('article-q').value)")
s=one(s,"const q=normalize(mpQuery),ps=mpData().filter(p=>(mpMode==='all'||mpMode===p.mode)&&(!q||normalize(p.name).includes(q)||p.rows.some(r=>normalize(r.seller+' '+r.plan).includes(q))));","""const all=mpData(),q=mpQuery,matching=all.filter(p=>NabzVelin40.matches(p.name+' '+mpModes[p.mode],q)||p.rows.some(r=>NabzVelin40.matches([p.name,r.seller,r.plan,r.market].join(' '),q))),ps=matching.filter(p=>mpMode==='all'||mpMode===p.mode);
  productsRoot.querySelectorAll('[data-mp-mode]').forEach(x=>{const k=x.dataset.mpMode,count=matching.filter(p=>k==='all'||p.mode===k).length;const label=k==='all'?'همه':mpModes[k];x.textContent=label+' · '+N(count);x.setAttribute('aria-label',label+'، '+N(count)+' گروه')});""")
# Active-filter chips: include the filters set by the charts even when advanced panel is closed.
s=one(s,"['article-kind','article-method','article-coverage'],by('article-quick-country')","['article-risk','article-country','article-kind','article-method','article-coverage','article-label'],by('article-quick-country')")
s=one(s,"['type','sort','region','method','risk-filter'],document.querySelector","['type','sort','region','method','risk-filter','explore-tag'],document.querySelector")
# Article chart legend shows actual share alongside count, and selection state.
s=one(s,"'<button data-risk-pick=\"'+g.key+'\" aria-label=\"'+E(riskText[g.key])+'\"><i style=\"background:'+riskColors[g.key]+'\"></i><span>'+E(riskText[g.key])+'</span><b>'+N(g.n)+'</b></button>'",
"""'<button type="button" class="nv45-legend" data-risk-pick="'+g.key+'" data-nv45-count="'+g.n+'" data-nv45-label="'+E(riskText[g.key])+'" data-nv45-pct="'+NabzVelin45.percent(g.n,total)+'" aria-pressed="'+(by('article-risk').value===g.key)+'" aria-label="'+E(riskText[g.key])+'، '+N(g.n)+' پرونده، '+NabzVelin45.percent(g.n,total)+'"><i style="background:'+riskColors[g.key]+'"></i><span>'+E(riskText[g.key])+'</span><b>'+N(g.n)+'<small>'+NabzVelin45.percent(g.n,total)+'</small></b></button>'""")
s=one(s,"'<button class=\"a-country-bar\" data-country-pick=\"'+E(c.name)+'\"><span>'+regionMarkup(c.name)+'</span><b>'+N(c.n)+'</b>'",
"""'<button type="button" class="a-country-bar" data-country-pick="'+E(c.name)+'" aria-pressed="'+(by('article-country').value===c.name)+'"><span>'+regionMarkup(c.name)+'</span><b>'+N(c.n)+' <small>'+NabzVelin45.percent(c.n,total)+'</small></b>'""")
s=one(s,"کشور/منطقه گزارش‌شده؛ نه لزوماً محل ثبت شرکت.","سهم از پرونده‌های همین فهرست؛ پوشش کشورها ممکن است هم‌پوشانی داشته باشد.")
# Evidence is an actual completeness bar, not a probability.
s=one(s,"+'<small>شواهد</small></span></button>').join('')",
"""+'<small>شواهد</small>'+(completion(r)==null?'':meter(completion(r)*100,'var(--nb44-chart-1)'))+'</span></button>').join('')""")
# Summary legends + category bars navigate to filtered Explore, not additional redundant pages.
s=one(s,"legend.push('<div><i style=\"--segment:'+palette[i]+'\"></i><span>'+esc(window.riskLevelLabels[l]||l)+'</span><b>'+num(v)+'</b></div>')",
"""legend.push('<button type="button" class="nv45-legend" data-nv45-risk="'+l+'" data-nv45-count="'+v+'" data-nv45-label="'+esc(window.riskLevelLabels[l]||l)+'" data-nv45-pct="'+NabzVelin45.percent(v,data.length)+'" aria-label="'+esc(window.riskLevelLabels[l]||l)+'، '+num(v)+' مسیر، '+NabzVelin45.percent(v,data.length)+'؛ مشاهده نتایج"><i style="--segment:'+palette[i]+'"></i><span>'+esc(window.riskLevelLabels[l]||l)+'</span><b>'+num(v)+'<small>'+NabzVelin45.percent(v,data.length)+'</small></b></button>')""")
s=one(s,"تعداد ثبت‌شده، نه احتمال کلاهبرداری</p><div class=\"donut-legend\">","سهم از مسیرهای ثبت‌شده، نه احتمال کلاهبرداری. برای مشاهده مسیرها رده را انتخاب کن.</p><div class=\"donut-legend\">")
s=one(s,"چهار دسته با بیشترین مسیر ثبت‌شده</p>","چهار دسته با بیشترین مسیر ثبت‌شده؛ درصد از کل فهرست. هر ردیف قابل انتخاب است.</p>")
s=one(s,"'<div class=\"summary-bar-row\"><span>'+esc(x.name)+'</span><b>'+num(x.value)+'</b><div><i style=\"width:'+Math.round(x.value/top*100)+'%;background:'+x.color+'\"></i></div></div>'",
"""'<button type="button" class="summary-bar-row" data-nv45-cat="'+esc(x.name)+'"><span>'+esc(x.name)+'</span><b>'+num(x.value)+' · '+NabzVelin45.percent(x.value,data.length)+'</b><div><i style="width:'+NabzVelin45.ratio(x.value,data.length)+'%;background:'+x.color+'"></i></div></button>'""")
# Reviews have a meter only when the source provides an actual positive percentage; stars stay stars.
s=one(s,"<b>'+E(reviewLabel)+'</b>'+(review?","<b>'+E(reviewLabel)+'</b>'+(Number.isFinite(review?.positive)?meter(review.positive,'var(--nb44-chart-2)'):'')+(review?")
s=one(s,"<strong>'+E(mpReviewText(r.review))+'</strong><small>","<strong>'+E(mpReviewText(r.review))+'</strong>'+(Number.isFinite(r.review?.positive)?meter(r.review.positive,'var(--nb44-chart-2)'):'')+'<small>")
s=one(s,"meter(score*100,riskColors[r.risk])","meter(score*100,'var(--nb44-chart-1)')")
# Sort evidence separately from risk and satisfaction; show counts per filter in the current group.
s=one(s,"let rows=v.rows.filter(r=>(!mpCountry||r.market===mpCountry)&&(mpRisk==='all'||mpRisk==='official'&&r.official||mpRisk==='lower'&&['direct','conditional'].includes(r.risk)));",
"""const countryRows=v.rows.filter(r=>!mpCountry||r.market===mpCountry),riskMatch=(r,k)=>k==='all'||k==='official'&&r.official||k==='lower'&&['direct','conditional'].includes(r.risk);
  let rows=countryRows.filter(r=>riskMatch(r,mpRisk));""")
s=one(s,"mpSort==='reviews'?(a,b)=>","mpSort==='evidence'?(a,b)=>(completion(b.rec)??-1)-(completion(a.rec)??-1)||mpRiskRank(a)-mpRiskRank(b):mpSort==='reviews'?(a,b)=>")
s=one(s,'<option value="reviews">درصد مثبت ثبت‌شده</option>','<option value="reviews">درصد مثبت ثبت‌شده</option><option value="evidence">کامل‌بودن شواهد</option>')
s=one(s,"(k===mpRisk)+'\">'+t+'</button>'","(k===mpRisk)+'\">'+t+' · '+N(countryRows.filter(r=>riskMatch(r,k)).length)+'</button>'")
# Accessible price scatter; point selection reveals exact reference and price. No temporal trend.
s=one(s,"rows.map(r=>'<i title=\"'+E(r.seller+' · '+r.price)+'\" style=\"--at:'+((r.value-range[0])/(range[1]-range[0])*100).toFixed(2)+'%;--dot:'+riskColors[r.risk]+'\"></i>').join('')",
"""rows.filter(r=>Number.isFinite(r.value)).map(r=>'<button type="button" class="nv45-price-point" data-nv45-price="'+E(r.seller+' · '+r.market+' · '+r.price)+'" aria-label="'+E(r.seller+' · '+r.market+' · '+r.price)+'" style="--at:'+((r.value-range[0])/(range[1]-range[0])*100).toFixed(2)+'%;--dot:'+riskColors[r.risk]+'"></button>').join('')""")
s=one(s,'class="mp-scatter-track" role="img"','class="mp-scatter-track" role="group"')
s=one(s,"+E(mpMoney(range[1]))+'</small></div></div>':'';","+E(mpMoney(range[1]))+'</small></div><p class=\"nv45-price-readout\" aria-live=\"polite\">برای دیدن قیمت هر پیشنهاد، نقطه را انتخاب کن.</p></div>':'';")
# Velin-style shared chart hover/focus state with a reduced-motion-safe CSS transition.
s+="""
;(()=>{const by=id=>document.getElementById(id);
 function chartFocus(b){const box=b.closest('.a-stat-block,.summary-distribution');if(!box)return;const pie=box.querySelector('.a-pie,.donut-v8'),cap=pie?.querySelector(':scope>div');if(!cap)return;if(!cap.dataset.nv45Original)cap.dataset.nv45Original=cap.innerHTML;
  cap.replaceChildren();const strong=document.createElement('b'),label=document.createElement('small');strong.textContent=num(Number(b.dataset.nv45Count));label.textContent=b.dataset.nv45Pct;cap.append(strong,label);pie.classList.add('nv45-chart-focus');box.querySelectorAll('.nv45-legend').forEach(x=>x.classList.toggle('nv45-muted',x!==b));
 }
 function chartReset(b){const box=b.closest('.a-stat-block,.summary-distribution');if(!box)return;const pie=box.querySelector('.a-pie,.donut-v8'),cap=pie?.querySelector(':scope>div');if(cap?.dataset.nv45Original){cap.innerHTML=cap.dataset.nv45Original;delete cap.dataset.nv45Original}pie?.classList.remove('nv45-chart-focus');box.querySelectorAll('.nv45-muted').forEach(x=>x.classList.remove('nv45-muted'))}
 function price(b){const out=b.closest('.mp-scatter')?.querySelector('.nv45-price-readout');if(out)out.textContent=b.dataset.nv45Price}
 document.addEventListener('pointerover',e=>{const b=e.target.closest('.nv45-legend,[data-nv45-price]');if(!b||b.contains(e.relatedTarget))return;b.dataset.nv45Price!==undefined?price(b):chartFocus(b)});
 document.addEventListener('pointerout',e=>{const b=e.target.closest('.nv45-legend');if(b&&!b.contains(e.relatedTarget)&&!b.matches(':focus-visible'))chartReset(b)});
 document.addEventListener('focusin',e=>{const b=e.target.closest('.nv45-legend,[data-nv45-price]');if(b)b.dataset.nv45Price!==undefined?price(b):chartFocus(b)});
 document.addEventListener('focusout',e=>{const b=e.target.closest('.nv45-legend');if(b)chartReset(b)});
 document.addEventListener('click',e=>{const point=e.target.closest('[data-nv45-price]');if(point){price(point);return}
  const b=e.target.closest('[data-nv45-risk],[data-nv45-cat]');if(!b)return;
  for(const id of ['query','category','type','region','method','risk-filter','explore-tag'])if(by(id))by(id).value='';
  if(by('sort'))by('sort').value='default';if(b.dataset.nv45Risk)by('risk-filter').value=b.dataset.nv45Risk;if(b.dataset.nv45Cat)by('category').value=b.dataset.nv45Cat;
  document.querySelectorAll('[data-explore-chip]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.exploreChip===by('category').value)));go('explore');
 });
})();
"""
css="""
/* Velin-inspired semantic chart interaction, responsive metrics and removable filters. */
.nv40-active button{min-height:40px;border-radius:10px;font-weight:650;transition:background .18s ease, border-color .18s ease}
.nv40-active button:hover,.nv40-active button:focus-visible{border-color:var(--nb44-button);background:var(--nb44-surface)}
#summary .donut-legend .nv45-legend,#summary .summary-bar-row{display:grid;text-align:start;grid-template-columns:12px minmax(0,1fr) auto;align-items:center;gap:7px;min-height:44px;width:100%;border:1px solid transparent;border-radius:10px;padding:5px 7px;background:transparent;color:var(--nb44-ink);font:inherit;cursor:pointer}
#summary .summary-bar-row{grid-template-columns:minmax(0,1fr) auto;margin:3px 0!important;padding:8px;gap:6px;min-height:52px}
#summary .summary-bar-row>div{grid-column:1/-1;width:100%}
.nv45-legend b{display:grid;justify-items:end;font-variant-numeric:tabular-nums;white-space:nowrap;line-height:1.28}
.nv45-legend b small,.a-country-bar b small{font-size:.72rem;color:var(--nb44-muted)!important;font-weight:500;white-space:nowrap}
#summary .nv45-legend:hover,#summary .summary-bar-row:hover,#summary .nv45-legend:focus-visible,#summary .summary-bar-row:focus-visible,#articles-dialog .nv45-legend[aria-pressed=true],#articles-dialog .a-country-bar[aria-pressed=true]{background:var(--nb44-soft)!important;outline:1px solid var(--nb44-button);outline-offset:0}
.nv45-legend{transition:opacity .2s ease,background .18s ease;min-height:44px!important}
.nv45-legend.nv45-muted{opacity:.68}
.nv45-chart-focus .donut-caption,.nv45-chart-focus>div{display:grid;justify-content:center;align-content:center;gap:3px;line-height:1.2}
.nv45-chart-focus small{font-size:.78rem;color:var(--nb44-muted)!important}
#articles-dialog .a-list-evidence{flex-wrap:wrap}
#articles-dialog .a-list-evidence .a-meter{flex-basis:100%;width:100%;min-width:50px;height:5px}
#articles-dialog .a-stat-block .a-country-bar{min-height:48px}
.a-meter i,.summary-bar-row i{transition:width .24s cubic-bezier(.2,.8,.2,1)}
#articles-dialog .mp-risk-filters button,#articles-dialog .mp-modes button{min-height:44px;white-space:nowrap}
#articles-dialog .mp-seller-meta>div{min-width:0;gap:6px}
#articles-dialog .mp-review-row .a-meter{grid-column:1/-1;height:7px}
#articles-dialog .mp-scatter-track{height:18px;margin-block:8px;background:var(--nb44-soft)}
#articles-dialog .nv45-price-point{position:absolute;left:var(--at);top:50%;width:28px;height:28px;display:grid;place-items:center;transform:translate(-50%,-50%);border:0;background:transparent;padding:0;touch-action:manipulation;z-index:1}
#articles-dialog .nv45-price-point::after{content:"";width:12px;height:12px;background:var(--dot);border:2px solid var(--nb44-surface);border-radius:50%;box-shadow:0 0 0 1px var(--dot);transition:transform .18s ease}
#articles-dialog .nv45-price-point:is(:hover,:focus-visible){z-index:3;outline:none}
#articles-dialog .nv45-price-point:is(:hover,:focus-visible)::after{transform:scale(1.35);outline:2px solid var(--nb44-ink);outline-offset:2px}
#articles-dialog .nv45-price-readout{font-size:.8rem;color:var(--nb44-ink);margin:2px 0 0;min-height:2.2em;line-height:1.45;overflow-wrap:anywhere}
@media(max-width:599px){
 #articles-dialog .a-risk-chart{grid-template-columns:94px minmax(0,1fr);gap:8px}
 #articles-dialog .a-pie{width:94px}
 #articles-dialog .a-legend .nv45-legend{font-size:.72rem;grid-template-columns:8px minmax(0,1fr) auto;gap:4px;padding-block:4px}
 #articles-dialog .a-list-evidence .a-meter{max-width:76px}
 #summary .donut-legend .nv45-legend{min-height:42px}
 #summary .summary-kpi{justify-content:space-between}
}
@media(max-width:359px){#articles-dialog .a-risk-chart{grid-template-columns:1fr;justify-items:center}}
@media(prefers-reduced-motion:reduce){.nv45-legend,.nv40-active button,.a-meter i,.summary-bar-row i,.nv45-price-point::after{transition:none!important}}
"""
# Write only after all transformations have validated.
h=h.replace('styles-v44.bundle.css?v=10.5.44&rev=3','styles-v45.bundle.css?v=10.5.45').replace('app-v44.bundle.js?v=10.5.44&rev=3','app-v45.bundle.js?v=10.5.45').replace('sw-v44.js','sw-v45.js')
(P/'app-v45.bundle.js').write_text(s)
(P/'styles-v45.bundle.css').write_text((P/'styles-v44.bundle.css').read_text()+'\n'+css)
(P/'sw-v45.js').write_text((P/'sw-v44.js').read_text().replace('nabz-assets-v44','nabz-assets-v45'))
(P/'index.html').write_text(h)
print('v45: semantic chart navigation, percentage/metric display, filter counts, seller evidence sort, accessible offer points, separate article cover sequence.')

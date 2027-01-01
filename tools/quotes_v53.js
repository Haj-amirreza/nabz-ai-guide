/* Original UI on immutable seller-quote snapshot. No fake live financial history. */
(()=>{
 const $=id=>document.getElementById(id),nf=new Intl.NumberFormat('fa-IR'),f=n=>nf.format(n);
 const rows=JSON.parse($('n53-quote-data').textContent),cards=Array.from($('quotes').children),byId=new Map(rows.map((r,i)=>[r.id,cards[i]]));
 const norm=s=>String(s??'').normalize('NFKC').replace(/[۰-۹]/g,c=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(c)).replace(/[٠-٩]/g,c=>'٠١٢٣٤٥٦٧٨٩'.indexOf(c)).replace(/[يى]/g,'ی').replace(/ك/g,'ک').replace(/[\u200c\u200d]/g,' ').toLowerCase().trim();
 const num=s=>{const t=norm(s).replace(/[٬,\s]/g,'');return !t?null:/^\d+$/.test(t)&&Number.isSafeInteger(Number(t))?Number(t):NaN};
 const add=(e,tag,v)=>{const n=document.createElement(tag);n.textContent=v;e.append(n);return n};
 const available=r=>Number.isFinite(r.price_toman)&&!['not_available','quote_expired_recheck','price_unknown'].includes(r.status);
 const terms=r=>[r.service,r.period_days,r.delivery].join('|');
 const names={ready:'آماده',personal:'شخصی',shared:'اشتراکی',workspace_seat:'اسلات',family_seat:'فمیلی',unknown:'نامشخص',api:'بسته API'};
 let view='cards',pick='',current=[],lastRemoved=null;
 const service=$('n53-service');[...new Set(rows.map(r=>r.service))].sort().forEach(x=>{const o=add(service,'option',x);o.value=x});
 const colors={ready:'#4779d4',personal:'#14967f',shared:'#ba7850',workspace_seat:'#9772bd',family_seat:'#3597a8',unknown:'#7a889b',api:'#287aa8'};
 function rangeLabel(){const n=Number($('n53-quote-range').value),max=Number($('n53-quote-range').max);$('n53-quote-range-value').textContent=n===max?'بدون سقف':f(n)+' تومان';$('n53-quote-range').setAttribute('aria-valuetext',$('n53-quote-range-value').textContent)}
 function compare(a,b){const sa=terms(a),sb=terms(b);return sa.localeCompare(sb,'fa')||((a.price_toman??Infinity)-(b.price_toman??Infinity))||a.seller.localeCompare(b.seller,'fa')}
 function chart(base){
  const n=base.length;const by={};for(const r of base)by[r.delivery]=(by[r.delivery]||0)+1;
  $('n53-chart-total').textContent=f(n);$('n53-chart-note').textContent=n?'تعداد مشاهده‌ها؛ نه درصد اعتماد یا موجودی زنده':'داده‌ای مطابق فیلترها نیست';
  const legend=$('n53-legend');legend.replaceChildren();let angle=0,stops=[];
  for(const key of Object.keys(names)){const c=by[key]||0;if(!c)continue;const pct=c*100/n,end=angle+pct;stops.push(colors[key]+' '+angle+'% '+end+'%');angle=end;const b=add(legend,'button','');b.type='button';b.dataset.delivery=key;b.setAttribute('aria-pressed',String(pick===key));const dot=add(b,'i','');dot.style.background=colors[key];const label=add(b,'span',names[key]);add(b,'b',f(c)+' · '+f(Math.round(pct))+'٪')}
  $('n53-donut').style.background=stops.length?'conic-gradient('+stops.join(',')+')':'var(--line)';
 }
 function render(){
  const q=norm($('qs').value),d=$('qd').value,p=$('qp').value,m=$('n53-service').value,s=$('qsort').value;
  const min=num($('n53-qmin').value),max=num($('n53-qmax').value),bad=Number.isNaN(min)||Number.isNaN(max)||(min!==null&&max!==null&&min>max);
  $('n53-qerror').hidden=!bad;
  const base=rows.filter(r=>!bad&&(!q||norm([r.service,r.seller,r.notes,r.display_price].join(' ')).includes(q))&&(!d||r.delivery===d)&&(!p||String(r.period_days??'unknown')===p)&&(!m||r.service===m)&&(!$('n53-qavailable').checked||available(r))&&((min===null&&max===null)||Number.isFinite(r.price_toman)&&(min===null||r.price_toman>=min)&&(max===null||r.price_toman<=max)));
  if(pick&&!base.some(r=>r.delivery===pick))pick='';
  chart(base);
  const a=base.filter(r=>!pick||r.delivery===pick);
  const comparable=!!m&&!!p&&p!=='unknown'&&!!d;
  $('n53-price-note').textContent=comparable?'همان مدل، روش و دوره؛ اختلاف قیمت ثبت‌شده، نه تغییر زمانی.':'برای رتبه‌بندی واقعی، مدل، روش تحویل و دوره یکسان را انتخاب کنید. با فیلترهای دیگر، نتایج در گروه‌های جدا می‌مانند.';
  const sortDiff=(x,y)=>{if(s==='default')return rows.indexOf(x)-rows.indexOf(y);const aa=available(x)&&x.price_basis!=='starting_from',bb=available(y)&&y.price_basis!=='starting_from';if(aa!==bb)return aa?-1:1;if(!comparable&&terms(x)!==terms(y))return terms(x).localeCompare(terms(y),'fa');return (s==='desc'?-1:1)*((x.price_toman??Infinity)-(y.price_toman??Infinity))||compare(x,y)};
  a.sort(sortDiff);current=a;
  const set=new Set(a.map(r=>r.id));for(const r of rows){const e=byId.get(r.id);e.hidden=!set.has(r.id);e.style.display=set.has(r.id)?'':'none'}
  for(const r of a)$('quotes').append(byId.get(r.id));
  $('qcount').textContent=f(a.length)+' مشاهده از '+f(rows.length);$('n53-empty').hidden=a.length!==0;
  $('quotes').hidden=view!=='cards';$('n53-tablewrap').hidden=view!=='table';$('n53-view').textContent=view==='cards'?'نمای جدول':'نمای کارت';$('n53-view').setAttribute('aria-pressed',String(view==='table'));
  if(view==='table'){const tb=$('n53-rows');tb.replaceChildren();for(const r of a){const tr=add(tb,'tr','');const td=add(tr,'td','');const link=add(td,'a',r.service);link.href=r.article_url;add(td,'small',r.seller);add(tr,'td',r.display_price);add(tr,'td',r.delivery_label);add(tr,'td',r.guarantee);add(tr,'td',r.status==='quote_expired_recheck'?'استعلام منقضی':r.status==='not_available'?'ناموجود':r.source_label)}}
  const known=a.filter(r=>available(r)&&r.price_basis!=='starting_from'),prices=comparable?known.map(x=>x.price_toman):[];
  $('n53-low').textContent=prices.length?f(Math.min(...prices))+' تومان':'—';$('n53-high').textContent=prices.length?f(Math.max(...prices))+' تومان':'—';$('n53-spread').textContent=prices.length&&Math.min(...prices)>0?f(Math.round((Math.max(...prices)/Math.min(...prices)-1)*100))+'٪':'—';
  const out=$('n53-bars');out.replaceChildren();if(comparable&&known.length){const largest=Math.max(...prices,1);for(const r of known.slice(0,12)){const li=add(out,'li','');add(li,'b',r.seller+' · '+f(r.price_toman)+' تومان');const track=add(li,'div','');const fill=add(track,'i','');fill.style.width=(100*r.price_toman/largest)+'%';track.setAttribute('aria-hidden','true')}}else add(out,'li',comparable?'قیمت قابل مقایسه ثبت نشده.':'ابتدا مدل، دوره و روش تحویل را یکسان کنید.');
  $('n53-table').querySelectorAll('th').forEach(t=>t.removeAttribute('aria-sort'));
  if(comparable&&s!=='default')$('n53-priceheading').setAttribute('aria-sort',s==='asc'?'ascending':'descending');
 }
 function reset(){const form=$('quote-filter');form.reset();pick='';$('n53-qmin').value='';$('n53-qmax').value='';$('n53-quote-range').value=$('n53-quote-range').max;rangeLabel();render()}
 $('quote-filter').addEventListener('submit',e=>{e.preventDefault();render()});
 for(const id of ['qs','n53-qmin','n53-qmax'])$(id).addEventListener('input',render);
 for(const id of ['qd','qp','qsort','n53-service','n53-qavailable'])$(id).addEventListener('change',()=>{if(id==='qd')pick='';render()});
 $('n53-view').onclick=()=>{view=view==='cards'?'table':'cards';render()};$('n53-reset').onclick=reset;
 $('n53-legend').onclick=e=>{const b=e.target.closest('button[data-delivery]');if(!b)return;pick=pick===b.dataset.delivery?'':b.dataset.delivery;render();const next=$('n53-legend').querySelector('[data-delivery="'+b.dataset.delivery+'"]');next?.focus({preventScroll:true})};
 $('n53-quote-range').addEventListener('input',()=>{const r=$('n53-quote-range');$('n53-qmax').value=r.value===r.max?'':r.value;rangeLabel()});
 $('n53-quote-range').addEventListener('change',render);
 $('n53-theme').onclick=()=>{const e=document.documentElement;const now=e.dataset.theme|| (matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');e.dataset.theme=now==='dark'?'light':'dark';$('n53-theme').setAttribute('aria-pressed',String(e.dataset.theme==='dark'));try{localStorage.setItem('n53-quote-theme',e.dataset.theme)}catch{}};
 try{const t=localStorage.getItem('n53-quote-theme');if(['dark','light'].includes(t))document.documentElement.dataset.theme=t}catch{}
 $('n53-theme').setAttribute('aria-pressed',String((document.documentElement.dataset.theme|| (matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'))==='dark'));
 rangeLabel();render();
})();

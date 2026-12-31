/* Nabz v53: shared state helpers; no external runtime. */
window.Nabz53=(()=>{
 const by=id=>document.getElementById(id);
 const fa=n=>new Intl.NumberFormat('fa-IR').format(n);
 const digits=s=>String(s??'').replace(/[۰-۹]/g,c=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(c)).replace(/[٠-٩]/g,c=>'٠١٢٣٤٥٦٧٨٩'.indexOf(c)).replace(/[٬,\s]/g,'');
 const parse=s=>{const t=digits(s);return t===''?null:/^\d+$/.test(t)&&Number.isSafeInteger(Number(t))?Number(t):NaN};
 let rowMap=null,core=null;
 function monthly(x){
   if(!x||x.unit!=='IRT'||!Number.isFinite(x.amount)||x.amount<0)return null;
   const source=window.LIVE_MARKET?.rows;
   if(core!==source){core=source;rowMap=new Map((source||[]).filter(r=>r.articleKey&&r.period_days!=null).map(r=>[r.articleKey,r]))}
   const r=rowMap?.get(x.id);
   if(r)return r.period_days===30&&!['quote_expired_recheck','not_available','user_supplied_ad_unverified'].includes(r.status)?x.amount:null;
   const p=digits(x.price);
   if(/آرشیو|ناموجود|نامشخص|منقضی|غیرفعال|دقیقثبتنشده|استعلاممجدد/.test(p))return null;
   return /^\d+تومان·(?:30روز|یکماه)(?:$|[؛.])/.test(p)?x.amount:null;
 }
 function budgetMatch(x,id){const el=by(id);if(!el||!el.value.trim())return true;const max=parse(el.value);const v=monthly(x);return Number.isFinite(max)&&v!==null&&v<=max}
 function budgetMarkup(scope){
  return '<fieldset class="n53-budget n53-surface"><legend>سقف قیمت ۳۰روزه (تومان)</legend><label>مبلغ دقیق<input id="n53-'+scope+'-budget" type="text" inputmode="numeric" placeholder="بدون سقف" autocomplete="off"></label><button class="n53-btn" type="button" id="n53-'+scope+'-budget-clear">پاک کردن</button><label class="n53-range-wrap"><output id="n53-'+scope+'-budget-output">بدون سقف</output><input id="n53-'+scope+'-budget-range" type="range" min="0" max="20000000" step="250000" value="20000000" aria-label="سقف تقریبی قیمت سی روزه؛ آخر بازه بدون سقف"></label><small>فقط قیمت تومانی با دورهٔ مشخص ۳۰ روز. قیمت نامشخص، ناموجود و منقضی کنار می‌رود.</small><small id="n53-'+scope+'-budget-error" role="status" hidden>فقط عدد صحیح صفر یا بیشتر وارد کنید.</small></fieldset>';
 }
 function syncBudget(scope){const el=by('n53-'+scope+'-budget');if(!el)return;const range=by(el.id+'-range'),out=by(el.id+'-output'),err=by(el.id+'-error'),n=parse(el.value);err.hidden=!Number.isNaN(n);el.setAttribute('aria-invalid',String(Number.isNaN(n)));out.textContent=n===null?'بدون سقف':Number.isFinite(n)?fa(n)+' تومان':'مبلغ نامعتبر';range.value=n===null||!Number.isFinite(n)?range.max:Math.min(Number(range.max),n);range.setAttribute('aria-valuetext',out.textContent)}
 function wireBudget(scope,callback){const el=by('n53-'+scope+'-budget');if(!el||el.dataset.wired)return;el.dataset.wired='true';const r=by(el.id+'-range');let timer;el.addEventListener('input',()=>{syncBudget(scope);clearTimeout(timer);timer=setTimeout(callback,100)});r.addEventListener('input',()=>{el.value=Number(r.value)===Number(r.max)?'':r.value;syncBudget(scope)});r.addEventListener('change',()=>callback());by(el.id+'-clear').onclick=()=>{el.value='';syncBudget(scope);callback()};syncBudget(scope)}
 function orb(){return '<span class="n53-orb" aria-hidden="true">'+Array.from({length:25},(_,i)=>'<i style="--n53-i:'+i+'"></i>').join('')+'</span>'}
 let undoTimer,undoAction=null;
 function hideUndo(){const b=by('n53-undo');if(b)b.hidden=true;undoAction=null;clearTimeout(undoTimer)}
 function undo(message,fn){let el=by('n53-undo');if(!el){el=document.createElement('div');el.id='n53-undo';el.hidden=true;el.innerHTML='<span role="status" aria-live="polite"></span><button type="button">بازگردانی</button>';document.body.append(el);el.querySelector('button').onclick=()=>{const f=undoAction;hideUndo();if(f)f()};}
 el.querySelector('span').textContent=message;undoAction=fn;el.hidden=false;clearTimeout(undoTimer);undoTimer=setTimeout(hideUndo,8000)}
 function glass(){const el=by('n53-glass');let saved=null;try{saved=localStorage.getItem('nabz-v53-glass')}catch{}
  const weak=(navigator.hardwareConcurrency&&navigator.hardwareConcurrency<=4)||(navigator.deviceMemory&&navigator.deviceMemory<=4);
  const supported=!!window.CSS&&(CSS.supports('backdrop-filter','blur(8px)')||CSS.supports('-webkit-backdrop-filter','blur(8px)'));
  const reduce=matchMedia('(prefers-reduced-motion: reduce)');
  const apply=()=>{const on=supported&&!reduce.matches&&(saved==='on'||saved===null&&!weak);document.documentElement.dataset.n53Glass=on?'on':'off';if(el){el.checked=on;el.disabled=!supported||reduce.matches;el.setAttribute('aria-label','جلوه شیشه‌ای سبک')}};
  if(el)el.addEventListener('change',()=>{saved=el.checked?'on':'off';try{localStorage.setItem('nabz-v53-glass',saved)}catch{}apply()});if(reduce.addEventListener)reduce.addEventListener('change',apply);else reduce.addListener?.(apply);apply();
 }
 document.addEventListener('visibilitychange',()=>document.documentElement.classList.toggle('n53-background',document.hidden));
 return {parse,monthly,budgetMatch,budgetMarkup,syncBudget,wireBudget,orb,undo,glass,fa};
})();

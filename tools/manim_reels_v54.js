/* Manim-inspired original mathematical/diagram motion: Create, Transform, LaggedStart.
   Rendered as inline SVG, tied to the existing audio timeline; never a new animation loop. */
window.NabzManim54=(()=>{
 const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const hash=x=>[...String(x?.id||x?.name||'')].reduce((a,c)=>(Math.imul(a,31)+c.charCodeAt(0))>>>0,2166136261);
 const fa=n=>new Intl.NumberFormat('fa-IR').format(n);
 const chosen=(x,mode)=>mode==='manim'||mode==='auto'&&hash(x)%3===0;
 const stroke='var(--slide-accent,#375eae)',ink='var(--slide-ink,#17202b)',line='var(--slide-line,#8792a0)',panel='var(--slide-panel,#fff)';
 const path=(d,i=0,color=stroke,w=3)=>'<path d="'+d+'" pathLength="1" data-mn-draw="'+i+'" fill="none" stroke="'+color+'" stroke-width="'+w+'" stroke-linecap="round" stroke-linejoin="round"/>';
 const rect=(x,y,w,h,rx,i,label,accent=false)=>'<g data-mn-fade="'+i+'"><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+rx+'" fill="'+(accent?stroke:panel)+'" stroke="'+(accent?stroke:line)+'" stroke-width="1.5"/>'+(label?'<text x="'+(x+w/2)+'" y="'+(y+h/2+5)+'" text-anchor="middle" fill="'+(accent?'var(--slide-on,#fff)':ink)+'" font-size="12" font-weight="750">'+esc(label)+'</text>':'')+'</g>';
 const circle=(cx,cy,r,i,c=stroke)=>'<circle cx="'+cx+'" cy="'+cy+'" r="'+r+'" data-mn-fade="'+i+'" fill="'+c+'"/>';
 const txt=(x,y,label,i=0,color=ink,size=12)=>'<text data-mn-fade="'+i+'" x="'+x+'" y="'+y+'" fill="'+color+'" text-anchor="middle" font-size="'+size+'" font-weight="650">'+esc(label)+'</text>';
 const svg=(content,alt,kind='hero')=>'<svg class="mn54-svg mn54-'+kind+(kind==='proof'?' v33-chart':'')+'" data-mn54="'+kind+'" viewBox="0 0 320 180" role="img" aria-label="'+esc(alt)+'" preserveAspectRatio="xMidYMid meet"><title>'+esc(alt)+'</title>'+content+'</svg>';
 function concept(x){
  const c=x.cat||'',mode=hash(x)%3;let ar='',labels;
  if(/API|چت|کدنویسی|سایت|بازی/.test(c)){
   labels=/کدنویسی|سایت|بازی/.test(c)?['ایده','ساخت','آزمون']:['درخواست','مدل','پاسخ'];
   if(mode===0){ar=path('M92 90H122M198 90H228',1)+path('M114 85l8 5-8 5M220 85l8 5-8 5',2)+labels.map((l,i)=>rect(14+i*106,66,80,48,13,i,l,i===1)).join('')}
   else if(mode===1){ar=path('M80 35Q160 10 240 35M240 48Q285 90 240 133M240 145Q160 165 80 145',0)+labels.map((l,i)=>rect(24+i*108,72,76,45,11,i,l,i===1)).join('')+circle(160,34,6,2)}
   else {ar=rect(100,31,120,112,16,0,'',false)+path('M120 59H200M120 78H173M120 97H190M120 116H161',1,stroke,4)+circle(84,74,7,2)+circle(236,113,7,3)+txt(160,160,labels[1],3)}
  }else if(/GPU|سه‌بعدی/.test(c)){
   labels=['پردازش','ظرفیت','هزینه'];ar=rect(84,37,152,106,13,0,'',false)
   for(let i=0;i<6;i++)ar+=rect(104+(i%3)*40,53+Math.floor(i/3)*40,30,30,6,i,'',i%2===0);
   for(let i=0;i<4;i++){ar+=path('M'+(108+i*35)+' 20V37',i)+path('M'+(108+i*35)+' 143V160',i+1)}
   ar+=txt(40,88,'GPU',1)+txt(272,88,'VRAM',2)
  }else if(/صدا|ترجمه|ویدیو|موشن/.test(c)){
   labels=['صدا','زمان','خروجی'];let d='M25 92';for(let i=0;i<12;i++){const xx=25+i*24;d+=' Q'+(xx+6)+' '+(i%2?54:126)+' '+(xx+12)+' 92 T'+(xx+24)+' 92'}ar=path(d,0,stroke,4)+path('M24 147H296',1,line,1.5)+[24,92,160,228,296].map((x,i)=>path('M'+x+' 141V153',i)).join('')+rect(117,18,86,33,12,2,labels[1],true)
  }else if(/تصویر|پوستر/.test(c)){
   labels=['تصویر','ترکیب','خروجی'];ar=rect(75,24,170,132,15,0,'',false)+circle(205,55,14,1)+path('M91 130L132 75L161 111L190 84L228 130Z',2,stroke,4)+txt(160,147,'تصویر',3)
  }else{
   labels=['قیمت','شرایط','شواهد'];if(mode===0){ar=rect(16,54,82,70,12,0,labels[0],true)+rect(119,54,82,70,12,1,labels[1])+rect(222,54,82,70,12,2,labels[2])+path('M98 89H119M201 89H222',3)}
   else if(mode===1){ar=path('M160 20L233 45V93Q233 134 160 160Q87 134 87 93V45Z',0,stroke,4)+path('M127 86L150 109L193 62',1,stroke,5)+txt(160,144,'بررسی',2)}
   else{ar=path('M69 30H216L252 88L216 145H69Z',0,stroke,4)+circle(218,88,9,1)+txt(139,95,'قیمت',2,ink,20)+path('M47 48V125',1,line,2)}
  }
  return svg(ar,'نمودار مفهومی '+labels.join('، ')+'؛ مقیاس مالی واقعی نیست');
 }
 function hero(x,mode){return chosen(x,mode)?concept(x):''}
 const routeChosen=(x,mode)=>mode==='manim'||mode==='auto'&&hash(x)%3!==1;
 function route(x,mode){
  if(!routeChosen(x,mode))return '';
  const count=Math.max(1,Math.min(6,(x.steps||[]).length||1));const xs=Array.from({length:count},(_,i)=>count===1?160:28+i*264/(count-1));let c='';
  if(count>1)c+=path('M'+xs[0]+' 90H'+xs[count-1],0,line,3)+path('M'+xs[0]+' 90H'+xs[count-1],1,stroke,4);
  xs.forEach((v,i)=>{c+='<g data-mn-fade="'+i+'"><circle cx="'+v+'" cy="90" r="20" fill="'+panel+'" stroke="'+stroke+'" stroke-width="2.8"/><text x="'+v+'" y="95" text-anchor="middle" fill="'+ink+'" font-size="15" font-weight="850">'+fa(i+1)+'</text></g>'});
  c+=txt(160,140,'مراحل بررسی',3,line,13);return svg(c,fa(count)+' مرحله، به ترتیب متن ریلز','route')
 }
 function proof(checks,mode,palette){
  const cs=Array.from({length:5},(_,i)=>Boolean(checks?.[i])),n=cs.filter(Boolean).length;
  const colors=palette||[stroke,stroke,stroke,stroke,stroke],base='var(--slide-line,#8792a0)',color=i=>cs[i]?(colors[i]||stroke):base;
  let c='';
  // All five marks correspond to the five recorded criteria; no probability.
  if(mode===0||mode===1){
   for(let i=0;i<5;i++){const a=i*72-90,rad=a*Math.PI/180,rad2=(a+61)*Math.PI/180,r=52;const d='M'+(160+r*Math.cos(rad))+' '+(90+r*Math.sin(rad))+' A'+r+' '+r+' 0 0 1 '+(160+r*Math.cos(rad2))+' '+(90+r*Math.sin(rad2));c+=path(d,i,color(i),mode===0?13:8)}
   if(mode===1)c+=path('M99 90H221',4,base,1);
  }else if(mode===2){
   for(let i=0;i<5;i++){const x=75+i*36;c+='<rect data-mn-fade="'+i+'" x="'+x+'" y="48" width="27" height="84" rx="8" fill="'+color(i)+'" fill-opacity="'+(cs[i]?1:.24)+'"/>';if(cs[i])c+=path('M'+(x+7)+' 90l5 5 8-11',i,'var(--slide-on,#fff)',2)}
  }else if(mode===3){
   for(let i=0;i<5;i++){let y=32+i*26;c+=path('M64 '+y+'H256',0,base,8);if(cs[i])c+=path('M64 '+y+'H256',i,color(i),8);c+=circle(54,y,4,i,color(i))}
  }else if(mode===4){
   let pts=[];for(let i=0;i<5;i++){const t=2*Math.PI*i/5-Math.PI/2;pts.push([160+56*Math.cos(t),90+56*Math.sin(t)]);c+=path('M160 90L'+pts[i].join(' '),i,base,2)+circle(pts[i][0],pts[i][1],7,i,color(i))}
   c+=path('M'+pts.map(v=>v.join(' ')).join('L')+'Z',0,base,1.5);
  }else {
   for(let i=0;i<5;i++){const x=48+i*46;c+=rect(x,66,39,48,8,i,'',false)+circle(x+19.5,90,12,i,color(i));if(cs[i])c+=path('M'+(x+12)+' 90l5 5 10-12',i,'var(--slide-on,#fff)',2)}
  }
  return svg(c,fa(n)+' از پنج معیار ثبت‌شده؛ نه احتمال امنیت','proof');
 }
 let nodes=[],last=-1,root=null,scale=1;
 const reduce=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
 function mount(){
  root=document.querySelector('#reel-slide');nodes=root?[...root.querySelectorAll('[data-mn54] [data-mn-draw],[data-mn54] [data-mn-fade]')]:[];last=-1;
  scale=(navigator.hardwareConcurrency&&navigator.hardwareConcurrency<=4)?45:60;
 }
 function frame(k,p){
   if(!nodes.length||!root?.isConnected)return;
   const safe=reduce()?1:Math.max(0,Math.min(1,Number(p)||0)),q=Math.round(safe*scale);if(q===last)return;last=q;
   for(const el of nodes){const d=el.getAttribute('data-mn-draw'),i=Number(d??el.getAttribute('data-mn-fade'))||0;
    const t=reduce()?1:Math.max(0,Math.min(1,(safe-i*.05)/.33)),e=t*t*(3-2*t);
    if(d!==null)el.style.strokeDashoffset=String(1-e);
    else {el.style.opacity=String(.16+.84*e);el.style.transform='translateY('+((1-e)*5).toFixed(1)+'px)'}
   }
 }
 return {hero,route,proof,frame,mount,chosen,routeChosen,concept};
})();

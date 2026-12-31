import fs from 'node:fs';import vm from 'node:vm';import assert from 'node:assert/strict';
const src=fs.readFileSync(process.argv[2]||'tools/manim_reels_v54.js','utf8');
const env=vm.createContext({window:{},Intl,matchMedia:()=>({matches:false}),navigator:{hardwareConcurrency:4}});
vm.runInContext(src,env);const m=env.window.NabzManim54;
for(const cat of ['کدنویسی','API و چت','تصویر و پوستر','ویدیو و موشن','مدل سه‌بعدی','ترجمه و صدا','آفر و اعتبار','سایت و بازی','پردازش GPU','بازار و اعتبارسنجی']){
 for(let i=0;i<6;i++){const x={id:cat+i,cat,steps:['a','b','c']};const h=m.hero(x,'manim');assert(h.includes('data-mn54="hero"')&&h.includes('role="img"')&&h.includes('نمودار مفهومی'));assert(m.route(x,'manim').includes('۳ مرحله'));assert(!m.hero(x,'poster'));assert(h.includes('data-mn-draw'));}
}
for(let n=0;n<=5;n++)for(let mode=0;mode<6;mode++){const checks=Array.from({length:5},(_,i)=>i<n),p=m.proof(checks,mode);assert(p.includes('data-mn54="proof"')&&p.includes('نه احتمال امنیت')&&p.includes(new Intl.NumberFormat('fa-IR').format(n)+' از پنج'))}
console.log('PASS: 60 topic diagrams, 36 evidence diagrams, original mode selection and three-step routes.');

"""Preserve original data and quote UI while adding Manim-inspired reel vectors."""
from pathlib import Path
import sys,json,re,shutil,gzip
p=Path(sys.argv[1]);t=Path(__file__).parent
def read(n):return (p/n).read_text(encoding='utf-8')
def own(n):return (t/n).read_text(encoding='utf-8')
def put(n,s):(p/n).write_text(s,encoding='utf-8')
def rep(s,a,b):
    if s.count(a)!=1:raise AssertionError((a[:100],s.count(a)))
    return s.replace(a,b,1)
a=own('manim_reels_v54.js')+'\n;\n'+read('app-v53.bundle.js')
a=rep(a,"$('#reel-slide').innerHTML=sceneHTML(x,scene);$('#reel-slide').scrollTop=0;","$('#reel-slide').innerHTML=sceneHTML(x,scene);NabzManim54.mount();$('#reel-slide').scrollTop=0;")
a=rep(a,"window.cineticFrameV21?.(scene,elapsed/Math.max(1,durations()[scene]));}","window.cineticFrameV21?.(scene,elapsed/Math.max(1,durations()[scene]));NabzManim54.frame(scene,elapsed/Math.max(1,durations()[scene]));}")
a=rep(a,"const art=webArt(x),ed=window.nabzEditorial(x,0);","const mathArt=NabzManim54.hero(x,layout28()),art=mathArt||webArt(x),ed=window.nabzEditorial(x,0);")
a=rep(a,"const cls=editorial36.includes(explicit)?explicit:editorial36[layout];","const cls=mathArt?'technical':editorial36.includes(explicit)?explicit:editorial36[layout];")
a=rep(a,"const steps=(x.steps||[]).slice(0,6);const art=webArt(x,'v31-web-image',1);","const steps=(x.steps||[]).slice(0,6);const art=NabzManim54.route(x,layout28())||webArt(x,'v31-web-image',1);")
a=rep(a,"let chart='';\n if(mode===0||mode===1){","let chart='';\n if(layout28()==='auto'||layout28()==='manim')chart=NabzManim54.proof(cs,mode,proofColors);\n else if(mode===0||mode===1){")
a=rep(a,"function artFor(x,k){if(!x)return '';const p=window.nabzPalette29?.(x,k);","function artFor(x,k){if(!x||k===2)return '';const m=read('nabz-reel-layout-v28','auto');if(k===0&&NabzManim54.chosen(x,m)||k===1&&NabzManim54.routeChosen(x,m))return '';const p=window.nabzPalette29?.(x,k);")
a=rep(a,"badge.innerHTML='<i aria-hidden=\"true\"></i><b>تصویر در راه است</b><small>کیفیت اصلی حفظ می‌شود</small>';box.append(badge);","badge.setAttribute('role','status');badge.innerHTML=Nabz53.orb()+'<b>تصویر در راه است</b><small>کیفیت اصلی حفظ می‌شود</small>';box.append(badge);")
a=rep(a,"badge.innerHTML='<i aria-hidden=\"true\"></i><b>در حال تلاش دوباره</b>';","badge.setAttribute('role','status');badge.innerHTML=Nabz53.orb()+'<b>در حال تلاش دوباره</b>';")
put('app-v54.bundle.js',a)
put('styles-v54.bundle.css',read('styles-v53.bundle.css')+'\n'+own('manim_reels_v54.css'))
# Publisher v54 produces fresh JSON and manifests; use its source, retaining v53.
for suf in ('','.gz'):
    src=p/('core-data-v46.json'+suf);dst=p/('core-data-v54.json'+suf)
    if src.exists():shutil.copyfile(src,dst)
    elif suf:dst.write_bytes(gzip.compress((p/'core-data-v46.json').read_bytes(),mtime=0))
d=json.loads((p/'core-data-v54.json').read_bytes());old=json.loads((p/'core-data-v53.json').read_bytes())
assert len(d['CATALOG'])==514 and len(d['LIVE_MARKET']['rows'])==690
assert old['NARRATION']==d['NARRATION'] and old['CATALOG']==d['CATALOG'][:485]
h=read('index.html');h=h.replace('app-v53.bundle.js','app-v54.bundle.js').replace('styles-v53.bundle.css','styles-v54.bundle.css').replace('sw-v53.js','sw-v54.js').replace('core-data-v53.json','core-data-v54.json').replace('?v=10.5.53','?v=10.5.54')
h=rep(h,'window.CATALOG.length!==485','window.CATALOG.length!==514')
h=rep(h,'<option value="motion">حرکت پویا</option>','<option value="motion">حرکت پویا</option><option value="manim">موشن علمی · Manim</option>')
# Update public index date and only one relevant entry, rather than altering the existing nav.
h=h.replace('داده‌های ثبت‌شده تا ۱۰ دی ۱۴۰۵','داده‌های ثبت‌شده تا ۱۱ دی ۱۴۰۵')
anchor='<a class="nabz-ai-access" href="ai/seller-quotes.html">'
assert anchor in h
h=h.replace(anchor,'<a class="nabz-ai-access" href="ai/aisubs-market.html"><span>AISUBS GLOBAL · آمار و قیمت‌های ثبت‌شده</span><small>بازار خارجی؛ ریسک و منشأ کلید</small></a>'+anchor,1)
manifest=json.loads((p/'api/v1/index.json').read_bytes())
def ld(m):
    try:
        o=json.loads(m[1])
        if o.get('@type')=='Dataset':
            o['distribution']=[{'@type':'DataDownload','contentUrl':r['url'],'encodingFormat':'application/json','name':r['id']} for r in manifest['datasets']]
            return m[0].replace(m[1],json.dumps(o,ensure_ascii=False).replace('<','\\u003c'),1)
    except(ValueError,AttributeError):pass
    return m[0]
h=re.sub(r'<script type="application/ld\+json">(.*?)</script>',ld,h,flags=re.S)
put('index.html',h)
put('sw-v54.js',read('sw-v53.js').replace('nabz-assets-v53','nabz-assets-v54'))
print('V54: 514 catalogue, 690 observations, original narration unchanged; SVG diagram motion.')

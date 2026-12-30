"""Nabz v10.5.47: restore visible search cards on older Safari/webviews.
A missing Array.prototype.at caused the second cover to throw, dropping the
entire batch despite a correct result count. Keep data and audio unchanged.
"""
from pathlib import Path
import json,sys
P=Path(sys.argv[1] if len(sys.argv)>1 else 'dist')
def one(s,a,b):
    if s.count(a)!=1: raise RuntimeError(f'{s.count(a)} matches: {a[:110]}')
    return s.replace(a,b,1)
h=(P/'index.html').read_text(encoding='utf-8')
if 'app-v47.bundle.js' in h:print('Already v47');sys.exit(0)
assert 'app-v45.bundle.js?v=10.5.46' in h
s=(P/'app-v45.bundle.js').read_text(encoding='utf-8')
# Backport only missing methods. No user agent sniffing, no mutation on supported browsers.
compat=r"""
/* v47: isolated compatibility fallbacks for older Safari, embedded webviews and
   browsers that do not implement these otherwise optional convenience methods. */
(function(){
 function def(proto,name,fn){if(proto&&typeof proto[name]!=='function'){try{Object.defineProperty(proto,name,{value:fn,writable:true,configurable:true})}catch(e){try{proto[name]=fn}catch(_){}}}}
 def(Array.prototype,'at',function(index){if(this==null)throw new TypeError('Array.at receiver');var o=Object(this),n=Math.max(0,Math.min(Number(o.length)||0,9007199254740991)),i=Number(index)||0;if(!isFinite(i))return undefined;i=i<0?Math.ceil(i):Math.floor(i);if(i<0)i=n+i;return i>=0&&i<n?o[i]:undefined});
 function replaceChildren(){var doc=this.ownerDocument||document,frag=doc.createDocumentFragment();for(var i=0;i<arguments.length;i++){var v=arguments[i];frag.appendChild(v instanceof Node?v:doc.createTextNode(String(v)))}while(this.firstChild)this.removeChild(this.firstChild);this.appendChild(frag)}
 if(typeof Element!=='undefined')def(Element.prototype,'replaceChildren',replaceChildren);
 if(typeof DocumentFragment!=='undefined')def(DocumentFragment.prototype,'replaceChildren',replaceChildren);
 if(typeof Document!=='undefined')def(Document.prototype,'replaceChildren',replaceChildren);
})();
"""
s=compat+s
assert s.count('prevHue.at(-1)')==2
s=s.replace('prevHue.at(-1)','prevHue[prevHue.length-1]')
# A browser with no cover enhancement should still see a usable item.
fallback=r"""
const nb47Reported=new Set();
function nb47Fallback(kind,id,error){const key=kind+':'+id;if(!nb47Reported.has(key)){nb47Reported.add(key);try{console.warn('Nabz: artwork fallback',kind,id,error&&error.message)}catch(_){}}}
function nb47SafeTile(x,priority){
 try{const markup=typeof window.tileV8==='function'?window.tileV8(x,priority):card(x);if(typeof markup!=='string'||!markup.trim())throw new Error('Empty tile');return markup}catch(e){nb47Fallback('explore',x.id,e)}
 const title=esc(x.name||'ابزار هوش مصنوعی'),price=esc(x.price||'قیمت و شرایط در پرونده'),region=esc(x.region||'جهانی'),cat=esc(x.cat||'سایر ابزارها'),id=esc(x.id),initial=esc(String(x.name||'AI').slice(0,2)),saved=bookmarks.has(x.id);
 return '<article class="nb47-safe-tile" data-cover-id="'+id+'"><button class="nb47-safe-cover" type="button" data-watch="'+id+'" aria-label="پخش ریلز '+title+'"><span aria-hidden="true" class="nb47-safe-letter">'+initial+'</span><span class="nb47-safe-meta">'+cat+' · '+region+'</span><b dir="auto">'+title+'</b><span dir="auto">'+price+'</span></button><div class="nb47-safe-actions"><button type="button" data-detail="'+id+'">اطلاعات و قیمت</button><button type="button" data-save="'+id+'" aria-label="ذخیره '+title+'" aria-pressed="'+saved+'">'+(saved?'ذخیره‌شده':'ذخیره')+'</button></div></article>'
}
"""
s=one(s,'function paintExplore(ds){',fallback+'\nfunction paintExplore(ds){')
s=one(s,"exploreRows=ds;explorePainted=0;NabzCover42.reset();grid.replaceChildren();","exploreRows=ds;explorePainted=0;try{window.NabzCover42&&window.NabzCover42.reset()}catch(e){nb47Fallback('cover-reset','grid',e)}grid.textContent='';")
s=one(s,".map((x,i)=>window.tileV8?window.tileV8(x,explorePainted===0&&i<4):card(x)).join('');",".map((x,i)=>nb47SafeTile(x,explorePainted===0&&i<4)).join('');")
# IntersectionObserver is an enhancement. The "show more" button always works.
s=one(s,"if('IntersectionObserver' in window){exploreObserver?.disconnect();exploreObserver=new IntersectionObserver(entries=>{if(active==='explore'&&entries.some(e=>e.isIntersecting)){exploreObserver.disconnect();appendExplore()}},{rootMargin:'100px 0px'});exploreObserver.observe(b)}",
"""if(typeof window.IntersectionObserver==='function'){try{exploreObserver?.disconnect();exploreObserver=new IntersectionObserver(entries=>{if(active==='explore'&&entries.some(e=>e.isIntersecting)){exploreObserver.disconnect();appendExplore()}},{rootMargin:'100px 0px'});exploreObserver.observe(b)}catch(e){exploreObserver=null;nb47Fallback('pagination','grid',e)}}""")
# Do not leave an empty list in article directory when optional thumbnail generation fails.
s=one(s,"function mark(r,article=false){if(r.x){const p=window.nabzPalette29(r.x,0),e=window.nabzEditorial(r.x,0),cover=window.NabzCover42.previewOf(r.x,e,p,article);return '<img class=\"a-article-thumb\" data-thumb-style=\"'+E(cover.style)+'\" loading=\"lazy\" decoding=\"async\" src=\"'+E(cover.src)+'\" alt=\"\">'}return '<div class=\"a-brandmark\" aria-hidden=\"true\">'+ico(r.telegram?'comment':'market')+'</div>'}",
"""function mark(r,article=false){if(r.x){try{const p=window.nabzPalette29(r.x,0),e=window.nabzEditorial(r.x,0),cover=window.NabzCover42.previewOf(r.x,e,p,article);if(!cover.src)throw new Error('Missing cover');return '<img class="a-article-thumb" data-thumb-style="'+E(cover.style)+'" loading="lazy" decoding="async" src="'+E(cover.src)+'" alt="">'}catch(err){nb47Fallback('article',r.key,err)}}return '<div class="a-brandmark" aria-hidden="true">'+ico(r.telegram?'comment':'market')+'</div>'}""")
# The product catalog remains independent of optional SVG/brand artwork.
s=one(s,"function mpImage(p){const x=p.rec.x||{id:p.rec.key,cat:p.rec.cat};return window.nabzWebArt(x,document.documentElement.dataset.theme==='dark'?'dark':'light')}",
"""function mpImage(p){try{const x=p.rec.x||{id:p.rec.key,cat:p.rec.cat};const url=window.nabzWebArt(x,document.documentElement.dataset.theme==='dark'?'dark':'light');if(url)return url}catch(e){nb47Fallback('product-art',p.key,e)}return 'media/nabz42-heart.svg'}""")
s=one(s,"function mpCard(p){\n  const v=p.variants[0],range=mpRange(v.rows,p.mode),pic=mpImage(p);","function mpCard(p){\n  try{const v=p.variants[0],range=mpRange(v.rows,p.mode),pic=mpImage(p);")
s=one(s,"+'</small></div></button>';\n }\n function mpCatalog(){","""+'</small></div></button>'}catch(e){nb47Fallback('product',p.key,e);return '<button class="mp-product-card nb47-safe-product" type="button" data-mp-open="'+E(p.key)+'"><div class="mp-card-copy"><b dir="auto">'+E(p.name)+'</b><small>'+E(mpModes[p.mode]||'محصول')+'</small><small>'+N(p.sellers||0)+' فروشنده / مرجع</small><span class="mp-card-price">قیمت‌های ثبت‌شده در پرونده</span></div></button>'}
 }
 function mpCatalog(){""")
# Unsupported "instant" is not necessary; "auto" is a portable ScrollBehavior.
s=s.replace("behavior:'instant'","behavior:'auto'")
# Image loading errors should never hide the action/price text.
s+="""
;document.addEventListener('error',function(e){var im=e.target;if(im&&im.tagName==='IMG'&&im.closest){var host=im.closest('#explore .moj-tile,#articles-dialog .mp-product-card,#articles-dialog .mp-product-art,#articles-dialog .a-list-item');if(host){im.hidden=true;host.classList.add('nb47-cover-missing')}}},true);
"""
css=r"""
/* v47: independent text-first fallback; never depend on an optional image or motion. */
.nv40-searchwrap input[type=search]::-webkit-search-cancel-button{-webkit-appearance:none;display:none}
#explore .nb47-cover-missing img[hidden],#articles-dialog .nb47-cover-missing img[hidden]{display:none!important}
#explore .nb47-safe-tile{min-width:0;border-radius:16px;border:1px solid var(--nb44-line);overflow:hidden;background:var(--nb44-surface);color:var(--nb44-ink);display:flex;flex-direction:column;justify-content:space-between}
#explore .nb47-safe-cover{border:0;background:var(--nb44-surface);color:var(--nb44-ink);padding:14px;min-height:180px;width:100%;text-align:start;display:grid;align-content:start;gap:7px;line-height:1.55;overflow-wrap:anywhere;cursor:pointer}
#explore .nb47-safe-cover b{font-size:clamp(.95rem,3vw,1.25rem);font-weight:850}
#explore .nb47-safe-letter{font-size:2rem;font-weight:850;background:var(--nb44-button);color:var(--nb44-on);border-radius:12px;padding:8px;width:60px;height:60px;display:grid;place-items:center;direction:ltr}
#explore .nb47-safe-meta{font-size:.77rem;color:var(--nb44-muted)}
#explore .nb47-safe-actions{display:grid;grid-template-columns:1fr;gap:6px;padding:8px;border-top:1px solid var(--nb44-line)}
#explore .nb47-safe-actions button{min-height:40px;border:0;background:var(--nb44-soft);color:var(--nb44-ink);font-weight:650;font-size:.81rem;border-radius:8px;padding:6px}
#articles-dialog .nb47-safe-product{min-height:120px;background:var(--nb44-soft);color:var(--nb44-ink)}
#explore .nb47-cover-missing .tile-main{background:var(--nb44-surface)!important}
#explore .nb47-cover-missing .tile-editorial{min-height:42%;opacity:1!important;visibility:visible!important}
@supports not (aspect-ratio: 4/3){
 #explore .moj-tile.nabz-cover.v33-cover{height:250px!important;min-height:250px!important}
 #articles-dialog .mp-card-art{height:140px!important;min-height:140px!important}
}
@supports not (background: color-mix(in srgb, white 50%, black)){
 html[data-theme=light] #explore .moj-tile.nabz-cover.v33-cover{--nb43-art:#eef0f4!important;background:#eef0f4!important}
 html[data-theme=dark] #explore .moj-tile.nabz-cover.v33-cover{--nb43-art:#293442!important;background:#293442!important}
}
"""
# New filenames force a fresh bundle even when an older service worker caches static assets.
h=one(h,'styles-v46.bundle.css?v=10.5.46','styles-v47.bundle.css?v=10.5.47')
assert h.count('app-v45.bundle.js?v=10.5.46')==2
h=h.replace('app-v45.bundle.js?v=10.5.46','app-v47.bundle.js?v=10.5.47')
h=one(h,'sw-v46.js','sw-v47.js')
(P/'app-v47.bundle.js').write_text(s,encoding='utf-8')
(P/'styles-v47.bundle.css').write_text((P/'styles-v46.bundle.css').read_text(encoding='utf-8')+'\n'+css,encoding='utf-8')
(P/'sw-v47.js').write_text((P/'sw-v46.js').read_text(encoding='utf-8').replace('nabz-assets-v46','nabz-assets-v47'),encoding='utf-8')
(P/'index.html').write_text(h,encoding='utf-8')
# The data release remains v46; only UI release changes.
manifest=P/'api/v1/index.json'
d=json.loads(manifest.read_text());d['data_release']=d['site_version'];d['site_version']='10.5.47';manifest.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
print('v47: legacy Safari array compatibility and per-card graceful rendering')

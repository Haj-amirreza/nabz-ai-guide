"""Nabz 10.5.48: add missing native dialog support on old Safari/webviews.
GoogleChrome/dialog-polyfill at 5033aac1b74c44f36cde47be3d11f4756f3f8fda (BSD-3-Clause).
Only activates when native showModal is missing. Native browsers remain unchanged.
"""
from pathlib import Path
import json,shutil,sys
P=Path(sys.argv[1] if len(sys.argv)>1 else 'dist')
V=Path(__file__).parent/'vendor'
def one(s,a,b):
    if s.count(a)!=1:raise RuntimeError(f'{s.count(a)} matches: {a[:110]}')
    return s.replace(a,b,1)
h=(P/'index.html').read_text()
if 'app-v48.bundle.js' in h: print('Already v48');sys.exit(0)
assert 'app-v47.bundle.js' in h
s=(P/'app-v47.bundle.js').read_text()
lib=(V/'dialog-polyfill-5033aac.js').read_text()
# Conditional UMD evaluation and explicit registration of all static and dynamic dialogs.
prefix="""/* Nabz legacy browser support — upstream dialog-polyfill, BSD-3-Clause.
   See vendor/LICENSE-dialog-polyfill.txt. */
if(typeof document.createElement('dialog').showModal!=='function'){
"""+lib+"""
 document.documentElement.classList.add('nb48-dialog-fallback');
 window.nb48UpgradeDialog=function(d){if(d&&typeof d.showModal!=='function')window.dialogPolyfill.registerDialog(d);return d};
 document.querySelectorAll('dialog').forEach(window.nb48UpgradeDialog);
}else{window.nb48UpgradeDialog=function(d){return d}}
(function(){
 var supports=window.CSS&&CSS.supports&&CSS.supports('height','100dvh');
 if(!supports){function vh(){document.documentElement.style.setProperty('--nb48-vh',Math.max(240,window.innerHeight||document.documentElement.clientHeight)+'px')}vh();window.addEventListener('resize',vh);window.addEventListener('orientationchange',vh)}
})();
"""
s=prefix+s
s=one(s,"dlg=document.createElement('dialog');dlg.id='nv40-select-dialog';","dlg=window.nb48UpgradeDialog(document.createElement('dialog'));dlg.id='nv40-select-dialog';")
s=one(s,"const dlg=document.createElement('dialog');dlg.id='nabz-menu-v15';","const dlg=window.nb48UpgradeDialog(document.createElement('dialog'));dlg.id='nabz-menu-v15';")
# Scoped supplemental CSS derived from the upstream polyfill contract. Native
# CSS remains unchanged; legacy modal overlay is the adjacent .backdrop.
css=r"""
html.nb48-dialog-fallback dialog:not([open]){display:none!important}
html.nb48-dialog-fallback dialog+.backdrop{position:fixed;top:0;right:0;bottom:0;left:0;background:#0008}
html.nb48-dialog-fallback ._dialog_overlay{position:fixed;top:0;right:0;bottom:0;left:0}
html.nb48-dialog-fallback dialog[open]{overscroll-behavior:contain}
html.nb48-dialog-fallback #articles-dialog[open]{position:fixed;top:0;left:0;right:0;bottom:0;margin:0;width:100%;height:100vh;height:var(--nb48-vh,100vh);max-height:var(--nb48-vh,100vh)}
html.nb48-dialog-fallback #nabz-menu-v15[open]{position:fixed;top:0;left:0;bottom:0;right:auto;margin:0;height:var(--nb48-vh,100vh);max-height:var(--nb48-vh,100vh)}
@supports not (height:100dvh){
 #articles-dialog[open]{height:100vh!important;height:var(--nb48-vh,100vh)!important;max-height:var(--nb48-vh,100vh)!important}
 #nabz-menu-v15[open]{height:100vh!important;height:var(--nb48-vh,100vh)!important;max-height:var(--nb48-vh,100vh)!important}
 #nv40-select-dialog[open]{max-height:76vh}
 #reviews-dialog.comments-sheet[open]{height:64vh;max-height:calc(100vh - 24px)}
}
"""
h=one(h,'styles-v47.bundle.css?v=10.5.47','styles-v48.bundle.css?v=10.5.48')
assert h.count('app-v47.bundle.js?v=10.5.47')==2
h=h.replace('app-v47.bundle.js?v=10.5.47','app-v48.bundle.js?v=10.5.48')
h=one(h,'sw-v47.js','sw-v48.js')
(P/'app-v48.bundle.js').write_text(s)
(P/'styles-v48.bundle.css').write_text((P/'styles-v47.bundle.css').read_text()+'\n'+css)
(P/'sw-v48.js').write_text((P/'sw-v47.js').read_text().replace('nabz-assets-v47','nabz-assets-v48'))
(P/'index.html').write_text(h)
for name in ['dialog-polyfill-5033aac.js','dialog-polyfill-5033aac.css','LICENSE-dialog-polyfill.txt']:
    shutil.copyfile(V/name,P/'vendor'/name)
m=P/'api/v1/index.json';d=json.loads(m.read_text());d['site_version']='10.5.48';m.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
print('v48: native dialog fallback and legacy viewport sizing')

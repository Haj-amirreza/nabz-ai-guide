import sys,json,time,threading,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
site=Path(sys.argv[1]).resolve()
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(site)));threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for viewport,reduce in [(1366,False),(393,True)]:
        c=browser.new_context(viewport={'width':viewport,'height':852},has_touch=reduce,is_mobile=reduce,reduced_motion='reduce' if reduce else 'no-preference')
        c.add_init_script("localStorage.setItem('pulse-nabz-reel-layout-v28',JSON.stringify('manim'));localStorage.setItem('pulse-narration-on','false');localStorage.setItem('pulse-reel-music-on','false')")
        page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        cd=c.new_cdp_session(page);cd.send('Performance.enable')
        if reduce:cd.send('Emulation.setCPUThrottlingRate',{'rate':4})
        page.goto(url+'?v=10.5.54#reels',wait_until='domcontentloaded')
        page.locator('#nabz-loader').wait_for(state='hidden',timeout=90000)
        page.locator('#reel-slide .mn54-hero').wait_for(timeout=20000)
        assert page.evaluate('CATALOG.length')==514 and page.evaluate('Object.keys(NARRATION).length')==447
        assert page.locator('#reel-slide .mn54-hero').get_attribute('role')=='img'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
        # Test scrubbing on the real original timebar. The explicit ratio is derived from actual segments.
        page.evaluate('stop()')
        meta=page.evaluate("window.NARRATION[reel().id].segments")
        total=sum(meta)
        p0=round((.45*meta[0])/total*1000)
        page.locator('#cinema-scrub').evaluate("(e,v)=>{e.value=String(v);e.dispatchEvent(new Event('input',{bubbles:true}))}",p0)
        page.wait_for_function("document.querySelector('#reel-slide .mn54-hero [data-mn-draw]')!==null")
        if reduce:
            assert page.locator('#reel-slide .mn54-hero [data-mn-draw]').first.evaluate('(e)=>getComputedStyle(e).strokeDashoffset') in ('0','0px')
        p1=round((meta[0]+.5*meta[1])/total*1000)
        page.locator('#cinema-scrub').evaluate("(e,v)=>{e.value=String(v);e.dispatchEvent(new Event('input',{bubbles:true}))}",p1)
        page.locator('#reel-slide .mn54-route').wait_for(timeout=12000)
        p2=round((meta[0]+meta[1]+.5*meta[2])/total*1000)
        page.locator('#cinema-scrub').evaluate("(e,v)=>{e.value=String(v);e.dispatchEvent(new Event('input',{bubbles:true}))}",p2)
        page.locator('#reel-slide .mn54-proof').wait_for(timeout=12000)
        assert 'نه احتمال امنیت' in page.locator('#reel-slide .mn54-proof').get_attribute('aria-label')
        assert page.locator('#v10-caption').is_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
        # Verify source record and real bot evidence on public page; no dealing with keys.
        page.goto(url+'ai/aisubs-market.html',wait_until='domcontentloaded')
        assert 'AISUBS GLOBAL' in page.title()
        assert page.locator('article').count()==28
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
        assert not errors,errors[:8]
        print(json.dumps({'viewport':viewport,'reduced_motion':reduce,'three_reel_scenes':'pass','AISUBS_menu_records':28,'page_errors':len(errors)},ensure_ascii=False))
        c.close()
    browser.close()
server.shutdown()

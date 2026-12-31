"""Real Chromium tests at desktop, 393px mobile, 4x CPU throttle, reduced motion and offline."""
import json,sys,time,threading,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
site=Path(sys.argv[1]).resolve()
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(site)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for name,w,h,slow,reduced in [('desktop',1366,900,False,False),('mobile',393,852,True,True)]:
        context=browser.new_context(viewport={'width':w,'height':h},is_mobile=slow,has_touch=slow,device_scale_factor=1,reduced_motion='reduce' if reduced else 'no-preference')
        page=context.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
        cdp=context.new_cdp_session(page);cdp.send('Performance.enable')
        if slow:cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
        # Test user-visible boot, explore and article controls with actual full data.
        start=time.monotonic();page.goto(url+'?v=10.5.53#explore',wait_until='domcontentloaded')
        page.locator('#nabz-loader').wait_for(state='hidden',timeout=90000)
        boot_ms=round((time.monotonic()-start)*1000)
        metrics={m['name']:m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
        if reduced:assert page.locator('#nabz-loader .n53-orb i').first.evaluate('(e)=>getComputedStyle(e).animationName')=='none'
        page.locator('#tool-grid article').first.wait_for(timeout=20000)
        assert page.evaluate('window.CATALOG.length')==485
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
        page.locator('#filters-toggle').click()
        page.locator('#n53-explore-budget').fill('۲٬۰۰۰٬۰۰۰')
        page.wait_for_function("document.getElementById('n53-explore-budget-output').textContent.includes('۲٬۰۰۰٬۰۰۰')")
        page.wait_for_timeout(250)
        count=page.locator('#result-count').inner_text();assert 'نتیجه' in count
        page.locator('#n53-explore-budget-clear').click()
        page.locator('#filters-toggle').click()
        # Save then remove then restore exact local state, not the underlying dataset.
        save=page.locator('#tool-grid [data-save]').first;save.wait_for()
        key=save.get_attribute('data-save');save.click()
        page.wait_for_function("(key)=> JSON.parse(localStorage.getItem('pulse-saved')||'[]').includes(key)",arg=key)
        page.locator('#tool-grid [data-save="'+key+'"]').first.click()
        page.wait_for_function("(key)=> !JSON.parse(localStorage.getItem('pulse-saved')||'[]').includes(key)",arg=key)
        page.locator('#n53-undo button').click()
        page.wait_for_function("(key)=> JSON.parse(localStorage.getItem('pulse-saved')||'[]').includes(key)",arg=key)
        page.evaluate("window.nabzOpenArticles()")
        page.locator('#article-directory').wait_for(state='visible')
        page.locator('#article-menu').click()
        page.locator('#n53-article-budget').fill('۳۰۰۰۰۰۰')
        page.wait_for_timeout(250)
        page.locator('#article-filter-apply').click()
        assert 'پرونده' in page.locator('#articles-count').inner_text()
        page.locator('#mp-search').fill('ChatGPT Plus')
        page.locator('#mp-products .mp-product-card').first.click()
        page.locator('#article-product-view').wait_for(state='visible')
        budget=page.locator('#mp-budget53');
        if budget.count():
            budget.evaluate("(e)=>{e.value=Math.floor(Number(e.max)/2);e.dispatchEvent(new Event('change',{bubbles:true}))}")
            page.locator('#mp-budget53-reset').click()
        page.locator('#article-close').click()
        page.evaluate("window.openNabzAssistantV15()")
        page.locator('#nabz-assistant-v15 textarea').fill('قیمت ChatGPT Plus در ایران')
        page.locator('#nabz-assistant-v15 .na15-send').click()
        page.locator('#nabz-assistant-v15 .na15-assistant .na15-label').last.wait_for(timeout=20000)
        assert page.locator('#nabz-assistant-v15 .na15-messages').get_attribute('aria-busy')=='false'
        page.locator('#nabz-assistant-v15 .na15-close').click()
        # Direct public seller interface: actual exact known prices, absent historic change.
        page.goto(url+'ai/seller-quotes.html',wait_until='domcontentloaded')
        page.locator('#n53-service').select_option('ChatGPT Plus')
        page.locator('#qp').select_option('30');page.locator('#qd').select_option('ready')
        page.locator('#qsort').select_option('asc')
        assert '۱٬۶۰۰٬۰۰۰' in page.locator('#n53-low').inner_text()
        page.locator('#n53-qmax').fill('۲۰۰۰۰۰۰')
        assert page.locator('#quotes article:visible').count()>=1
        page.locator('#n53-view').click()
        assert page.locator('#n53-table tbody tr').count()>=1
        assert page.locator('#n53-priceheading').get_attribute('aria-sort')=='ascending'
        page.locator('#n53-qmax').fill('۱')
        assert page.locator('#n53-empty').is_visible()
        page.locator('#n53-reset').click()
        assert page.locator('#n53-table tbody tr').count()==68
        page.locator('#n53-theme').click()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
        # Cached/embedded standalone functionality with all network unavailable in this tab.
        context.set_offline(True)
        page.locator('#n53-service').select_option('ChatGPT Business')
        assert page.locator('#n53-table tbody tr').count()>0
        context.set_offline(False)
        assert not errors,errors[:8]
        print(json.dumps({'profile':name,'viewport':w,'cpu_throttle':4 if slow else 1,'boot_ms':boot_ms,'initial_task_ms':round(metrics.get('TaskDuration',0)*1000),'initial_script_ms':round(metrics.get('ScriptDuration',0)*1000),'page_errors':len(errors),'reduced_motion':reduced,'offline_quote_filter':True,'budget_result':count},ensure_ascii=False))
        context.close()
    browser.close()
server.shutdown()

from pathlib import Path
from playwright.sync_api import sync_playwright
import json
r=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda route:route.abort())
 html=(r/'preview.html').read_text().replace('<script id="data"','<script>const store={};Object.defineProperty(window,"localStorage",{value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=v}})</script><script id="data"',1)
 page.set_content(html,wait_until='domcontentloaded')
 assert page.evaluate('places.length===272 && places.every(p=>photoURL(p)===thumb(p.video))')
 assert page.locator('.card').count()>0
 assert page.locator('.card .pic img').count()==page.locator('.card').count()
 assert page.evaluate('Array.from(document.querySelectorAll(".card .pic img")).every(e=>e.src.startsWith("https://i.ytimg.com/vi/"))')
 assert '좌표 자료 대조' not in page.locator('.card').first.inner_text()
 assert page.locator('.card .pic').first.evaluate('(e)=>Math.abs(e.clientWidth/e.clientHeight-16/9)<0.03')
 page.locator('.card').first.scroll_into_view_if_needed();page.wait_for_timeout(300)
 assert page.locator('.card .pic.photo-failed').count()>0
 assert page.locator('.card .pic.photo-failed .fallback').first.is_visible()
 page.locator('.card [data-detail]').first.click();assert page.locator('.video img[src*="ytimg.com"]').count()>0
 assert '실제 매장 사진' in page.locator('.photo-credit').inner_text()
 assert page.locator('.audit-box').count()==0
 page.locator('.detail [data-save]').first.click()
 for w in [320,390,768,900,1250,1600]:
  page.set_viewport_size({'width':w,'height':900})
  for tab in ['home','explore','creators','mine']:
   page.locator(f'#nav [data-tab="{tab}"]').click()
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,tab)
   assert page.evaluate('Array.from(document.querySelectorAll(".card .pic img,.compact .pic img")).every(e=>e.src.startsWith("https://i.ytimg.com/vi/"))'),(w,tab)
   assert page.evaluate('Array.from(document.querySelectorAll(".cardbody")).every(e=>e.scrollHeight<=e.clientHeight+1)'),(w,tab)
 assert not errors,errors
 b.close()
print('PASS: all 272 thumbnail URLs match existing primary videos; 16:9 cards; fallback on network failure; detail videos and source dates; save; six widths x four tabs. External network deliberately blocked.')

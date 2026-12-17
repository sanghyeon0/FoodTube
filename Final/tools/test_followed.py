from pathlib import Path
import json
from playwright.sync_api import sync_playwright
r=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1400,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda route:route.abort())
 def load(store={}):
  html=(r/'preview.html').read_text().replace('<script id="data"','<script>const store='+json.dumps(store,ensure_ascii=False)+';Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=v}})</script><script id="data"',1)
  global page
  page.close();page=b.new_page(viewport={'width':1400,'height':900});page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda route:route.abort());page.set_content(html,wait_until='domcontentloaded')
 load();assert page.locator('.verified-panel').count()==0;assert page.locator('.hero-layout').evaluate('(e)=>e.children.length')==1
 page.locator('button[data-tab="creators"]').first.click();names=page.locator('[data-follow]').evaluate_all('(es)=>es.map(e=>e.dataset.follow)');assert len(names)>1
 for name in names[:2]:page.locator(f'[data-follow="{name}"]').click()
 assert page.evaluate('followed.size')==2;expected=page.evaluate('followingPlaces().length');assert expected>0
 stored=page.evaluate('store');load(stored);assert page.evaluate('followed.size')==2;assert page.locator('button[data-action="followed-map"]').count()==1
 page.locator('button[data-action="followed-map"]').click();assert page.evaluate('filtered().length')==expected;assert page.evaluate('filtered().every(p=>creators(p).some(c=>followed.has(c)))')
 page.locator('button[data-action="list"]').click();assert page.locator('.card').count()>0;page.locator('button[data-action="followed-filter"]').click();assert page.evaluate('filtered().length')==272
 page.locator('#nav button[data-tab="creators"]').click();page.locator('[aria-pressed="true"][data-follow]').first.click();assert page.evaluate('followed.size')==1;page.locator('[aria-pressed="true"][data-follow]').first.click();assert page.evaluate('followed.size')==0
 load(page.evaluate('store'));assert page.evaluate('followed.size')==0;assert page.locator('.follow-panel button[data-tab="creators"]').inner_text()=='유튜버 선택하기'
 assert not errors,errors;print('PASS: remove home verified panel, choose two creators, simulated storage reload, filtered map/list, restore all 272, deselect both, empty state. Creator count:',len(names));b.close()

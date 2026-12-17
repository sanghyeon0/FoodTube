"""Chromium simulated LocalStorage reload, new recommendation and error states.
External hosts are deliberately blocked; no online map/video or Flutter coverage.
Browser navigation is blocked in this environment; storage is simulated.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, collections
ROOT=Path(__file__).resolve().parents[1]
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1440,'height':1000});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.route('**/*',lambda route:route.abort())
  def load(store):
   html=(ROOT/'preview.html').read_text().replace('<script id="data"','<script>window.store='+json.dumps(store,ensure_ascii=False)+';Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:k=>window.store[k]??null,setItem:(k,v)=>window.store[k]=v}})</script><script id="data"',1)
   page.set_content(html,wait_until='domcontentloaded')
  load({});assert not page.locator('[data-action="login"]').count();assert page.locator('.follow-panel').count()==1
  page.locator('.follow-panel [data-tab="creators"]').click();names=page.locator('[data-follow]').evaluate_all('(es)=>es.map(e=>e.dataset.follow)');assert len(names)==19
  for name in names[:2]:page.locator(f'[data-follow="{name}"]').click()
  page.locator('#nav [data-tab="home"]').click();assert page.locator('.follow-panel .recommend-reason').count()>0;assert page.evaluate('followedPicks().every(p=>!isSaved(p)&&creators(p).some(n=>followed.has(n)))');assert page.evaluate('recommended().length>0');expected=page.evaluate('followingPlaces().length');
  page.locator('.follow-panel [data-detail]').first.click();id=page.evaluate('state.detail');page.locator(f'[data-save="{id}"]').click();page.locator('select[name="status"]').select_option('방문 완료');page.locator('select[name="stars"]').select_option('5');page.locator('#recordForm textarea[name="note"]').fill('시연용 테스트');page.locator('#recordForm button').click();stored=page.evaluate('window.store');page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda route:route.abort());load(stored);assert page.evaluate('followed.size')==2;assert page.evaluate('(id)=>records[id].stars',id)==5;assert page.evaluate('(id)=>records[id].note',id)=='시연용 테스트';assert page.evaluate('(id)=>followedPicks().every(p=>p.id!==id)',id);assert page.evaluate('(()=>{let other=false;for(const p of recommended()){const match=creators(p).some(n=>followed.has(n));if(!match)other=true;else if(other)return false}return true})()');
  page.locator('[data-action="followed-map"]').click();assert page.evaluate('filtered().length')==expected;page.locator('[data-action="followed-filter"]').click();assert page.evaluate('filtered().length')==272
  page.locator('#searchForm input').fill('없는가게ZZZ123');page.locator('#searchForm button').click();assert page.locator('h2').first.inner_text()=='0곳';assert '조건에 맞는' in page.locator('#app').inner_text();page.locator('[data-action="reset"]').click();assert page.evaluate('filtered().length')==272
  page.evaluate('openDetail("1055")');assert page.locator('.audit-box').count()==0;assert page.locator('.shared-warning').count()==1;assert '여러 식당 연결 영상' in page.locator('.video').first.inner_text()
  for w in [320,390,768,900,1250,1600]:
   page.set_viewport_size({'width':w,'height':900});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
  page.set_viewport_size({'width':1440,'height':1000});page.locator('#nav [data-tab="mine"]').click();assert '방문 완료' in page.locator('.stats').inner_text();assert not page.locator('[data-action="login"]').count();assert page.locator('.compact').count()==1
  # User-visible screenshots, offline status retained.
  if __import__('os').getenv('FT_SCREENSHOTS'):
   out=Path(__import__('os').environ['FT_SCREENSHOTS']);out.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(out/'mine.png'),full_page=False);page.locator('#nav [data-tab="home"]').click();page.screenshot(path=str(out/'home.png'),full_page=False);page.locator('#nav [data-tab="creators"]').click();page.screenshot(path=str(out/'creators.png'),full_page=False);page.evaluate('openDetail("1055")');page.screenshot(path=str(out/'detail.png'),full_page=False)
  assert not errors,errors;b.close()
 print('PASS: simulated LocalStorage reload, selected creators/review persistence, priority and reason, exclude saved, all 272 restore, empty search, login hidden, hidden audit panel/shared warning, detail 6 widths; external network blocked.')
finally:pass

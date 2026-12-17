from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort())
 html=(root/'preview.html').read_text().replace('<script id="data"','<script>window.store={};Object.defineProperty(window,"localStorage",{value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=v}})</script><script id="data"',1)
 page.set_content(html,wait_until='domcontentloaded');assert page.locator('.profile-rail .profile-button').count()==19
 assert page.locator('.profile-rail').evaluate('(e)=>e.scrollWidth>e.clientWidth')
 page.locator('[data-action="rail-next"]').first.click();page.wait_for_timeout(450);assert page.locator('.profile-rail').evaluate('(e)=>e.scrollLeft>0')
 page.locator('.creator-head [data-tab="creators"]').click();assert page.locator('.creator-card').count()==19
 page.locator('#creatorSearch').fill('서울사는');assert page.locator('.creator-card').count()==1;assert '서울 사는 남자' in page.locator('.creator-card').inner_text()
 page.locator('[data-follow]').click();assert page.locator('[data-follow]').get_attribute('aria-pressed')=='true'
 page.locator('#creatorSearch').fill('쯔양');page.locator('[data-follow]').click();assert page.evaluate('followed.size')==2
 page.locator('[data-action="creator-clear"]').click();page.locator('[data-action="creator-mine"]').click();assert page.locator('.creator-card').count()==2
 page.locator('#creatorSearch').fill('없는채널zz');assert page.locator('.creator-card').count()==0;assert '검색 결과가 없어요' in page.locator('#creatorResults').inner_text()
 page.locator('[data-action="creator-clear"]').click();page.locator('[data-action="creator-all"]').click();assert page.locator('.creator-card').count()==19
 assert page.evaluate('JSON.parse(store["foodtube13.followedCreators"]).length')==2
 for w in [320,390,768,900,1250,1600]:
  page.set_viewport_size({'width':w,'height':900})
  for tab in ['home','creators','explore','mine']:
   page.locator(f'#nav [data-tab="{tab}"]').click();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,tab)
 page.set_viewport_size({'width':1440,'height':900});page.locator('#nav [data-tab="home"]').click();assert page.locator('.follow-panel .profile-button').count()==2
 page.locator('.follow-panel [data-action="manage-followed"]').click();assert page.locator('.creator-card').count()==2
 page.locator('.creator-card .profile-link').first.click();assert page.evaluate('filtered().every(p=>creators(p).includes(state.creator))');assert page.evaluate('filtered().length>0');assert page.evaluate('filtered().length===creatorCount(state.creator)')
 page.locator('#nav [data-tab="creators"]').click();page.locator('[data-action="creator-mine"]').click();page.locator('[data-follow]').first.click();assert page.locator('.creator-card').count()==1
 page.locator('[data-follow]').first.click();assert '아직 선택한 유튜버가 없어요' in page.locator('#creatorResults').inner_text()
 assert not errors,errors
 b.close()
print('PASS: 19 creator profiles, horizontal scroll, search with spaces ignored, multi-select, selected-only filter, empty states, storage mock, exact creator filtering, 6 viewport widths x 4 tabs.')

from pathlib import Path
from playwright.sync_api import sync_playwright
import json
r=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':1440,'height':900});p.route('**/*',lambda route:route.abort());errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 store={'foodtube13.followedCreators':json.dumps(['김사원세끼','없는채널']), 'foodtube12.records':json.dumps({'7':{'status':'invalid','stars':'bad','note':'wrong','date':123},'unknown':{'status':'방문 완료'}})}
 html=(r/'preview.html').read_text().replace('<script id="data"','<script>window.store='+json.dumps(store)+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=v}})</script><script id="data"',1)
 p.set_content(html,wait_until='domcontentloaded');assert p.evaluate('followed.size')==1;assert p.evaluate('records["7"].status')=='방문 예정';assert p.evaluate('records["7"].stars')==0;assert p.evaluate('records["7"].note')=='';assert p.evaluate('records["7"].date')=='';assert p.evaluate('Object.keys(records).length')==1
 p.locator('#nav [data-tab="creators"]').click();assert p.locator('.official-link').count()==4;assert p.locator('.official-link').evaluate_all('(es)=>es.every(e=>e.href.startsWith("https://www.youtube.com/channel/")&&e.rel.includes("noopener"))');assert not errors,errors
 b.close()
print('PASS: invalid/stale local records repaired in HTML; unknown selected channel filtered; 4 verified channel links and safe external link attributes.')

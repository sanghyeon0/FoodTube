from pathlib import Path
import json
from playwright.sync_api import sync_playwright
r=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':1200,'height':900});p.route('**/*',lambda route:route.abort());errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 data=json.loads((r/'assets/places.json').read_text(encoding='utf-8'));ids=[x['id'] for x in data[:2]]
 store={'foodtube12.records':json.dumps({ids[0]:{'status':'방문 완료','stars':5,'note':'','date':''},ids[1]:{'status':'방문 예정','stars':0,'note':'','date':''}})}
 html=(r/'preview.html').read_text(encoding='utf-8').replace('<script id="data"','<script>window.store='+json.dumps(store)+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=v}})</script><script id="data"',1)
 p.set_content(html,wait_until='domcontentloaded',timeout=8000)
 assert p.evaluate('tasteWeight({status:"방문 완료",stars:5})')==4
 assert p.evaluate('tasteWeight({status:"방문 완료",stars:1})')==0
 assert p.evaluate('tasteWeight({status:"방문 예정",stars:0})')==1
 assert '데이터 확인 상태' not in p.locator('#app').inner_text()
 assert p.evaluate('recommended().every(x=>!isSaved(x))')
 p.locator('#nav [data-tab="mine"]').click(timeout=5000)
 text=p.locator('#app').inner_text();assert '방문 완료율 50% (1/2)' in text,text[:500];assert '평균 별점: 5.0/5 (1곳)' in text
 assert not errors,errors
 b.close()
print('PASS: weighted recommendation, excluded saved places, hidden data-status panel, visit completion and average stars (offline Chromium).')

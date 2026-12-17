"""Offline browser regression: mocked storage/geolocation; no live links."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    page=b.new_page(viewport={'width':1280,'height':900},accept_downloads=True)
    page.route('**/*',lambda route:route.abort())
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
    setup='''<script>window.store={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.store[k]??null,setItem:(k,v)=>window.store[k]=v}});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{getCurrentPosition:cb=>cb({coords:{latitude:37.56,longitude:126.97}})}})</script>'''
    page.set_content((ROOT/'preview.html').read_text(encoding='utf-8').replace('<script id="data"',setup+'<script id="data"',1),wait_until='domcontentloaded')
    ids=page.evaluate('places.slice(0,3).map(p=>p.id)');first,second,third=ids
    page.evaluate('(ids)=>{openDetail(ids[0]);openDetail(ids[1]);openDetail(ids[0]);}',ids)
    assert page.evaluate('recentIds')==[first,second]
    assert json.loads(page.evaluate("window.store['foodtube15.recent']"))==[first,second]
    page.evaluate('(id)=>toggle(byId(id))',first)
    page.locator('#nav [data-tab="mine"]').click()
    with page.expect_download() as dl:page.locator('[data-action="backup"]').click()
    data=json.loads(dl.value.path().read_text(encoding='utf-8'));assert data['format']=='foodtube-personal-v1' and first in data['records']
    data['records'][first]={'status':'방문 완료','stars':5,'note':'기존 기록 유지'}
    data['records'][third]={'status':'방문 완료','stars':9,'note':'새 기록','date':'2026-12-15'}
    data['records']['unknown']={'status':'방문 예정'};data['recent']=[third,'unknown'];data['followed']=[page.evaluate('creators(places[0])[0]'),'unknown']
    page.locator('#backupFile').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':json.dumps(data,ensure_ascii=False).encode()})
    page.wait_for_function('(id)=>records[id]?.stars===5',arg=third)
    assert page.evaluate('(id)=>records[id].status',first)=='방문 예정'
    assert page.evaluate('!Object.hasOwn(records,"unknown") && followed.size===1')
    assert page.evaluate('recentIds')==[first,second,third]
    before=page.evaluate('backupText()');page.locator('#backupFile').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{bad}'})
    assert page.evaluate('backupText()')==before
    page.locator('[data-action="clear-recent"]').click();assert page.evaluate('recentIds.length')==0
    page.locator('#nav [data-tab="explore"]').click();page.evaluate('state.area=places[0].province;render()');area=page.evaluate('state.area')
    page.locator('[data-action="locate"]').click();assert page.evaluate('state.order')=='거리순' and page.evaluate('state.area')==area
    assert page.evaluate('filtered().every((p,i,a)=>i===0||distance(a[i-1])<=distance(p))')
    assert '직선거리' in page.locator('.card').first.inner_text()
    page.evaluate('(id)=>openDetail(id)',first);assert page.get_by_text('네이버 지도 검색',exact=True).count()==1
    for w in [320,390,768,1280]:
        page.set_viewport_size({'width':w,'height':900});page.locator('#nav [data-tab="mine"]').click();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
    assert not errors,errors
    b.close()
print('PASS: recent history dedup/storage/clear, JSON download, merge/import/invalid input, mocked location sorting preserving filters, distance labels, map link and 4 viewport widths')

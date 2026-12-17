from pathlib import Path
import json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'assets/places.json').read_text(encoding='utf-8'))
assert len(data)==436 and all(p['address'].strip() for p in data)
assert len({p['id'] for p in data})==436
assert sum(p['latitude'] is not None for p in data)==410
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':850},accept_downloads=True)
 page.route('**/*',lambda route:route.abort())
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 setup="""<script>window.store={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.store[k]??null,setItem:(k,v)=>window.store[k]=v}});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{getCurrentPosition:cb=>cb({coords:{latitude:37.56,longitude:126.97}})}})</script>"""
 page.set_content((ROOT/'preview.html').read_text(encoding='utf-8').replace('<script id="data"',setup+'<script id="data"',1),wait_until='domcontentloaded')
 ids=page.evaluate('places.slice(0,3).map(p=>p.id)')
 page.evaluate('(id)=>{toggle(byId(id));remember(id);toggleCreator(creators(byId(id))[0])}',ids[0])
 page.locator('#nav [data-tab="mine"]').click()
 assert page.locator('#profileSelect').input_value()=='default'
 assert page.evaluate('Object.keys(records).length')==1
 page.once('dialog',lambda d:d.accept('사용자 B'))
 page.locator('[data-action="new-profile"]').click()
 assert page.evaluate('profileName()')=='사용자 B'
 assert page.evaluate('Object.keys(records).length===0&&followed.size===0&&recentIds.length===0')
 bid=page.locator('#profileSelect').input_value()
 page.evaluate('(id)=>{toggle(byId(id));remember(id);toggleCreator(creators(byId(id))[0])}',ids[1])
 assert page.evaluate('Object.keys(records).length')==1
 page.locator('#profileSelect').select_option('default')
 assert page.evaluate('(id)=>Object.hasOwn(records,id)&&Object.keys(records).length===1&&recentIds[0]===id',ids[0])
 page.locator('#profileSelect').select_option(bid)
 assert page.evaluate('(id)=>Object.hasOwn(records,id)&&Object.keys(records).length===1&&recentIds[0]===id',ids[1])
 assert page.evaluate("Object.keys(window.store).some(k=>k.startsWith('foodtube12.records.profile.'))")
 with page.expect_download() as dl:page.locator('[data-action="backup"]').click()
 bk=json.loads(dl.value.path().read_text(encoding='utf-8'))
 assert ids[1] in bk['records'] and ids[0] not in bk['records']
 # verify B-only restore with A left untouched
 page.evaluate('(id)=>restoreBackup(JSON.stringify({format:"foodtube-personal-v1",records:{[id]:{status:"방문 완료",stars:5,note:"테스트"}},followed:[],recent:[]}))',ids[2])
 assert page.evaluate('(id)=>records[id].stars===5',ids[2])
 page.locator('#profileSelect').select_option('default')
 assert page.evaluate('(id)=>!Object.hasOwn(records,id)',ids[2])
 page.locator('#nav [data-tab="browse"]').click()
 assert page.evaluate('filtered().length')==436
 page.locator('#nav [data-tab="explore"]').click()
 page.locator('[data-action="locate"]').click()
 assert page.evaluate('filtered().every(hasPoint)&&filtered().length===410')
 for w in [320,390,768,1280]:
  page.set_viewport_size({'width':w,'height':850})
  page.locator('#nav [data-tab="mine"]').click()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
 assert not errors,errors
 b.close()
print("PASS: 436 addresses, 410 coordinates, profile creation/switch, isolated save/follow/recent/backup/restore, map and mobile width.")

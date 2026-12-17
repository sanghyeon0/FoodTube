"""Local file-based catalog management. No API calls. All changes reviewed before applying."""
import csv, io, math, copy, json, datetime as dt, hashlib, uuid
from collections import defaultdict
from pathlib import Path
import monthly_update as m
ROOT=m.ROOT
SOURCE='https://www.data.go.kr/data/15083033/fileData.do'

def stamp(): return dt.datetime.now(m.KST).isoformat(timespec='seconds')
def today(): return stamp()[:10]
def revision(): return hashlib.sha256((ROOT/'assets/places.json').read_bytes()).hexdigest()
def catalog(): return m.validate(m.read(ROOT/'assets/places.json'))
def change(p,fields,source,checked):
    return {'approved':True,'id':p['id'],'expected_name':p['name'],'expected_address':p['address'],'source':source,'checked_on':checked,'fields':fields}
def check_source(source,checked):
    if not m.https(source) or not m.date(checked): raise ValueError('HTTPS 자료 출처와 오늘 이전 확인일을 입력하세요.')
def csv_review(places,raw,source,checked):
    check_source(source,checked)
    try: text=raw.decode('utf-8-sig')
    except UnicodeDecodeError: text=raw.decode('cp949')
    reader=csv.DictReader(io.StringIO(text)); cols=set(reader.fieldnames or [])
    if {'상호명','도로명주소'}<=cols: korean=True
    elif {'name','address'}<=cols: korean=False
    else: raise ValueError('CSV에 상호명·도로명주소 또는 name·address 열이 필요합니다.')
    def val(r,k,e): return str(r.get(k if korean else e) or '').strip()
    wanted={(m.norm(p['name']),m.norm(p['address'])):p for p in places}
    stable={str(p.get('coordinate_record')):p for p in places if p.get('coordinate_record')}
    missing=defaultdict(list)
    for p in places:
        if not p['address']:missing[m.norm(p['name'])].append(p)
    matches=defaultdict(list); moved=defaultdict(set); rows=0
    for r in reader:
        rows+=1
        if korean and r.get('상권업종대분류명') and r['상권업종대분류명'].strip()!='음식':continue
        n=val(r,'상호명','name'); branch=val(r,'지점명','branch'); addr=val(r,'도로명주소','address')
        if not n or not addr:continue
        name=n+branch if branch and m.norm(branch) not in m.norm(n) else n
        p=wanted.get((m.norm(name),m.norm(addr)))
        if not p:
            candidates=[x for x in missing.get(m.norm(name),[]) if m.norm(x['province']) in m.norm(addr) and m.norm(x['local_area']) in m.norm(addr)]
            if len(candidates)==1:
                p=candidates[0]
        if not p:
            s=stable.get(val(r,'상가업소번호','coordinate_record'))
            if s and m.norm(s['address'])!=m.norm(addr):moved[s['id']].add(addr)
            continue
        fields={'address':addr} if not p['address'] else {}
        for key,kor in [('phone','전화번호'),('hours_note','영업시간'),('menu','대표메뉴'),('price_note','가격'),('business_note','영업상태명')]:
            v=val(r,kor,key)
            if v and v!=p.get(key):fields[key]=v
        try:
            lat=float(val(r,'위도','latitude'));lon=float(val(r,'경도','longitude'))
            if math.isfinite(lat) and math.isfinite(lon) and 33<=lat<=39 and 124<=lon<=132 and (p.get('latitude') is None or abs(lat-p['latitude'])>0.00001 or abs(lon-p['longitude'])>0.00001):
                fields.update(address=addr if not p['address'] else p['address'],latitude=lat,longitude=lon,coordinate_source=source,coordinate_checked_on=checked,location_audit='CSV 상호·주소 일치 · 관리자 검토 · 현장 미확인')
        except (TypeError,ValueError):pass
        matches[p['id']].append(fields)
    changes=[];ambiguous=[];unchanged=0
    for p in places:
        found=matches.get(p['id'],[])
        if len(found)>1:ambiguous.append(p['name']);continue
        if found:
            if found[0]:changes.append(change(p,found[0],source,checked))
            else:unchanged+=1
    return {'changes':changes,'additions':[],'deletions':[]}, {'rows':rows,'matched':len(matches),'unchanged':unchanged,'unmatched':len(places)-len(matches),'ambiguous':ambiguous,'moved':[{'name':p['name'],'old':p['address'],'candidates':sorted(moved[p['id']])} for p in places if p['id'] in moved]}

def apply_doc(places,doc):
    if not isinstance(doc,dict):raise ValueError('JSON은 검토 문서 객체여야 합니다.')
    for k in ('changes','additions','deletions'):
        if not isinstance(doc.get(k,[]),list):raise ValueError('잘못된 검토 목록')
    # Prevent duplicate operations and ambiguous identifiers; only approved entries.
    ids=[]
    for k in ('changes','deletions'):
        ids += [str(x.get('id')) for x in doc.get(k,[]) if x.get('approved') is True]
    if len(ids)!=len(set(ids)):raise ValueError('같은 맛집에 중복된 작업이 있습니다.')
    out,n,a=m.apply_review(places,doc,today());deleted=0
    for item in doc.get('deletions',[]):
        if item.get('approved') is not True:continue
        check_source(item.get('source'),item.get('checked_on'))
        p=next((p for p in out if p['id']==str(item.get('id'))),None)
        if not p or p['name']!=item.get('expected_name') or p['address']!=item.get('expected_address') or not str(item.get('reason','')).strip():raise ValueError('삭제 대상 또는 근거가 일치하지 않습니다.')
        out.remove(p);deleted+=1
    # Never silently change identities or duplicate video relationships.
    index=defaultdict(set)
    for p in out:
        for v in m.videos(p):index[v['video']].add(p['id'])
    for p in out:
        p['shared_video_ids']=sorted({v['video'] for v in m.videos(p) if len(index[v['video']])>1});p['shared_video_count']=len(p['shared_video_ids']);p['channels']=list(dict.fromkeys(v['creator'] for v in m.videos(p)));p['channel_count']=len(p['channels'])
    if any(not p['address'].strip() for p in out):raise ValueError('주소가 없는 맛집은 등록할 수 없습니다. 주소를 입력하거나 삭제하세요.')
    return m.validate(out),n,a,deleted

def commit(doc,expected,monthly=False):
    if expected!=revision():raise ValueError('다른 작업으로 데이터가 바뀌었습니다. 다시 검토하세요.')
    places=catalog();out,n,a,d=apply_doc(places,doc); now=stamp(); status=m.read(ROOT/'assets/update_status.json');status['version']='17.2';writes={};assets=ROOT/'assets'
    notes=[f'파일·수동 검토: 수정 {n}, 신규 {a}, 삭제 {d}']
    if n+a+d:
        backup=ROOT/'updates/backups'/f'catalog_{dt.datetime.now(m.KST).strftime("%Y%m%d_%H%M%S_%f")}.json'
        writes[backup]=m.encode(places);writes[assets/'places.json']=m.encode(out);status['last_catalog_update']=now
        with (assets/'coordinates.csv').open(encoding='utf-8-sig',newline='') as f:cols=next(csv.reader(f))
        s=io.StringIO();w=csv.DictWriter(s,fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows([p for p in out if p.get('latitude') is not None]);writes[assets/'coordinates.csv']='\ufeff'+s.getvalue()
    if monthly:status['last_monthly_check']=now;status['last_check_status']='관리자 파일·수동 점검 완료';status['public_check']='파일 기반 관리 · API 미사용';notes.append('월간 점검 완료 (실시간 영업 확인 아님)')
    if not (n+a+d or monthly):return {'changed':0,'added':0,'deleted':0,'message':'반영할 변경 없음'}
    status['history']=[{'at':now,'notes':notes,'changed':n,'added':a,'deleted':d},*status.get('history',[])][:12];writes[assets/'update_status.json']=m.encode(status)
    # Preview is built in memory before any writes. Restore all originals if any write fails.
    template=(ROOT/'tools/preview_template.html').read_text(encoding='utf-8')
    from build_preview import render
    writes[ROOT/'preview.html']=render(template,out,status,m.read(assets/'video_metadata.json'))
    old={p:p.read_bytes() if p.exists() else None for p in writes}
    try:
        for p,v in writes.items():m.atomic(p,v)
    except Exception:
        for p,b in old.items():
            if b is None:p.unlink(missing_ok=True)
            else:p.write_bytes(b)
        raise
    return {'changed':n,'added':a,'deleted':d,'message':' · '.join(notes)}

def manual_doc(payload,places):
    action=payload.get('action');source=payload.get('source');checked=payload.get('checked_on');check_source(source,checked)
    p=next((p for p in places if p['id']==str(payload.get('id'))),None)
    fields=payload.get('fields',{})
    if not isinstance(fields,dict):raise ValueError('잘못된 필드')
    if action=='edit':
        if not p:raise ValueError('맛집 선택 필요')
        allowed={'menu','price_note','hours_note','phone','business_note','address'}
        if not set(fields)<=allowed:raise ValueError('수정할 수 없는 필드')
        fields={k:str(v).strip() for k,v in fields.items() if str(v).strip() and v!=p.get(k)}
        if not fields:raise ValueError('변경할 내용을 입력하세요.')
        return {'changes':[change(p,fields,source,checked)]}
    if action=='delete':
        if not p or payload.get('confirm_name')!=p['name'] or not str(payload.get('reason','')).strip():raise ValueError('삭제할 상호명과 삭제 사유를 정확히 입력하세요.')
        return {'deletions':[dict(change(p,{},source,checked),reason=payload['reason'])]}
    if action=='add':
        required=['name','province','local_area','category','address','menu','creator','video','latitude','longitude']
        if not all(str(fields.get(k,'')).strip() for k in required):raise ValueError('신규 맛집 필수 항목을 입력하세요.')
        new={k:str(fields[k]).strip() for k in required if k not in ('latitude','longitude')};new.update(id='manual-'+uuid.uuid4().hex,latitude=float(fields['latitude']),longitude=float(fields['longitude']),coordinate_source=source,coordinate_checked_on=checked,video_evidence='https://www.youtube.com/watch?v='+new['video'],video_evidence_checked_on=checked,related_videos=[],district=new['local_area'],views=0,views_status='실제 조회수 미확인',source=source,registration_label='15.0 신규 등록',registered_on=today(),location_audit='관리자 입력 · 현장 미확인',video_audit='관리자 입력 · 실제 재생 미확인')
        return {'additions':[{'approved':True,'place':new,'source':source,'checked_on':checked}]}
    raise ValueError('지원하지 않는 작업')

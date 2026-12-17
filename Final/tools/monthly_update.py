"""FoodTube monthly update: reviewed catalog changes, optional API checks.
No secrets in outputs; no inferred restaurant/video links. Python 3.10+ stdlib.
"""
import argparse, calendar, copy, csv, datetime as dt, json, math, os, re, sys, tempfile
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import urlopen
from urllib.error import HTTPError
import verify_youtube as yt
ROOT=Path(__file__).resolve().parents[1]
KST=dt.timezone(dt.timedelta(hours=9)); ID=re.compile(r'^[A-Za-z0-9_-]{11}$')
CHANNELS={'김사원세끼':'UC-x55HF1-IilhxZOzwJm7JA','먹보스 쭈엽이':'UCLwCHoQ9h7DPXvLwx5XwTQg','육식맨':'UC0VR2v4TZeGcOrZHnmwbU_Q','쯔양':'UCfpaSruWW3S4dibonKXENjA'}
PUBLIC_SOURCE='https://www.data.go.kr/data/15154916/openapi.do'
ALLOWED={'menu','price_note','hours_note','phone','address','latitude','longitude','coordinate_source','coordinate_checked_on','external_address_source','external_checked_on','detail_source','video','creator','related_videos','video_evidence','video_evidence_checked_on','location_audit','video_audit','business_note'}
LOCATION={'address','latitude','longitude','coordinate_source','coordinate_checked_on'}
VIDEO={'video','creator','related_videos'}
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def encode(v):return json.dumps(v,ensure_ascii=False,indent=2)+'\n'
def atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f: f.write(data);name=f.name
    os.replace(name,path)
def https(v):
    if not isinstance(v,str):return False
    try:
        u=urlsplit(v);return u.scheme=='https' and bool(u.hostname) and not u.username and not u.password
    except ValueError:return False
def date(s):return isinstance(s,str) and bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',s)) and dt.date.fromisoformat(s)<=dt.datetime.now(KST).date()
def videos(p):return [p,*p.get('related_videos',[])]
def validate(places):
    ids=set();identity=set()
    for p in places:
        for k in ('id','name','province','local_area','category','menu','creator','video'):
            if not isinstance(p.get(k),str) or not p[k].strip():raise ValueError(f'Missing {k}')
        if p['id'] in ids:raise ValueError('Duplicate place ID')
        ids.add(p['id']);ident=(norm(p['name']),norm(p.get('address')) or norm(p['province']+' '+p['local_area']))
        if ident in identity:raise ValueError('Duplicate name/address')
        identity.add(ident)
        if (p.get('latitude') is None)!=(p.get('longitude') is None):raise ValueError('Incomplete coordinate pair')
        if not isinstance(p.get('address'),str):raise ValueError('Invalid address')
        for k,lo,hi in [('latitude',33,39),('longitude',124,132)]:
            v=p.get(k)
            if v is None:continue
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError('Invalid coordinate')
        if p.get('latitude') is not None and not https(p.get('coordinate_source')):raise ValueError('Invalid coordinate source')
        if not isinstance(p.get('related_videos'),list):raise ValueError('related_videos must be a list')
        for v in videos(p):
            if not isinstance(v,dict) or not ID.fullmatch(str(v.get('video',''))) or not isinstance(v.get('creator'),str) or not v['creator'].strip():raise ValueError('Invalid video link')
    return places
def norm(s):
    s=str(s or '').replace('서울특별시','서울').replace('부산광역시','부산').replace('대구광역시','대구').replace('인천광역시','인천').replace('광주광역시','광주').replace('대전광역시','대전').replace('울산광역시','울산').replace('세종특별자치시','세종').replace('경기도','경기').replace('강원특별자치도','강원').replace('전북특별자치도','전북').replace('제주특별자치도','제주').replace('충청북도','충북').replace('충청남도','충남').replace('전라남도','전남').replace('경상북도','경북').replace('경상남도','경남')
    return re.sub(r'[^0-9a-z가-힣]','',s.lower())
def apply_review(places,doc,today):
    out=copy.deepcopy(places);by={p['id']:p for p in out};changed=added=0
    for item in doc.get('changes',[]):
        if item.get('approved') is not True:continue
        p=by.get(str(item.get('id'))); fields=item.get('fields',{});source=item.get('source');checked=item.get('checked_on')
        if p is None or not fields or not set(fields)<=ALLOWED or not https(source) or not date(checked):raise ValueError('Approved change needs valid ID, allowed fields, source and checked_on')
        if item.get('expected_name')!=p['name'] or item.get('expected_address')!=p['address']:raise ValueError('Review identity no longer matches')
        if set(fields)&LOCATION and set(fields)&LOCATION!={'address'} and not LOCATION<=set(fields):raise ValueError('Location correction requires address, both coordinates, source and date')
        if set(fields)&VIDEO and not {'video','creator','related_videos','video_evidence','video_evidence_checked_on'}<=set(fields):raise ValueError('Video correction requires all video fields and evidence')
        if set(fields)&LOCATION and set(fields)&LOCATION!={'address'} and (not https(fields['coordinate_source']) or not date(fields['coordinate_checked_on'])):raise ValueError('Location source/date invalid')
        if set(fields)&VIDEO and (not https(fields['video_evidence']) or not date(fields['video_evidence_checked_on'])):raise ValueError('Video evidence/date invalid')
        if not any(p.get(k)!=v for k,v in fields.items()):continue
        if set(fields)&LOCATION=={'address'} and fields['address']!=p['address']:
            p.update(latitude=None,longitude=None,coordinate_source=None,external_address_source=None,external_checked_on=None)
        p.update(fields);p['manual_update_source']=source;p['manual_updated_on']=checked;changed+=1
        if set(fields)&{'menu','price_note','hours_note'}:p['menu_checked_on']=checked
    for item in doc.get('additions',[]):
        if item.get('approved') is not True:continue
        p=copy.deepcopy(item.get('place',{})); source=item.get('source'); checked=item.get('checked_on')
        if p.get('id') in by:raise ValueError('New place ID already exists')
        if not https(source) or not date(checked) or not date(p.get('coordinate_checked_on')) or not https(p.get('video_evidence')) or not date(p.get('video_evidence_checked_on')):raise ValueError('New entry requires reviewed coordinates and original video evidence')
        p.setdefault('related_videos',[]);p.setdefault('photo',None);p.setdefault('card_photo',None);p['registration_label']='14.1 이후 신규 등록';p['registered_on']=today;p['manual_update_source']=source;p['manual_updated_on']=checked;p.setdefault('location_audit','관리자 검토 자료 · 현장 미확인');p.setdefault('video_audit','관리자 검토 자료 · 실제 재생 미확인');p.setdefault('added_week',4)
        out.append(p);by[p.get('id')]=p;added+=1
    validate(out)
    if any(not p['address'].strip() for p in out):raise ValueError('Address required for every published restaurant')
    if changed or added:
        index=defaultdict(set)
        for p in out:
            for v in videos(p):index[v['video']].add(p['id'])
        for p in out:
            p['shared_video_ids']=sorted({v['video'] for v in videos(p) if len(index[v['video']])>1});p['shared_video_count']=len(p['shared_video_ids']);p['channels']=list(dict.fromkeys(v['creator'] for v in videos(p)));p['channel_count']=len(p['channels'])
    return out,changed,added

def json_api(url,params):
    try:
        with urlopen(url+'?'+urlencode(params),timeout=35) as f: obj=json.load(f)
    except HTTPError as e:raise RuntimeError(f'API HTTP {e.code}') from None
    except (OSError,ValueError):raise RuntimeError('API network/response error') from None
    if not isinstance(obj,dict) or obj.get('error'):raise RuntimeError('API response error')
    return obj

def refresh_videos(places,key,stamp,fetch=yt.fetch):
    ids=sorted({v['video'] for p in places for v in videos(p)});out={}
    for i in range(0,len(ids),50):
        batch=ids[i:i+50];found=fetch(key,batch)
        for vid in batch:out[vid]=yt.classify(found.get(vid),stamp)
    return out

def discover(places,key,now,api=json_api):
    known={v['video'] for p in places for v in videos(p)};found={};cutoff=(now-dt.timedelta(days=35)).astimezone(dt.timezone.utc)
    for name,cid in CHANNELS.items():
        result=api('https://www.googleapis.com/youtube/v3/channels',{'part':'contentDetails','id':cid,'key':key});items=result.get('items')
        if not isinstance(items,list) or len(items)!=1:raise RuntimeError('Channel response missing')
        playlist=items[0]['contentDetails']['relatedPlaylists']['uploads']; token=None
        for _ in range(20):
            q={'part':'snippet,contentDetails','playlistId':playlist,'maxResults':50,'key':key}
            if token:q['pageToken']=token
            page=api('https://www.googleapis.com/youtube/v3/playlistItems',q)
            if not isinstance(page.get('items'),list):raise RuntimeError('Playlist response missing')
            older=False
            for it in page['items']:
                content=it.get('contentDetails',{});vid=content.get('videoId','');published=content.get('videoPublishedAt')
                if not published or not ID.fullmatch(vid):continue
                t=dt.datetime.fromisoformat(published.replace('Z','+00:00'))
                if t<cutoff:older=True;continue
                if vid not in known:found[vid]={'video':vid,'creator':name,'url':'https://www.youtube.com/watch?v='+vid,'published_at':published,'title':it.get('snippet',{}).get('title',''),'review':'미검토 · 방문 식당/쇼츠 여부 확인 필요'}
            token=page.get('nextPageToken')
            if not token or older:break
        else:raise RuntimeError('Playlist limit reached; review collection manually')
    return list(found.values())

def public_lookup(places,key,endpoint,api=json_api):
    # Endpoint must be copied from the official approved API operation; avoid guessing operation path.
    u=urlsplit(endpoint)
    if u.scheme!='https' or u.hostname!='apis.data.go.kr' or not u.path.startswith('/1741000/general_restaurants') or u.query or u.fragment or u.username or u.password:raise ValueError('Set official PUBLIC_DATA_ENDPOINT (no key/query)')
    result=[]
    for p in places:
        obj=api(endpoint,{'serviceKey':key,'pageNo':1,'numOfRows':100,'returnType':'json','cond[BPLC_NM::LIKE]':p['name']})
        body=obj.get('response',obj)
        if not isinstance(body,dict):raise RuntimeError('Public data response shape unknown')
        header=body.get('header',{});body=body.get('body',body)
        if header and str(header.get('resultCode','')) not in ('00','0','NORMAL_SERVICE'):raise RuntimeError('Public data API error')
        rows=body.get('items',body.get('data'))
        if isinstance(rows,dict):rows=rows.get('item',[])
        if isinstance(rows,dict):rows=[rows]
        if not isinstance(rows,list):raise RuntimeError('Public data response shape unknown')
        matches=[r for r in rows if norm(r.get('BPLC_NM'))==norm(p['name']) and norm(r.get('ROAD_NM_ADDR'))==norm(p['address'])]
        result.append({'id':p['id'],'name':p['name'],'address':p['address'],'matches':len(matches),'status_candidates':[{'status':r.get('SALS_STTS_NM'),'status_code':r.get('SALS_STTS_CD'),'road_address':r.get('ROAD_NM_ADDR'),'updated':r.get('DAT_UPDT_PNT')} for r in matches],'review':'관리자 확인 필요; 미일치/미검색은 폐업 근거 아님','source':PUBLIC_SOURCE})
    return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--apply',type=Path);ap.add_argument('--youtube',action='store_true');ap.add_argument('--public-data',action='store_true');ap.add_argument('--monthly',action='store_true');ap.add_argument('--video-only',action='store_true');ap.add_argument('--dry-run',action='store_true');a=ap.parse_args()
    now=dt.datetime.now(KST);today=now.date().isoformat();stamp=now.isoformat(timespec='seconds');assets=ROOT/'assets';out=ROOT/'updates';places=validate(read(assets/'places.json'));status=read(assets/'update_status.json');changes=additions=0;writes={};notes=[]
    if not(a.apply or a.youtube or a.public_data or a.monthly or a.video_only):ap.error('Select --apply, --monthly, --youtube, --video-only or --public-data')
    if a.apply:
        places,changes,additions=apply_review(places,read(a.apply),today)
        if changes or additions:
            writes[assets/'places.json']=encode(places);status['last_catalog_update']=stamp
            writes[out/'backups'/f'places_{now.strftime("%Y%m%d_%H%M%S_%f")}.json']=(assets/'places.json').read_text(encoding='utf-8')
            # Keep coordinate CSV synchronized with approved catalog edits.
            import io
            with (assets/'coordinates.csv').open(encoding='utf-8-sig',newline='') as f:columns=next(csv.reader(f))
            stream=io.StringIO();w=csv.DictWriter(stream,fieldnames=columns,extrasaction='ignore');w.writeheader();w.writerows(places);writes[assets/'coordinates.csv']='\ufeff'+stream.getvalue()
        notes.append(f'수동 검토 반영: 수정 {changes}, 신규 {additions}')
    if a.monthly or a.youtube or a.video_only:
        key=os.getenv('YOUTUBE_API_KEY','').strip()
        if not key:notes.append('YouTube API 키 미설정 · 수집 안 함')
        else:
            metadata=refresh_videos(places,key,stamp);writes[assets/'video_metadata.json']=encode(metadata);status['last_video_refresh']=stamp;status['checked_videos']=len(metadata);notes.append(f'영상 API 확인 {len(metadata)}개')
            if not a.video_only:
                candidates=discover(places,key,now);writes[out/'new_video_candidates.json']=encode({'checked_at':stamp,'channels':list(CHANNELS),'items':candidates});status['new_candidates']=len(candidates);notes.append(f'신규 영상 검토 후보 {len(candidates)}개 (4개 채널)')
    if a.monthly or a.public_data:
        key=os.getenv('PUBLIC_DATA_API_KEY','').strip();endpoint=os.getenv('PUBLIC_DATA_ENDPOINT','').strip()
        if not key or not endpoint:status['public_check']='API 키/주소 미설정';notes.append('공공데이터 API 미설정 · 확인 안 함')
        else:
            rows=public_lookup(places,key,endpoint);writes[out/'business_review.json']=encode({'checked_at':stamp,'items':rows});status['public_check']=f'{len(rows)}곳 조회 · 관리자 검토 필요';notes.append(status['public_check'])
    if a.monthly:status['last_monthly_check']=stamp;status['last_check_status']='수집 완료 · 관리자 검토 필요' if not any('미설정' in n for n in notes) else '부분 실행 · API 설정 필요'
    event={'at':stamp,'notes':notes,'changed':changes,'added':additions};status['history']=[event,*status.get('history',[])][:12]
    if not a.dry_run:
        # All input validation and network calls completed before file replacement.
        writes[assets/'update_status.json']=encode(status)
        previous={p:p.read_bytes() if p.exists() else None for p in writes}
        try:
            for path,data in writes.items():atomic(path,data)
            import subprocess
            subprocess.run([sys.executable,str(ROOT/'tools/build_preview.py')],check=True,cwd=ROOT)
        except Exception:
            for path,old in previous.items():
                if old is None:path.unlink(missing_ok=True)
                else:path.write_bytes(old)
            raise
    print('\n'.join(notes));print('Dry run: no files changed' if a.dry_run else 'Saved. Rebuild Flutter web to publish.')
if __name__=='__main__':
    try:main()
    except (ValueError,RuntimeError,KeyError,TypeError,OSError) as e:sys.exit('Update failed; previous catalog retained. '+str(e))

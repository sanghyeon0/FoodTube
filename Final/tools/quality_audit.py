"""Offline structural audit; no live verification or automatic deletion."""
import csv, json, collections, sys
from pathlib import Path
import monthly_update as m
ROOT=Path(__file__).resolve().parents[1]
def audit(places):
    m.validate(places)
    coords=collections.Counter((p['latitude'],p['longitude']) for p in places if p.get('latitude') is not None)
    vids=collections.defaultdict(set)
    for p in places:
        for v in m.videos(p):vids[v['video']].add(p['id'])
    rows=[]
    for p in places:
        flags=[]
        if not p.get('external_address_source') or not p.get('external_checked_on'):flags.append('외부 주소 대조 기록 없음')
        if not p.get('video_evidence_checked_on'):flags.append('원본 영상 설명 대조 기록 없음')
        if any(len(vids[v['video']])>1 for v in m.videos(p)):flags.append('공유 영상 · 해당 장면 검토')
        if p.get('latitude') is None:flags.append('좌표 미확인')
        if coords[(p['latitude'],p['longitude'])]>1:flags.append('동일 좌표 검토')
        if p.get('coordinate_match_level')=='address':flags.append('상호 표기차 · 주소 대조')
        rows.append({'id':p['id'],'name':p['name'],'address':p['address'],'video':p['video'],'latitude':p['latitude'],'longitude':p['longitude'],'flags':' / '.join(flags),'map_search':'https://map.naver.com/p/search/'+__import__('urllib.parse',fromlist=['quote']).quote(p['name']+' '+(p['address'] or p['province']+' '+p['local_area'])),'video_url':'https://www.youtube.com/watch?v='+p['video']})
    summary={'places':len(places),'unique_videos':len(vids),'channels':len({v['creator'] for p in places for v in m.videos(p)}),'address_evidence':sum(bool(p.get('external_address_source') and p.get('external_checked_on')) for p in places),'original_description_evidence':sum(bool(p.get('video_evidence_checked_on')) for p in places),'shared_videos':sum(len(ids)>1 for ids in vids.values()),'same_coordinate_groups':sum(n>1 for n in coords.values()),'review_places':sum(bool(r['flags']) for r in rows),'exact_duplicate_name_address':0,'live_verified':False}
    return summary,rows
if __name__=='__main__':
    s,rows=audit(m.read(ROOT/'assets/places.json')); out=ROOT/'updates';out.mkdir(exist_ok=True)
    (out/'quality_report.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (out/'quality_review.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['id','name','address','video','latitude','longitude','flags','map_search','video_url']);w.writeheader();w.writerows(rows)
    print(json.dumps(s,ensure_ascii=False,indent=2))

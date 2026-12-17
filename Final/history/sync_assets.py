"""Synchronize review exports and standalone preview with the Flutter assets."""
import csv,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'assets'
def load(name):return json.loads((A/name).read_text(encoding='utf-8'))
def write_csv(name,rows):
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with (A/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()} for r in rows)
def main():
    places=load('places.json');meta=load('video_metadata.json'); rows=[];unique={}
    for p in places:
        for v in [p,*p.get('related_videos',[])]:
            vid=v.get('video','')
            if not re.fullmatch(r'[A-Za-z0-9_-]{11}',vid):continue
            m=meta.get(vid,{})
            r=dict(place_id=p['id'],restaurant=p['name'],province=p.get('province','서울'),district=p['district'],local_area=p.get('local_area',p['district']),creator=v['creator'],video_id=vid,url='https://www.youtube.com/watch?v='+vid,views_reference=v.get('views'),duration_reference=v.get('duration'),reference_source=v.get('video_reference_source'),views_as_of=v.get('views_as_of'),source=v.get('source'),verification=v.get('status'),api_state=m.get('state','not_checked'),api_views=m.get('views'),api_seconds=m.get('seconds'),api_format=m.get('format'),api_checked_at=m.get('checked_at'),api_embeddable=m.get('embeddable'),api_title=m.get('title'),api_channel=m.get('channel_title'))
            rows.append(r);unique.setdefault(vid,r)
    write_csv('videos_review.csv',rows);write_csv('videos_unique.csv',list(unique.values()));write_csv('places_review.csv',places)
    html=ROOT/'preview.html';s=html.read_text(encoding='utf-8')
    start=s.index('const data=')+len('const data=');_,end=json.JSONDecoder().raw_decode(s[start:]);s=s[:start]+json.dumps(places,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+s[start+end:]
    start=s.index('const videoMeta=')+len('const videoMeta=');_,end=json.JSONDecoder().raw_decode(s[start:]);s=s[:start]+json.dumps(meta,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+s[start+end:];
    if 'const extraVideo=' in s:
        start=s.index('const extraVideo=')+len('const extraVideo=');_,end=json.JSONDecoder().raw_decode(s[start:]);s=s[:start]+json.dumps(load('video_details.json'),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+s[start+end:]
    html.write_text(s,encoding='utf-8')
    print(f'{len(places)} places, {len(unique)} unique IDs, {len(rows)} links, {len(meta)} API records; preview synced.')
if __name__=='__main__':main()

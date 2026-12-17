"""Fetch metadata in batches of 50. Never store or print API keys.
YouTube metadata is not proof of restaurant visit or actual playback.
"""
import argparse, datetime, json, os, re, sys, urllib.request, urllib.parse, urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ID=re.compile(r'^[A-Za-z0-9_-]{11}$')
def duration_seconds(value):
    m=re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',value or '')
    return sum(int(n or 0)*k for n,k in zip(m.groups(),(3600,60,1))) if m and any(m.groups()) else None

def classify(item, date):
    if item is None:return {'state':'unavailable','checked_at':date}
    s=item.get('status',{}); c=item.get('contentDetails',{}); sn=item.get('snippet',{}); st=item.get('statistics',{})
    seconds=duration_seconds(c.get('duration')); views=st.get('viewCount'); views=int(views) if str(views).isdigit() else None
    restriction=c.get('regionRestriction',{}); blocked='KR' in restriction.get('blocked',[]) or ('allowed' in restriction and 'KR' not in restriction['allowed'])
    state='public' if s.get('privacyStatus')=='public' and s.get('uploadStatus')=='processed' and not blocked else 'restricted'
    return {'state':state,'checked_at':date,'seconds':seconds,'views':views,'embeddable':s.get('embeddable') is True,'title':sn.get('title',''),'channel_title':sn.get('channelTitle',''),'published_at':sn.get('publishedAt',''),'format':'long' if seconds is not None and seconds>180 and sn.get('liveBroadcastContent','none')=='none' else 'review','live':sn.get('liveBroadcastContent','none')}

def fetch(key, ids):
    q=urllib.parse.urlencode({'part':'snippet,contentDetails,statistics,status','id':','.join(ids),'key':key})
    try:
        with urllib.request.urlopen('https://www.googleapis.com/youtube/v3/videos?'+q,timeout=30) as f: payload=json.load(f)
    except urllib.error.HTTPError as e: raise RuntimeError(f'YouTube API HTTP {e.code}; check key, quota and API activation') from None
    except (OSError,ValueError): raise RuntimeError('YouTube API network/response error') from None
    if not isinstance(payload.get('items'),list): raise RuntimeError('Invalid API response')
    return {x['id']:x for x in payload['items']}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=0);ap.add_argument('--dry-run',action='store_true');a=ap.parse_args()
    key=os.getenv('YOUTUBE_API_KEY','').strip()
    if not key:sys.exit('Set YOUTUBE_API_KEY in your terminal first.')
    p=json.loads((ROOT/'assets/places.json').read_text(encoding='utf-8'));ids=sorted({v['video'] for x in p for v in [x,*x.get('related_videos',[])] if ID.fullmatch(v.get('video',''))});ids=ids[:a.limit] if a.limit>0 else ids
    path=ROOT/'assets/video_metadata.json';data=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {};date=datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        for i in range(0,len(ids),50):
            batch=ids[i:i+50];found=fetch(key,batch)
            for vid in batch:data[vid]=classify(found.get(vid),date)
            print(f'{min(i+50,len(ids))}/{len(ids)} checked')
    except RuntimeError as e:sys.exit(str(e)+'; previous file retained.')
    if not a.dry_run:
        temp=path.with_suffix('.tmp');temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');temp.replace(path)
        print('Metadata saved. Run python tools/build_preview.py before building.')
    else:print('Dry run: nothing written.')
if __name__=='__main__':main()

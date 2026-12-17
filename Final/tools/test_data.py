from pathlib import Path
import json,csv,re
r=Path(__file__).resolve().parents[1];a=r/'assets';p=json.loads((a/'places.json').read_text());report=json.loads((a/'audit_13.json').read_text());ids={x['id'] for x in p};coords={x['id']:x for x in csv.DictReader((a/'coordinates.csv').open(encoding='utf-8-sig'))}
assert len(p)==len(ids)==report['input']==272
assert not {'8','108'}&ids
assert set(coords)==ids
assert len({(x['latitude'],x['longitude']) for x in p})==len(p)
assert all(33<=x['latitude']<=39 and 124<=x['longitude']<=132 and x['coordinate_source'].startswith('https://') for x in p)
assert all(abs(float(coords[x['id']]['latitude'])-x['latitude'])<1e-9 and abs(float(coords[x['id']]['longitude'])-x['longitude'])<1e-9 for x in p)
assert all(re.fullmatch(r'[A-Za-z0-9_-]{11}',v['video']) for x in p for v in [x,*x['related_videos']])
assert sum(bool(x['external_address_source']) for x in p)==7
assert all(not x.get('external_checked_on') or x.get('external_address_source') for x in p)
assert sum(bool(x.get('video_evidence_checked_on')) for x in p)==2
assert sum(bool(x.get('external_video_reference_checked_on')) for x in p)==2
assert sum(bool(x['photo']) for x in p)==13
assert all(x['photo'] is None or (x['photo']['credit'] and x['photo']['license_url'].startswith('https://') and '참고' in x['photo']['label']) for x in p)
html=(r/'preview.html').read_text();embedded=json.loads(html.split('<script id="data" type="application/json">')[1].split('</script>')[0]);assert embedded==p
print('PASS: 14 data checks; 272 candidates, 7 public address matches, 2 original descriptions rechecked, 2 secondary video references rechecked, 13 reference photos, identical HTML/Flutter datasets.')

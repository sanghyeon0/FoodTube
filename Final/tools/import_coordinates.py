"""Optional: import manually checked WGS84 coordinates from assets/coordinates.csv.
Run from project root: python tools/import_coordinates.py
Only rows with a coordinate source and both latitude/longitude are imported.
No network requests, no guessed coordinates, no credentials needed.
"""
import csv,json,math,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
file=root/'assets/places.json'
places=json.loads(file.read_text(encoding='utf-8'))
by_id={p['id']:p for p in places}
changes={}
with (root/'assets/coordinates.csv').open(encoding='utf-8-sig',newline='') as f:
    for line,row in enumerate(csv.DictReader(f),2):
        a,b,src=(row[k].strip() for k in ('latitude','longitude','coordinate_source'))
        if not (a or b or src):continue
        if not (a and b and src):raise ValueError(f'Row {line}: latitude, longitude and source required')
        lat,lon=float(a),float(b)
        if not (math.isfinite(lat) and math.isfinite(lon) and 33.0<=lat<=39.0 and 124.0<=lon<=132.0):raise ValueError(f'Row {line}: invalid Korea coordinate')
        if not src.startswith(('https://','http://')):raise ValueError(f'Row {line}: source URL required')
        id=row['id'].strip()
        if id not in by_id or row['name']!=by_id[id]['name'] or id in changes:raise ValueError(f'Row {line}: ID/name mismatch or duplicate')
        changes[id]=(lat,lon,src)
for id,(lat,lon,src) in changes.items():
    by_id[id].update(latitude=lat,longitude=lon,coordinate_source=src)
backup=file.with_suffix('.json.bak')
backup.write_bytes(file.read_bytes())
file.write_text(json.dumps(places,ensure_ascii=False,indent=2),encoding='utf-8')
with (root/'assets/places_review.csv').open('w',encoding='utf-8-sig',newline='') as f:
    fields=list(dict.fromkeys(k for p in places for k in p))  # 식당마다 필드가 달라도 모두 포함
    def cell(v): return json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows({k:cell(v) for k,v in p.items()} for p in places)
print(f'Imported {len(changes)} coordinate rows; total registered: {sum(p["latitude"] is not None for p in places)} / {len(places)}. Backup: {backup.name}')
print('Flutter asset updated. Run python tools/sync_assets.py to update the standalone HTML and CSV exports.')

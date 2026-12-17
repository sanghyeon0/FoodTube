from pathlib import Path
import json,csv
root=Path(__file__).resolve().parents[1];p=json.loads((root/'assets/places.json').read_text());ids={x['id'] for x in p};assert len(ids)==len(p)==274
allowed={'공공데이터 상호·지역 고유 일치','공공데이터 상호·주소 일치','공공데이터 상호 표기차·주소 일치','사업장 공개 자료','관광정보 지도 링크'}
assert all(x['coordinate_precision'] in allowed and 33<=x['latitude']<=39 and 124<=x['longitude']<=132 and x['coordinate_source'] for x in p)
assert json.JSONDecoder().raw_decode((root/'preview.html').read_text().split('const data=',1)[1])[0]==p
for f in (root/'assets').glob('*.csv'):
 with f.open(encoding='utf-8-sig') as h: assert all(x.get('id',x.get('place_id')) in ids for x in csv.DictReader(h)),f
print('PASS: 274 unique coordinate-backed rows; preview and CSV match')

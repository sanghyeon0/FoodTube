"""카카오 로컬 API로 좌표가 없는 식당의 위도·경도를 찾아 assets/coordinates.csv에 채웁니다.

사용법 (프로젝트 루트에서):
    1) https://developers.kakao.com 에서 앱을 만들고 'REST API 키'를 복사
    2) Windows PowerShell:  $env:KAKAO_REST_API_KEY="발급받은키"
       macOS/Linux:         export KAKAO_REST_API_KEY=발급받은키
    3) python tools/geocode_kakao.py            # 좌표 없는 식당만 검색
       python tools/geocode_kakao.py --dry-run  # 파일을 바꾸지 않고 결과만 출력
    4) assets/geocode_review.csv 에서 '확인 필요' 행을 직접 검토
    5) python tools/import_coordinates.py       # places.json에 반영

판정 기준
- '자동 확정': 가게 이름이 일치하고, 주소가 같은 '구'이며, 국내 좌표 범위 안인 경우
  -> coordinates.csv에 기록 (출처 = 카카오맵 장소 URL)
- '확인 필요': 후보는 있지만 이름 또는 구가 다른 경우 -> geocode_review.csv에만 기록
- '결과 없음': 검색 결과가 없는 경우

API 키는 이 스크립트에서만 사용하며 Flutter 앱(assets, lib)에는 절대 넣지 마세요.
"""
import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLACES = ROOT / 'assets/places.json'
COORDS = ROOT / 'assets/coordinates.csv'
REVIEW = ROOT / 'assets/geocode_review.csv'
API = 'https://dapi.kakao.com/v2/local/search/keyword.json'
FIELDS = ['id', 'name', 'latitude', 'longitude', 'coordinate_source']


def norm(text):
    """공백·괄호·지점명 표기 차이를 줄여 이름을 비교한다."""
    text = text or ''  # preserve branch/parenthetical distinctions
    return re.sub(r'[\s·,._\-&]+', '', text).lower()


def in_korea(lat, lon):
    return 33.0 <= lat <= 39.0 and 124.0 <= lon <= 132.0

PROVINCE_ALIASES = {'서울':('서울',), '경기':('경기',), '인천':('인천',), '부산':('부산',), '울산':('울산',), '경남':('경남','경상남도'), '대구':('대구',), '경북':('경북','경상북도'), '대전':('대전',), '세종':('세종',), '충북':('충북','충청북도'), '충남':('충남','충청남도'), '광주':('광주',), '전북':('전북','전라북도'), '전남':('전남','전라남도'), '강원':('강원',), '제주':('제주',)}
def province_matches(place, address):
    province = place.get('province','서울')
    return any(address.strip().startswith(alias) for alias in PROVINCE_ALIASES.get(province, (province,)))



def judge(place, doc):
    """카카오 검색 결과 1건을 평가해 (판정, 점수)를 돌려준다."""
    want, got = norm(place['name']), norm(doc.get('place_name', ''))
    address = f"{doc.get('address_name', '')} {doc.get('road_address_name', '')}"
    area = place.get('local_area',place['district'])
    same_district = any(province_matches(place, doc.get(key,'') or '') and area in (doc.get(key,'') or '') for key in ('address_name','road_address_name'))
    restaurant = doc.get('category_group_code') in ('FD6','CE7')
    try:
        lat, lon = float(doc['y']), float(doc['x'])
    except (KeyError, TypeError, ValueError):
        return '확인 필요', 0
    name_exact = want == got
    name_close = bool(want) and (want in got or got in want)
    score = (3 if name_exact else 2 if name_close else 0) + (2 if same_district else 0)
    if name_exact and same_district and restaurant and in_korea(lat, lon) and doc.get('place_url'):
        if '위치 추정' in place.get('address_precision',''): return '확인 필요', score
        if place.get('address_precision','').find('미확인') < 0 and re.search(r'\d',place.get('address','')):
            road=norm(doc.get('road_address_name','')).replace('서울특별시','서울')
            want_address=norm(place['address']).replace('서울특별시','서울')
            if road != want_address: return '확인 필요', score
        return '자동 확정', score
    return '확인 필요', score


def search(key, place):
    query = f"{place.get('province','서울')} {place.get('local_area',place['district'])} {place['name']}"
    url = API + '?' + urllib.parse.urlencode({'query': query, 'size': 15})
    req = urllib.request.Request(url, headers={'Authorization': f'KakaoAK {key}'})
    with urllib.request.urlopen(req, timeout=10) as res:
        return json.loads(res.read().decode('utf-8')).get('documents', [])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true', help='파일을 바꾸지 않음')
    parser.add_argument('--limit', type=int, default=0, help='처음 N곳만 검색 (테스트용)')
    args = parser.parse_args()

    key = os.environ.get('KAKAO_REST_API_KEY', '').strip()
    if not key:
        sys.exit('KAKAO_REST_API_KEY 환경변수를 먼저 설정하세요. (파일 상단 사용법 참고)')

    places = json.loads(PLACES.read_text(encoding='utf-8'))
    rows = {}
    if COORDS.exists():
        with COORDS.open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                rows[row['id'].strip()] = {k: (row.get(k) or '').strip() for k in FIELDS}

    targets = [p for p in places
               if p.get('latitude') is None and not rows.get(p['id'], {}).get('latitude')]
    if args.limit:
        targets = targets[:args.limit]
    print(f'좌표 없는 식당 {len(targets)}곳 검색 시작')

    review, counts = [], {'자동 확정': 0, '확인 필요': 0, '결과 없음': 0, '오류': 0}
    for i, p in enumerate(targets, 1):
        try:
            docs = search(key, p)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f'API 키 오류 ({e.code}). REST API 키인지, 카카오맵 API가 활성화됐는지 확인하세요.')
            counts['오류'] += 1
            review.append({'id': p['id'], 'name': p['name'], 'district': p['district'], 'result': f'오류 {e.code}'})
            continue
        except Exception as e:  # 네트워크 끊김 등
            counts['오류'] += 1
            review.append({'id': p['id'], 'name': p['name'], 'district': p['district'], 'result': '네트워크 또는 응답 오류'})
            continue
        if not docs:
            counts['결과 없음'] += 1
            review.append({'id': p['id'], 'name': p['name'], 'district': p['district'], 'result': '결과 없음'})
            continue
        judged = sorted(((judge(p, d), d) for d in docs), key=lambda x: -x[0][1])
        (verdict, _), best = judged[0]
        if sum(v[0][0]=='자동 확정' for v in judged)!=1:
            verdict='확인 필요'
        counts[verdict] += 1
        review.append({
            'id': p['id'], 'name': p['name'], 'district': p['district'], 'result': verdict,
            'kakao_name': best.get('place_name', ''), 'kakao_address': best.get('road_address_name') or best.get('address_name', ''),
            'latitude': best.get('y', ''), 'longitude': best.get('x', ''), 'kakao_url': best.get('place_url', ''),
        })
        if verdict == '자동 확정':
            rows[p['id']] = {'id': p['id'], 'name': p['name'],
                             'latitude': f"{float(best['y']):.6f}", 'longitude': f"{float(best['x']):.6f}",
                             'coordinate_source': best.get('place_url', '')}
        if i % 20 == 0:
            print(f'  {i}/{len(targets)} 처리')
        time.sleep(0.1)  # API 호출 간격

    print(' · '.join(f'{k} {v}' for k, v in counts.items()))
    if args.dry_run:
        for r in review:
            print(r)
        print('--dry-run: 파일을 변경하지 않았습니다.')
        return

    # 모든 식당이 한 줄씩 있도록 정리 (import_coordinates.py는 이름 일치를 검사함)
    for p in places:
        rows.setdefault(p['id'], {'id': p['id'], 'name': p['name'], 'latitude': '', 'longitude': '', 'coordinate_source': ''})
    ordered = sorted(rows.values(), key=lambda r: int(r['id']) if r['id'].isdigit() else 10**9)
    with COORDS.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(ordered)
    review_fields = ['id', 'name', 'district', 'result', 'kakao_name', 'kakao_address', 'latitude', 'longitude', 'kakao_url']
    with REVIEW.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=review_fields)
        w.writeheader()
        w.writerows(review)
    print(f'저장: {COORDS.name} (자동 확정분), {REVIEW.name} (전체 검토표)')
    print("'확인 필요' 행은 카카오맵 링크로 확인 후 coordinates.csv에 직접 옮겨 적고, "
          '마지막으로 python tools/import_coordinates.py 를 실행하세요.')


if __name__ == '__main__':
    main()

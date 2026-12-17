"""Match downloaded 소상공인시장진흥공단 상가(상권)정보 CSV files, offline.
Default: audit only. --apply: only unique exact name/branch + road address matches.
No network calls. Source: https://www.data.go.kr/data/15083033/fileData.do
"""
import argparse,csv,json,re,math,sys
from pathlib import Path
from collections import defaultdict
from datetime import date
from sync_assets import main as sync
ROOT=Path(__file__).resolve().parents[1]
SOURCE='https://www.data.go.kr/data/15083033/fileData.do'
ALIASES={'서울특별시':'서울','부산광역시':'부산','인천광역시':'인천','대구광역시':'대구','대전광역시':'대전','광주광역시':'광주','울산광역시':'울산','세종특별자치시':'세종','경기도':'경기','강원특별자치도':'강원','강원도':'강원','충청북도':'충북','충청남도':'충남','전북특별자치도':'전북','전라북도':'전북','전라남도':'전남','경상북도':'경북','경상남도':'경남','제주특별자치도':'제주','제주도':'제주'}
def norm(s):return re.sub(r'[\s·,._]+','',s or '').casefold()
def road(s):
    s=(s or '').strip()
    for a,b in ALIASES.items():
        if s.startswith(a):s=b+s[len(a):];break
    return norm(s)
def names(row):
    n=row.get('상호명','').strip();branch=row.get('지점명','').strip()
    return {norm(n+branch)} if branch and norm(branch) not in norm(n) else {norm(n)}
def rowkey(row):
    if not (row.get('상권업종대분류명','').strip()=='음식' or row.get('상권업종대분류코드','').strip()=='I2'):return []
    address=road(row.get('도로명주소',''))
    if not address or not re.search(r'\d',address):return []
    return [(n,address) for n in names(row) if n]
def placekey(p):return norm(p['name']),road(p.get('address'))
def read_rows(path):
    for enc in ('utf-8-sig','cp949'):
        try:
            with path.open(encoding=enc,newline='') as f:
                reader=csv.DictReader(f)
                required={'상호명','도로명주소','위도','경도'}
                if not required.issubset(reader.fieldnames or []):raise ValueError(f'{path}: CSV 열 확인 필요')
                yield from reader
            return
        except UnicodeDecodeError:
            if enc=='cp949':raise

def collect(places,files):
    wanted=defaultdict(list)
    for p in places:
        if p['latitude'] is None and not re.search('미확인|확인 필요|추정',p.get('address_precision','미확인')) and re.search(r'\d',p.get('address','')):wanted[placekey(p)].append(p['id'])
    matches=defaultdict(dict)
    for path in files:
        for row in read_rows(path):
            for key in rowkey(row):
                if key not in wanted:continue
                try: lat,lon=float(row['위도']),float(row['경도'])
                except (ValueError,TypeError):continue
                if not(math.isfinite(lat) and math.isfinite(lon) and 33<=lat<=39 and 124<=lon<=132):continue
                for pid in wanted[key]:matches[pid][(round(lat,6),round(lon,6))]=(lat,lon,path.name,row.get('상가업소번호',''))
    return matches

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('folder',type=Path);ap.add_argument('--apply',action='store_true');args=ap.parse_args()
    files=[args.folder] if args.folder.is_file() else sorted(args.folder.rglob('*.csv'))
    if not files:ap.error('압축을 푼 공공데이터 CSV 폴더를 지정하세요.')
    asset=ROOT/'assets/places.json';places=json.loads(asset.read_text(encoding='utf-8'));matches=collect(places,files);audit=[];n=0
    for p in places:
        if p['latitude'] is not None:continue
        found=matches.get(p['id'],{});status='일치 후보 1곳' if len(found)==1 else '복수 후보 검토' if found else '일치 없음'
        for lat,lon,filename,record in found.values():
            audit.append(dict(id=p['id'],name=p['name'],status=status,latitude=lat,longitude=lon,source=SOURCE,file=filename,record=record))
        if not found:audit.append(dict(id=p['id'],name=p['name'],status=status))
        if len(found)==1:
            n+=1
            if args.apply:
                lat,lon,filename,record=next(iter(found.values()));p.update(latitude=lat,longitude=lon,coordinate_source=SOURCE,coordinate_precision='공공데이터 상호·도로명 일치',coordinate_checked_on=date.today().isoformat(),coordinate_dataset=filename,coordinate_record=record)
    with (ROOT/'assets/public_coordinate_review.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['id','name','status','latitude','longitude','source','file','record']);w.writeheader();w.writerows(audit)
    if args.apply:
        asset.with_suffix('.json.bak').write_bytes(asset.read_bytes());asset.write_text(json.dumps(places,ensure_ascii=False,indent=2),encoding='utf-8')
        fields=['id','name','province','address','latitude','longitude','coordinate_precision','coordinate_source','coordinate_checked_on','coordinate_dataset','coordinate_record']
        with (ROOT/'assets/coordinates.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(places)
        sync()
    print(f'CSV {len(files)}개 · 상호/주소 고유 일치 {n}곳 · {"반영" if args.apply else "검토만"}; assets/public_coordinate_review.csv 확인')
if __name__=='__main__':main()

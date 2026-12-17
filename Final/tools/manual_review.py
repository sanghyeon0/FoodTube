"""Interactive, local-only editor for reviewed existing restaurant information."""
from pathlib import Path
import sys, subprocess, tempfile, datetime as dt
import monthly_update as m
places=m.read(m.ROOT/'assets/places.json')
q=input('가게 이름 검색: ').strip()
if not q:sys.exit('취소됨')
found=[p for p in places if m.norm(q) in m.norm(p['name'])]
if not found:sys.exit('검색 결과 없음')
for n,p in enumerate(found,1):print(f"{n}. {p['name']} | {p['address']} | ID={p['id']}")
try:
    n=int(input('번호 (0 취소): '));assert 1<=n<=len(found);p=found[n-1]
except (ValueError,AssertionError):sys.exit('취소됨')
fields={}
for key,label in [('menu','메뉴'),('price_note','가격'),('hours_note','영업시간'),('phone','전화번호'),('business_note','영업 상태/폐업 검토 안내')]:
    value=input(f'{label} [{p.get(key) or "미확인"}] (Enter 유지): ').strip()
    if value:fields[key]=value
if not fields:sys.exit('변경 없음')
source=input('실제 확인한 HTTPS 출처: ').strip();checked=input('실제 확인 날짜 (YYYY-MM-DD): ').strip()
if not m.https(source) or not m.date(checked):sys.exit('출처 또는 날짜가 올바르지 않습니다.')
print(p['name'],p['address'],fields,'출처:',source,'확인일:',checked)
if input('검토한 내용을 실제 데이터에 반영할까요? (YES): ').strip()!='YES':sys.exit('취소됨')
record={'changes':[{'approved':True,'id':p['id'],'expected_name':p['name'],'expected_address':p['address'],'source':source,'checked_on':checked,'fields':fields}]}
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'review.json';path.write_text(m.encode(record),encoding='utf-8')
    subprocess.run([sys.executable,str(m.ROOT/'tools/monthly_update.py'),'--apply',str(path)],check=True,cwd=m.ROOT)

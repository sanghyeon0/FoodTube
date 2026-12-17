"""Recover previous workflow's operational history only; never restore API metadata."""
import sys
from pathlib import Path
import monthly_update as m
path=m.ROOT/'assets/update_status.json'
old=m.read(Path(sys.argv[1]));local=m.read(path)
if old.get('version')!='14.0':raise SystemExit('Incompatible history')
merged={**local,**old}
for k in ('last_catalog_update','last_monthly_check','last_video_refresh'):
    merged[k]=max([v for v in [old.get(k),local.get(k)] if isinstance(v,str)],default=None)
seen={};
for h in [*old.get('history',[]),*local.get('history',[])]:seen[h['at']]=h
merged['history']=sorted(seen.values(),key=lambda h:h['at'],reverse=True)[:12]
m.atomic(path,m.encode(merged))

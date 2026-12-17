"""Run on this computer only. No credentials or API keys required."""
import json, secrets, webbrowser, argparse, datetime as dt
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlsplit, parse_qs
from pathlib import Path
import offline_update as o
import monthly_update as m
from quality_audit import audit
TOKEN=secrets.token_urlsafe(32); pending=None
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send(self,data,typ='application/json; charset=utf-8',status=200):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode('utf-8')
        self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Frame-Options','DENY');self.end_headers();self.wfile.write(data)
    def validhost(self):return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
    def do_GET(self):
        if not self.validhost():return self.send({'error':'Local only'},status=403)
        path=urlsplit(self.path).path
        if path=='/':return self.send((o.ROOT/'tools/admin.html').read_text(encoding='utf-8').replace('__TOKEN__',TOKEN).encode('utf-8'),'text/html; charset=utf-8')
        if path=='/quality':return self.send(dict(zip(('summary','rows'),audit(o.catalog()))))
        if path=='/state':return self.send({'places':o.catalog(),'status':m.read(o.ROOT/'assets/update_status.json'),'today':o.today()})
        if path=='/preview':return self.send((o.ROOT/'preview.html').read_bytes(),'text/html; charset=utf-8')
        return self.send({'error':'Not found'},status=404)
    def do_POST(self):
        global pending
        if not self.validhost() or self.headers.get('X-FoodTube-Token')!=TOKEN or self.headers.get('Origin')!=f'http://127.0.0.1:{self.server.server_port}':return self.send({'error':'Local only'},status=403)
        try:
            url=urlsplit(self.path);length=int(self.headers.get('Content-Length','0'))
            if not 0<=length<=160*1024*1024:raise ValueError('최대 160MB 파일만 지원합니다.')
            raw=self.rfile.read(length);places=o.catalog()
            if url.path in ('/import','/manual'):
                pending=None;rev=o.revision();summary={}
                if url.path=='/manual':doc=o.manual_doc(json.loads(raw),places)
                else:
                    q=parse_qs(url.query);kind=q.get('kind',[''])[0]
                    if kind=='csv':doc,summary=o.csv_review(places,raw,q.get('source',[''])[0],q.get('checked',[''])[0])
                    elif kind=='json':doc=json.loads(raw.decode('utf-8-sig'))
                    else:raise ValueError('CSV 또는 JSON만 지원합니다.')
                o.apply_doc(places,doc)
                ops=[]
                for kind in ('changes','additions','deletions'):
                    for item in doc.get(kind,[]):
                        if item.get('approved') is not True:continue
                        p=item.get('place') if kind=='additions' else next((p for p in places if p['id']==str(item.get('id'))),{})
                        fields=item.get('fields',{})
                        ops.append({'kind':kind,'item':item,'name':p.get('name'),'address':p.get('address'),'diff':{k:[p.get(k),v] for k,v in fields.items()}})
                pending={'rev':rev,'ops':ops};return self.send({'ops':ops,'summary':summary})
            if url.path=='/apply':
                data=json.loads(raw)
                if pending is None:raise ValueError('먼저 변경 사항을 검토하세요.')
                chosen=data.get('selected',[])
                if not isinstance(chosen,list) or len(set(chosen))!=len(chosen) or any(type(i)!=int or i<0 or i>=len(pending['ops']) for i in chosen):raise ValueError('잘못된 선택')
                doc={k:[] for k in ('changes','additions','deletions')}
                for i in chosen:
                    op=pending['ops'][i];doc[op['kind']].append(op['item'])
                result=o.commit(doc,pending['rev'],monthly=data.get('monthly') is True);pending=None;return self.send(result)
            return self.send({'error':'Not found'},status=404)
        except (ValueError,TypeError,KeyError,OSError,RuntimeError,AttributeError) as e:self.send({'error':str(e)},status=400)
def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8767);p.add_argument('--no-browser',action='store_true');a=p.parse_args();server=HTTPServer(('127.0.0.1',a.port),Handler);url=f'http://127.0.0.1:{a.port}/';print('FoodTube 관리자: '+url+' (종료 Ctrl+C)',flush=True)
    if not a.no_browser:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()

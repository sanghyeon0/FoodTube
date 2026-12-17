from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]
def render(template,places,status,metadata,guides=None):
    def safe(v):return json.dumps(v,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return template.replace('__DATA__',safe(places)).replace('__UPDATE_STATUS__',safe(status)).replace('__METADATA__',safe(metadata))
def main():
    def read(n):return json.loads((r/'assets'/n).read_text(encoding='utf-8-sig'))
    (r/'preview.html').write_text(render((r/'tools/preview_template.html').read_text(encoding='utf-8'),read('places.json'),read('update_status.json'),read('video_metadata.json')),encoding='utf-8')
if __name__=='__main__':main()

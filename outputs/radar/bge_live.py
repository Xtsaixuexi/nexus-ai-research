"""Manual loopback-only UI. Read-only, except for caching the public models and candidate embeddings."""
import argparse,sys,json,os,webbrowser,secrets,mimetypes
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.parse import urlsplit,unquote,quote
ROOT=Path(__file__).resolve().parent.parent
def default_cache():
    src=ROOT.parent/'work'/'b9'
    return Path(os.environ['BGE_CACHE']) if os.environ.get('BGE_CACHE') else src if (src/'deps'/'onnxruntime').is_dir() else ROOT/'bge-cache'
def serve(cache,show,front=False):
    if (cache/'deps').is_dir():sys.path.insert(0,str(cache/'deps'))
    try:import financebench as f
    except ImportError as err:raise SystemExit('缺少依赖。请按 BGE检索说明.md 安装。 '+str(err))
    models={};nonce=secrets.token_urlsafe(20)
    # Restrict local files to the released report and its explicit links.
    front_page='AI前沿总览.html'
    static=['BGE全量检索.html','BGE年度评测.csv','BGE逐题结果.csv','BGE检索说明.md','radar/bge_scores.json',front_page]
    lang_for={**f.LANG,'front':'zh','latest':'zh'}
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def send(self,code,raw,typ):
            self.send_response(code);self.send_header('Content-Type',typ)
            self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY')
            self.send_header('Referrer-Policy','no-referrer');self.end_headers();self.wfile.write(raw)
        def json(self,code,data):
            self.send(code,json.dumps(data,ensure_ascii=False).encode('utf8'),'application/json; charset=utf-8')
        def guard(self):
            return self.headers.get('Host')==host and self.path.startswith('/'+nonce+'/')
        def do_GET(self):
            if not self.guard():return self.send_error(404)
            rel=unquote(urlsplit(self.path).path[len(nonce)+2:]) or static[0]
            if rel not in static or not (ROOT/rel).is_file():return self.send_error(404)
            raw=(ROOT/rel).read_bytes()
            typ={'.html':'text/html','.csv':'text/csv','.json':'application/json'}.get(Path(rel).suffix,'text/plain')
            self.send(200,raw,typ+'; charset=utf-8')
        def do_POST(self):
            if not self.guard() or self.path!='/'+nonce+'/ask' or self.headers.get('Origin')!='http://'+host:return self.send_error(403)
            try:
                count=int(self.headers.get('Content-Length','0'))
                if not (0<count<=5000) or self.headers.get_content_type()!='application/json':raise ValueError('无效的输入格式')
                data=json.loads(self.rfile.read(count))
                if not isinstance(data,dict) or not isinstance(data.get('query'),str) or not isinstance(data.get('pool'),str):
                    raise ValueError('无效的输入格式')
                key=data['pool'];text=data['query'].strip()
                if key not in lang_for or not 0<len(text)<=500:raise ValueError('请选择候选库，问题限 500 字。')
                lang=lang_for[key]
                if lang not in models:models[lang]=f.Encoder(lang,cache,6)
                if key in ('front','latest'):
                    import front_bge
                    search=front_bge.search_latest if key=='latest' else front_bge.search
                    rows=search(text,cache,models[lang])
                else:
                    rows=f.run(key,models[lang],cache,text)
                if key=='video':
                    extras={v['id']:v for v in f.source.videos()[0]}
                    for x in rows:x.update(extras[x['id']])
                self.json(200,dict(rows=rows))
            except (BrokenPipeError,ConnectionResetError):return
            except Exception as err:self.json(400,dict(error=str(err)[:200]))
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        host='127.0.0.1:'+str(server.server_port)
        url='http://'+host+'/'+nonce+'/'+(quote(front_page)+'#search' if front else '#live')
        print(url,flush=True)
        print('本机 BGE 检索已启动。按 Ctrl+C 或关闭窗口停止。',flush=True)
        if show:webbrowser.open(url)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--cache',type=Path,default=default_cache())
    ap.add_argument('--no-browser',action='store_true')
    ap.add_argument('--front',action='store_true',help='打开跨库检索页')
    args=ap.parse_args();serve(args.cache,not args.no_browser,args.front)

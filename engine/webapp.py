"""Loopback-only editor. The render worker owns the D3D9 device throughout."""
from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import io,json,struct,threading,secrets,time,webbrowser
from .raster import Renderer,BASE
from .scene import normalized,layer,SceneError
from .bench import diagnostics, geometry, presets
from .localize import LITERALS, readable
from . import pawn

def json_bytes(data):return json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf-8')
def bundle(info,image):
    b=io.BytesIO()
    image.save(b,'PNG',compress_level=1)
    raw=json_bytes(dict(info=info,sizes=[b.tell()]))
    return struct.pack('<I',len(raw))+raw+b.getvalue()

class App:
    def __init__(self,a):
        self.worker=ThreadPoolExecutor(1)
        self.r=self.worker.submit(Renderer,a.game,font_txd=a.font_txd,font_dat=a.font_dat,model_mips=a.model_mips).result()
        self.encoding=a.encoding or 'sanltd'
        self.ticket=secrets.token_urlsafe(24)
        self.scenes=[dict(id=k,scene=dict(s,encoding=self.encoding)) for k,s in presets()]
        self.expires=None if a.no_browser else time.monotonic()+120
        self.stop=threading.Event()
        self.active=0
        self.page=(BASE/'ui/index.html').read_text('utf-8').replace('@TOKEN@',self.ticket).encode('utf-8')
    def execute(self,route,data):
        r=self.r
        if route=='init':
            return dict(scenes=self.scenes,defaults=layer({}),gpu=r.gpu.name,fonts=r.fonts,defaultEncoding=self.encoding,
                        sprites=r.gpu.library.catalog(),path=str(r.game),keys=r.cpu.bindings)
        if route=='parse':
            if 'source' in data:
                scene,notes=pawn.loads(data['source'],player_id=data.get('playerId',0),mode=data.get('pawnMode','layout'),hover_target=data.get('hoverTarget'))
                scene['encoding']=data.get('encoding',self.encoding)
                return dict(scene=normalized(scene),notes=notes)
            scene=data['scene']
            if isinstance(scene,dict) and 'encoding' not in scene:scene=dict(scene,encoding=self.encoding)
            return dict(scene=normalized(scene),notes=[])
        if route not in ('pawn','trace','render'):raise SceneError('Нет такого действия')
        s=normalized(data['scene'])
        if route == 'pawn':
            scope = None if data.get('scope') == 'mixed' else bool(data.get('player'))
            return dict(code=pawn.dumps(s, player=scope, api=data.get('api', 'openmp')))
        if route=='trace':
            _,info=r.render(s)
            return dict(near=info['near'],layers=info['layers'],batches=geometry(r.batches))
        image,info=r.render(s,bool(data.get('transparent')))
        for row in info['layers']:
            text=s['layers'][row['id']]['text']
            if LITERALS.search(text):
                row['readable']=readable(text,s['encoding'])
        return bundle(diagnostics(s,info),image)
    def close(self):
        try:self.worker.submit(self.r.close).result()
        finally:self.worker.shutdown()

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def setup(self):
        super().setup()
        self.connection.settimeout(45)
    def reply(self,data,typ='application/json',code=200):
        if not isinstance(data,bytes):data=json_bytes(data)
        try:
            self.send_response(code)
            self.send_header('Content-Type',typ)
            self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' blob: data:; connect-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers();self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError,TimeoutError):pass
    def do_GET(self):
        if self.headers.get('Host')!=self.server.addr:return self.reply({},code=403)
        if self.path=='/':return self.reply(self.server.app.page,'text/html; charset=utf-8')
        if self.path in ('/lab.js','/lab.css','/mark.svg'):
            mime={'js':'text/javascript; charset=utf-8','css':'text/css; charset=utf-8','svg':'image/svg+xml'}[self.path.split('.')[-1]]
            return self.reply((BASE/'ui'/self.path[1:]).read_bytes(),mime)
        return self.reply({},code=404)
    def do_POST(self):
        app=self.server.app
        if self.headers.get('Host')!=self.server.addr or self.headers.get('X-TextDraw')!=app.ticket or self.headers.get('Origin',self.server.url)!=self.server.url:
            return self.reply({},code=403)
        if not self.path.startswith('/api/'):return self.reply({},code=404)
        op=self.path[5:]
        if app.expires is not None:app.expires=time.monotonic()+180
        if op=='ping':return self.reply({'ok':True})
        if op=='quit':
            self.reply({'ok':True});app.stop.set();return
        app.active+=1
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<=n<=8*1024*1024:raise SceneError('Слишком большой запрос')
            data=json.loads(self.rfile.read(n) or b'{}')
            out=app.worker.submit(app.execute,op,data).result()
            self.reply(out,'application/octet-stream' if isinstance(out,bytes) else 'application/json')
        except Exception as e:
            self.reply(dict(error=str(e)),code=422)
        finally:app.active-=1

def serve(a):
    app=App(a)
    try:
        try:server=ThreadingHTTPServer(('127.0.0.1',a.port or 41937),Handler)
        except OSError:
            if a.port:raise
            server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        with server:
            server.addr='127.0.0.1:'+str(server.server_port)
            server.url='http://'+server.addr
            server.app=app
            server.timeout=.5
            print('TextDraw Lab',server.url,flush=True)
            if not a.no_browser:webbrowser.open(server.url)
            while not app.stop.is_set():
                server.handle_request()
                if not app.active and app.expires is not None and time.monotonic()>app.expires:break
    except KeyboardInterrupt:pass
    finally:app.close()

#!/usr/bin/env python3
"""VATNet Sentinel, local development lab. Market conduct: not assessed.
Layout is algorithmic, not geographic. No external reporting.
"""
import argparse
import json
from http.cookies import SimpleCookie
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import secrets,shutil
from src.vatnet.city.desk import Pool
from src.vatnet.city.ingest import manifest
import sys
from threading import Timer
import webbrowser
from src.vatnet.core import ROOT,require,Guard,canonical
VERSION='3.0.0'
from src.vatnet.persistence.repository import Sessions
from src.vatnet.evidence.retrieval import catalog

ASSETS={'/':('city/index.html','text/html'),'/classic':('index.html','text/html'),'/city.js':('city/city.js','text/javascript'),'/city.css':('city/city.css','text/css'),'/preview.json':('city/preview.json','application/json'),'/ui.css':('ui.css','text/css'),'/ui.js':('ui.js','text/javascript'),
        '/graph.js':('graph.js','text/javascript'),'/mark.svg':('mark.svg','image/svg+xml')}
def unique(pairs):
    out=dict(pairs)
    require(len(out)==len(pairs),"Duplicate request property.")
    return out

class Server(ThreadingHTTPServer):
    allow_reuse_address=False
    def __init__(self,port):
        self.sessions=Sessions();self.pool=Pool()
        super().__init__(('127.0.0.1',port),Handler)
        self.host='127.0.0.1:'+str(self.server_port)
        self.url='http://'+self.host
    def server_close(self):
        if hasattr(self,'pool'):self.pool.close()
        super().server_close()

class Handler(BaseHTTPRequestHandler):
    server_version='Sentinel'
    sys_version=''
    def log_message(self,*args): pass
    def setup(self):
        super().setup()
        self.connection.settimeout(10)
    def reply(self,data,mime='application/json',status=200,cookie=None,filename=None):
        if not isinstance(data,bytes): data=canonical(data)
        self.send_response(status)
        self.send_header("Content-Type",mime+("; charset=utf-8" if mime.startswith('text/') else ''))
        self.send_header("Content-Length",str(len(data)))
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; connect-src 'self'; img-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Cache-Control","no-store")
        if cookie:self.send_header('Set-Cookie',f'vns={cookie}; Path=/; HttpOnly; SameSite=Strict')
        if filename:self.send_header('Content-Disposition',f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(data)
    def download_city(self,desk,rev):
        with desk.lock:
            desk.token(rev)
            require(desk.win and desk.case.eligible() and desk.case.packet,"No current review packet.")
            desk.case.package(desk.win,desk.packet,desk.progress)
            filename=f"VATNet_{desk.win.id[:8]}_{desk.win.selected}_{desk.case.key}_v{len(desk.case.history)}.zip"
            with desk.packet.open("rb") as stream:
                self.send_response(200)
                self.send_header('Content-Type','application/zip')
                self.send_header('Content-Length',str(desk.packet.stat().st_size))
                self.send_header('Cache-Control','no-store')
                self.send_header('Content-Disposition',f'attachment; filename="{filename}"')
                self.end_headers();shutil.copyfileobj(stream,self.wfile,1024**2)
    def route(self):
        require(self.headers.get('Host')==self.server.host,"Open the exact local URL printed at launch.")
        if self.command=='GET' and self.path in ASSETS:
            name,mime=ASSETS[self.path]
            return self.reply((ROOT/'web'/name).read_bytes(),mime)
        if self.path=='/health' and self.command=='GET':
            return self.reply(dict(version=VERSION,status="ready"))
        if self.command=='GET' and self.path in ('/examples/invoices.csv','/examples/companies.csv','/examples/alternate_headers.csv'):
            name=self.path.rsplit('/',1)[1]
            return self.reply((ROOT/'data/examples'/name).read_bytes(),'text/csv',filename=name)
        if self.command=='GET' and self.path in ('/walkthrough/invoices.csv','/walkthrough/companies.csv'):
            name=self.path.rsplit('/',1)[1]
            return self.reply((ROOT/'data/walkthrough'/name).read_bytes(),'text/csv',filename='guided_'+name)
        jar=SimpleCookie(self.headers.get("Cookie",""))
        sid=jar['vns'].value if 'vns' in jar else None
        if self.command=='GET':
            if self.path=='/city/bootstrap':
                sid,ctl,key=self.server.sessions.open(sid,True)
                return self.reply(dict(csrf=key,manifest=manifest(),limits=getattr(self.server,'limits',None),**self.server.pool.get(sid).state()),cookie=sid)
            if self.path!='/api/view': return self.reply({'error':'Page unavailable.'},status=404)
            sid,ctl,key=self.server.sessions.open(sid,True)
            with ctl.lock:
                return self.reply(dict(**ctl.view(),csrf=key,catalog=catalog()),cookie=sid)
        require(self.headers.get("Origin")==self.server.url and self.headers.get_content_type() in ("application/json","application/octet-stream")
                and not self.headers.get("Transfer-Encoding"),"The local session check failed.")
        sid,ctl,key=self.server.sessions.open(sid)
        require(secrets.compare_digest(self.headers.get('X-Sentinel',''),key),"Refresh to reconnect.")
        length=int(self.headers.get('Content-Length','0'))
        if self.path in ('/city/upload/invoices','/city/upload/companies'):
            require(self.headers.get_content_type()=='application/octet-stream' and self.headers.get('X-Deidentified')=='yes','Use de-identified records only.')
            self.connection.settimeout(180)
            return self.reply(self.server.pool.get(sid).upload(self.headers.get('X-Revision'),self.path.rsplit('/',1)[1],self.rfile,length))
        require(self.headers.get_content_type()=="application/json" and 0<length<=27000,"Invalid request size.")
        data=json.loads(self.rfile.read(length),object_pairs_hook=unique)
        require(isinstance(data,dict),"Expected a structured request.")
        if self.path=='/city/action':
            require(set(data)=={'action','payload','revision'} and isinstance(data['payload'],dict))
            d=self.server.pool.get(sid)
            if data['action']=='download':return self.download_city(d,data['revision'])
            return self.reply(d.request(data['action'],data['payload'],data['revision']))
        if self.path=='/api/download':
            require(set(data)=={'revision'})
            filename,blob=ctl.download(data['revision'])
            return self.reply(blob,'application/zip',filename=filename)
        require(self.path=='/api/action' and set(data)=={'revision','action','payload'},"Unknown endpoint.")
        with ctl.lock:return self.reply(ctl.dispatch(**data))
    def do_GET(self):
        try:self.route()
        except (BrokenPipeError,ConnectionResetError):pass
        except Guard as e:self.reply(dict(error=str(e)),status=409)
        except (ValueError,TypeError,KeyError,RecursionError):self.reply(dict(error="Invalid input. Check the request and try again."),status=400)
        except Exception:self.reply(dict(error="Local processing failed. Check file integrity and start a new analysis."),status=500)
    do_POST=do_GET

def main():
    cli=argparse.ArgumentParser(description='VATNet Sentinel — local invoice network review')
    cli.add_argument('--port',type=int,default=8765)
    cli.add_argument('--no-browser',action='store_true')
    args=cli.parse_args()
    if sys.version_info<(3,10):cli.error("Use Python 3.10 or later.")
    if not 0<=args.port<=65535:cli.error("Choose port 0–65535.")
    try: server=Server(args.port)
    except OSError: cli.error("Local port unavailable. Use python app.py --port 0 to choose a free port.")
    with server:
        print(f'VATNet Sentinel   {VERSION}\nOpen {server.url}/\nKeep this window open. Press Ctrl+C to stop.',flush=True)
        if not args.no_browser:Timer(.55,webbrowser.open,args=(server.url+'/',)).start()
        try:server.serve_forever()
        except KeyboardInterrupt:print('Local review session ended.')
if __name__=='__main__':main()

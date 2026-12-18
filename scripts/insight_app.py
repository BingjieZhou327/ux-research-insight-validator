"""Local-only browser editor with explicit, opt-in synthetic model requests."""
import argparse
import hmac
import os
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from scripts import insight as core

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def send(self, status, body, kind='application/json'):
        if kind=='application/json':
            body=core.pair.encode(body)
        raw=body.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; img-src data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(raw)

    def host_ok(self):
        return self.headers.get('Host') == self.server.address

    def do_GET(self):
        if not self.host_ok():
            return self.send(403,{})
        if self.path=='/':
            return self.send(200,core.html(self.server.demo,self.server.token),'text/html')
        if self.path=='/inputs':
            try:
                return self.send(200,core.benchmark())
            except core.ERRORS:
                return self.send(400,{'error':'Frozen input check failed.'})
        return self.send(404,{})

    def do_POST(self):
        if (not self.host_ok() or self.headers.get('Origin')!='http://'+self.server.address
                or not hmac.compare_digest(self.headers.get('X-Review-Token','').encode(),self.server.token.encode())
                or self.headers.get_content_type()!='application/json' or self.path not in ('/analyze','/import')):
            return self.send(403,{'error':'Reopen the original local address.'})
        if not self.server.lock.acquire(blocking=False):
            return self.send(409,{'error':'Another run is active.'})
        cmd='python3 start.py | browser'
        log={}
        try:
            try:
                size=int(self.headers.get('Content-Length','-1'))
                core.require(0<size<=core.MAX_BYTES,'Use a synthetic file below 750 KB.')
                msg=core.parse(self.rfile.read(size))
                if self.path=='/import':
                    return self.send(200,core.clean(msg))
                core.exact(msg,('data','mode','consent'))
                core.require(msg['mode'] in ('offline','saved') or (msg['mode']=='live' and msg['consent'] is True),
                             'Confirm use of Claude Code for this synthetic batch.')
                cmd+=' | '+msg['mode']
                audit=core.analyze(msg['data'],msg['mode'],log)
                path=core.save(audit,cmd,[f"{audit['mode']} | synthetic | {audit['checked']}/{audit['expected']} links checked"],
                               local=True,render=True)
                return self.send(200,{'audit':audit,'folder':str(path.relative_to(core.ROOT).parent)})
            except core.ERRORS as e:
                try:
                    reason=core.halt(e,cmd,True,log)
                except core.ERRORS:
                    reason='Cannot write an audit here. Check permissions.'
                return self.send(400,{'error':reason})
        finally:
            self.server.lock.release()


def server(demo):
    srv=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    srv.address='127.0.0.1:'+str(srv.server_port)
    srv.token=secrets.token_hex(24)
    srv.lock=threading.Lock()
    srv.demo=demo
    return srv


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--no-open',action='store_true')
    a=p.parse_args()
    os.environ['PATH']=str(Path.home()/'.local/bin')+os.pathsep+os.environ.get('PATH','')
    cmd='python3 start.py'+(' --no-open' if a.no_open else '')
    try:
        demo=core.read(core.EXAMPLE)
    except core.ERRORS as e:
        core.halt(e,cmd,True)
        return 1
    try:
        audit,_=core.execute(demo,'offline',cmd,True)
    except core.Stop:
        return 1
    with server(audit) as srv:
        url='http://'+srv.address+'/'
        print('Open '+url+'   |   Stop with Control-C',flush=True)
        if not a.no_open:
            webbrowser.open(url)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            print('Review server stopped.')
    return 0

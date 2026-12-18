"""Local-only browser editor with explicit, opt-in synthetic model requests."""
import argparse
import hmac
import os
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from scripts import insight as core, study_import, study_files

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
        if self.path=='/pilot':
            try:
                return self.send(200,core.read(core.EXAMPLE))
            except core.ERRORS:
                return self.send(400,{'error':'Could not open the synthetic pilot.'})
        if self.path=='/inputs':
            try:
                return self.send(200,core.benchmark())
            except core.ERRORS:
                return self.send(400,{'error':'Frozen input check failed.'})
        return self.send(404,{})

    def do_POST(self):
        if (not self.host_ok() or self.headers.get('Origin')!='http://'+self.server.address
                or not hmac.compare_digest(self.headers.get('X-Review-Token','').encode(),self.server.token.encode())
                or self.headers.get_content_type()!='application/json' or self.path not in ('/analyze','/import','/prepare','/read','/resume')):
            return self.send(403,{'error':'Reopen the original local address.'})
        if not self.server.lock.acquire(blocking=False):
            return self.send(409,{'error':'Another run is active.'})
        cmd='python3 start.py | browser'
        log={}
        record_failure=False
        try:
            try:
                size=int(self.headers.get('Content-Length','-1'))
                cap={'/read':8_400_000,'/prepare':2_000_000,'/resume':32_000_000}.get(self.path,core.MAX_BYTES)
                core.require(0<size<=cap,'Request exceeds this step’s size limit. Use smaller files or fewer findings.')
                msg=core.parse(self.rfile.read(size))
                if self.path=='/read':
                    return self.send(200,study_files.decode(msg))
                if self.path=='/prepare':
                    return self.send(200,study_import.prepare(msg,log))
                if self.path=='/resume':
                    core.verify(msg,resume=True)
                    return self.send(200,{'verified':True})
                if self.path=='/import':
                    return self.send(200,core.clean(msg))
                core.exact(msg,('data','mode','consent'))
                record_failure = msg['data'].get('data_type')=='synthetic'
                core.require(msg['mode'] in ('offline','saved') or (msg['mode']=='live' and msg['consent'] is True),
                             'Confirm use of Claude Code for this synthetic batch.')
                cmd+=' | '+msg['mode']
                audit=core.analyze(msg['data'],msg['mode'],log)
                if audit['study']['data_type']=='deidentified':
                    audit.update(time_utc=core.datetime.now(core.timezone.utc).isoformat(),command=cmd,
                                 audit_file='local-study-'+audit['study_sha256'][:10]+'.json',sha256=core.files())
                    return self.send(200,{'audit':audit,'folder':None})
                path=core.save(audit,cmd,[f"{audit['mode']} | synthetic | {audit['checked']}/{audit['expected']} links checked"],
                               local=True,render=True)
                return self.send(200,{'audit':audit,'folder':str(path.relative_to(core.ROOT).parent)})
            except core.ERRORS as e:
                try:
                    reason=core.halt(e,cmd,True,log) if record_failure else (
                        str(e) if isinstance(e,core.Stop) else 'Could not read this input. Check the file and format.')
                except core.ERRORS:
                    reason='Cannot write an audit here. Check permissions.'
                return self.send(400,{'error':reason})
        finally:
            self.server.lock.release()


def server(demo=None):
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
    with server() as srv:
        url='http://'+srv.address+'/'
        print('Open '+url+'   |   Stop with Control-C',flush=True)
        if not a.no_open:
            webbrowser.open(url)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            print('Review server stopped.')
    return 0

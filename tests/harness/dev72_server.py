import json,sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
LOG='/tmp/pw/out/httplog.jsonl'
class H(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def cors(self):
        o=self.headers.get('Origin')
        self.send_header('Access-Control-Allow-Origin','*');self.send_header('Access-Control-Allow-Headers','*');self.send_header('Access-Control-Allow-Methods','GET,POST,PUT,PATCH,DELETE,HEAD,OPTIONS')
        self.send_header('Access-Control-Allow-Private-Network','true');self.send_header('Access-Control-Expose-Headers','X-Server,X-Echo');self.send_header('Access-Control-Max-Age','0')
    def reply(self,code,body,ctype='text/plain; charset=utf-8',cors=True,head=False):
        self.send_response(code);self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(len(body)));self.send_header('X-Server','Test');self.send_header('X-Echo',self.command)
        if cors:self.cors()
        self.end_headers()
        if not head:self.wfile.write(body)
    def do_OPTIONS(self):
        if self.path.startswith('/nocors'):
            self.send_response(200);self.send_header('Content-Length','0');self.end_headers();return
        self.send_response(204);self.cors();self.send_header('Content-Length','0');self.end_headers()
    def handle_any(self):
        n=int(self.headers.get('Content-Length') or 0);body=self.rfile.read(n) if n else b''
        if self.command!='OPTIONS' or True:
            rec={'method':self.command,'path':self.path,'x-test':self.headers.get('X-Test'),'content-type':self.headers.get('Content-Type'),'body':body.decode('utf-8','replace')}
            open(LOG,'a').write(json.dumps(rec)+'\n')
        p=self.path
        if p.startswith('/nocors'):return self.reply(200,b'secret',cors=False)
        if p.startswith('/status/'):
            c=int(p.split('/')[2].split('?')[0]);return self.reply(c,b'status '+str(c).encode(),head=self.command=='HEAD')
        if p.startswith('/big'):return self.reply(200,b'a'*300000)
        if p.startswith('/json'):return self.reply(200,b'{"b":[1,2],"a":{"c":null},"s":"x\xc3\xa9"}','application/json')
        out=json.dumps({'method':self.command,'path':p,'x-test':self.headers.get('X-Test'),'content-type':self.headers.get('Content-Type'),'body':body.decode('utf-8','replace')}).encode()
        return self.reply(200,out,'application/json',head=self.command=='HEAD')
    do_GET=do_POST=do_PUT=do_PATCH=do_DELETE=do_HEAD=handle_any
    def log_message(self,*a):pass
import ssl
port=int(sys.argv[1]) if len(sys.argv)>1 else 8099
srv=ThreadingHTTPServer(('127.0.0.1',port),H)
if len(sys.argv)>2:
    c=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);c.load_cert_chain(sys.argv[2],sys.argv[3]);srv.socket=c.wrap_socket(srv.socket,server_side=True)
srv.serve_forever()

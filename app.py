import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from engine import Explorer

ROOT=Path(__file__).resolve().parent

class Handler(BaseHTTPRequestHandler):
    explorer=None
    base_bytes=b""
    def send(self,status,payload,kind="application/json; charset=utf-8"):
        if not isinstance(payload,bytes): payload=json.dumps(payload,ensure_ascii=False,separators=(",",":")).encode()
        self.send_response(status)
        self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(payload)))
        self.end_headers(); self.wfile.write(payload)
    def do_GET(self):
        path=urlparse(self.path).path
        files={"/":("index.html","text/html; charset=utf-8"),"/app.js":("app.js","text/javascript; charset=utf-8"),"/style.css":("style.css","text/css; charset=utf-8")}
        if path=="/api/base": self.send(200,self.base_bytes)
        elif path in files:
            name,kind=files[path];self.send(200,(ROOT/name).read_bytes(),kind)
        else: self.send(404,{"error":"Not found"})
    def do_POST(self):
        if urlparse(self.path).path!="/api/scenario": self.send(404,{"error":"Not found"});return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=4096: raise ValueError("Invalid request size.")
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict): raise ValueError("Expected an object.")
            self.send(200,self.explorer.scenario(data))
        except (ValueError,TypeError,KeyError) as e:
            self.send(400,{"error":str(e)})

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=8765)
    args=parser.parse_args()
    Handler.explorer=Explorer()
    Handler.base_bytes=json.dumps(Handler.explorer.base(),ensure_ascii=False,separators=(",",":")).encode()
    print(f"Open http://127.0.0.1:{args.port}",flush=True)
    ThreadingHTTPServer(("127.0.0.1",args.port),Handler).serve_forever()

if __name__=="__main__": main()

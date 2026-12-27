import json,mimetypes,sys
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
from .generate import ROOT,generate,export_project
from .validate import ConfigError,validate

UI=ROOT/"builder"/"ui"; PRESETS=ROOT/"presets"
class App(BaseHTTPRequestHandler):
    def send(self,code,data,kind="application/json"):
        raw=data if isinstance(data,bytes) else (json.dumps(data).encode() if kind=="application/json" else data.encode())
        self.send_response(code);self.send_header("content-type",kind);self.send_header("content-length",str(len(raw)));self.send_header("x-content-type-options","nosniff");self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/api/presets": return self.send(200,[p.stem for p in sorted(PRESETS.glob("*.json"))])
        if path.startswith("/api/presets/"):
            name=path.rsplit("/",1)[-1]
            if not name.replace("-","").isalnum(): return self.send(400,{"error":"invalid preset"})
            p=PRESETS/(name+".json");return self.send(200,json.loads(p.read_text())) if p.exists() else self.send(404,{"error":"not found"})
        rel="index.html" if path=="/" else path.lstrip("/");p=(UI/rel).resolve()
        if UI.resolve() not in p.parents or not p.is_file(): return self.send(404,{"error":"not found"})
        self.send(200,p.read_bytes(),mimetypes.guess_type(p.name)[0] or "application/octet-stream")
    def do_POST(self):
        try:
            size=int(self.headers.get("content-length",0))
            if size>100000: raise ConfigError("request too large")
            cfg=validate(json.loads(self.rfile.read(size))); dry=self.path=="/api/preview"
            if dry: return self.send(200,{"valid":True,"modules":cfg["modules"],"files":["project.json","frontend/index.html","frontend/style.css","frontend/script.js","backend/*","infrastructure/*","local_demo.py","MANIFEST.json"]})
            if self.path=="/api/generate":
                dest=generate(cfg,overwrite=False);return self.send(201,{"path":str(dest),"zip":str(export_project(dest))})
            return self.send(404,{"error":"not found"})
        except (ValueError,json.JSONDecodeError) as e: return self.send(400,{"error":str(e)})
        except FileExistsError as e: return self.send(409,{"error":str(e)})
def main():
    host="127.0.0.1";port=8765;print(f"Builder: http://{host}:{port}");ThreadingHTTPServer((host,port),App).serve_forever()
if __name__=="__main__": main()

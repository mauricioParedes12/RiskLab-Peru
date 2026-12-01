"""Servidor local de RiskLab. Ejecutar python main.py."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import argparse, json, webbrowser
from risklab.model import analyze
from risklab.data import fetch_bcrp, ROOT

class Handler(BaseHTTPRequestHandler):
    def send_content(self, body, mime, status=200):
        if isinstance(body,str): body=body.encode('utf-8')
        self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body))); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(body)
    def send_json(self,obj,status=200): self.send_content(json.dumps(obj,ensure_ascii=False,allow_nan=False),'application/json; charset=utf-8',status)
    def do_GET(self):
        files={'/':('web/index.html','text/html'),'/style.css':('web/style.css','text/css'),'/app.js':('web/app.js','text/javascript'),'/api/demo':('data/demo_sintetico.csv','text/csv')}
        if self.path not in files: return self.send_json({'error':'Ruta no encontrada'},404)
        path,mime=files[self.path]; self.send_content((ROOT/path).read_bytes(),mime+'; charset=utf-8')
    def do_POST(self):
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=2_000_000: raise ValueError('Solicitud vacía o demasiado grande (máximo 2 MB).')
            data=json.loads(self.rfile.read(size))
            if self.path=='/api/analyze':
                args={k:data[k] for k in ('amount','budget','order','n','stress','scenario') if k in data}
                self.send_json(analyze(data['csv'],**args))
            elif self.path=='/api/bcrp': self.send_json({'csv':fetch_bcrp(data['start'],data['end'])})
            else: self.send_json({'error':'Ruta no encontrada'},404)
        except (ValueError,TypeError,KeyError,OverflowError) as e: self.send_json({'error':str(e)},400)
        except Exception as e: self.send_json({'error':'No se pudo completar la operación: '+str(e)},502)

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8765); parser.add_argument('--no-browser',action='store_true'); args=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler); url=f'http://127.0.0.1:{args.port}'
    print('RiskLab Perú:',url,'| Ctrl+C para cerrar.',flush=True)
    if not args.no_browser: webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
if __name__=='__main__': main()

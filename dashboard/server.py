"""Read-only, local dashboard. No remote execution API."""
import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'toolhub'))
from history import read_data

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/api/data':
            try:
                data = read_data(ROOT / 'state')
                data['platform_docs'] = [{'name': p.name, 'body': p.read_text()} for p in sorted((ROOT/'docs').glob('*.md'))]
                self.respond(200, 'application/json', json.dumps(data).encode())
            except (OSError, ValueError, __import__('sqlite3').Error):
                self.respond(503, 'application/json', b'{"error":"Evidence store unavailable"}')
        elif path in ('/', '/index.html', '/app.js', '/style.css', '/demo.json'):
            file = ROOT/'dashboard'/('index.html' if path=='/' else path[1:])
            mime = {'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json'}[file.suffix]
            self.respond(200,mime,file.read_bytes())
        else:
            self.respond(404,'text/plain',b'Not found')
    def respond(self, status, mime, body):
        self.send_response(status); self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'")
        self.end_headers(); self.wfile.write(body)

if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('--host',default='127.0.0.1'); p.add_argument('--port',type=int,default=8080); a=p.parse_args()
    ThreadingHTTPServer((a.host,a.port),Handler).serve_forever()

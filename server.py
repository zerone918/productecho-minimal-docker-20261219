import os, json, socket, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime, timezone

def geo():
    try:
        with urllib.request.urlopen('https://ipapi.co/json/', timeout=3) as r:
            d = json.loads(r.read().decode())
        return {k: d.get(k) for k in ('ip','city','region','country_name','country_code','timezone','org')}
    except Exception as e:
        return {'error': str(e)}

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        g = geo()
        body = json.dumps({
            'ok': True,
            'service': 'productecho-minimal-docker',
            'time_utc': datetime.now(timezone.utc).isoformat(),
            'time_local': datetime.now().astimezone().isoformat(),
            'tz_env': os.environ.get('TZ'),
            'hostname': socket.gethostname(),
            'port': int(os.environ.get('PORT', '8080')),
            'region_env': os.environ.get('REGION') or os.environ.get('FLY_REGION') or os.environ.get('AWS_REGION'),
            'geo': g,
            'region': g.get('region'),
            'city': g.get('city'),
            'country': g.get('country_name'),
        }, ensure_ascii=False, indent=2).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8080'))
    print(f'listening on 0.0.0.0:{port}', flush=True)
    HTTPServer(('0.0.0.0', port), H).serve_forever()

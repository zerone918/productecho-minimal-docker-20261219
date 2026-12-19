import os, json, socket, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime, timezone

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'productecho-minimal/1.0'})
    with urllib.request.urlopen(req, timeout=4) as r:
        return json.loads(r.read().decode())

def geo():
    errors = []
    try:
        d = fetch('http://ip-api.com/json/?fields=status,country,countryCode,regionName,city,timezone,query,org')
        if d.get('status') == 'success':
            return {'ip': d.get('query'), 'city': d.get('city'), 'region': d.get('regionName'), 'country_name': d.get('country'), 'country_code': d.get('countryCode'), 'timezone': d.get('timezone'), 'org': d.get('org'), 'source': 'ip-api.com'}
        errors.append(str(d))
    except Exception as e:
        errors.append('ip-api: ' + str(e))
    try:
        d = fetch('https://ipwho.is/')
        if d.get('success'):
            return {'ip': d.get('ip'), 'city': d.get('city'), 'region': d.get('region'), 'country_name': d.get('country'), 'country_code': d.get('country_code'), 'timezone': (d.get('timezone') or {}).get('id'), 'org': (d.get('connection') or {}).get('org'), 'source': 'ipwho.is'}
        errors.append(str(d))
    except Exception as e:
        errors.append('ipwho: ' + str(e))
    return {'error': '; '.join(errors)}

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

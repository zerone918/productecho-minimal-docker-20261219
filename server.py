import json, os, subprocess
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

def tailscale_status():
    try:
        out = subprocess.run(
            ["tailscale", "--socket=/tmp/tailscaled.sock", "status", "--json"],
            capture_output=True, text=True, timeout=5,
        )
        data = json.loads(out.stdout) if out.stdout.strip() else {}
        self_node = data.get("Self") or {}
        return {
            "backend_state": data.get("BackendState"),
            "hostname": self_node.get("HostName"),
            "online": self_node.get("Online"),
            "dns_name": self_node.get("DNSName"),
            "tailscale_ips": data.get("TailscaleIPs") or self_node.get("TailscaleIPs"),
            "error": (out.stderr or "").strip() or None,
        }
    except Exception as e:
        return {"backend_state": None, "hostname": None, "online": False, "error": str(e)}

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({
            "ok": True,
            "service": "xiao10-tailscale-test",
            "time_utc": datetime.now(timezone.utc).isoformat(),
            "tailscale": tailscale_status(),
        }, ensure_ascii=False, indent=2).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"listening on 0.0.0.0:{port}", flush=True)
    HTTPServer(("0.0.0.0", port), H).serve_forever()

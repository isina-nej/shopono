"""Exercise the real nginx config with synthetic files and a mock upstream.

Only paths, listen ports and upstream endpoints are substituted. No Frappe/DB.
"""
import http.client
import http.server
import json
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]

class MockBackend(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        data = json.dumps({"site": self.headers.get("X-Frappe-Site-Name"),
                           "host": self.headers.get("Host"),
                           "forwarded_host": self.headers.get("X-Forwarded-Host")}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass

@unittest.skipUnless(shutil.which("nginx"), "nginx unavailable")
class EdgeTests(unittest.TestCase):
    def test_synthetic_tenant_routing(self):
        with tempfile.TemporaryDirectory(prefix="shopono-nginx-") as temp:
            root = Path(temp)
            # Root-launched nginx drops worker privileges; fixture data is synthetic.
            root.chmod(0o755)
            sites = root / "sites"
            (sites / "assets").mkdir(parents=True)
            (sites / "assets/test.js").write_text("asset")
            for name in ("fashion.localhost", "mobile.localhost"):
                d = sites / name
                (d / "public/files").mkdir(parents=True)
                (d / "private/files").mkdir(parents=True)
                (d / ".shopono-ready").touch()
                (d / "public/files/item.txt").write_text(name)
                (d / "public/files/test.svg").write_text("<svg/>")
                (d / "private/files/secret.txt").write_text("synthetic-private")
            (sites / "partial.localhost").mkdir()
            backend = http.server.ThreadingHTTPServer(("127.0.0.1", 0), MockBackend)
            thread = threading.Thread(target=backend.serve_forever, daemon=True)
            thread.start()
            def free_port():
                with socket.socket() as sock:
                    sock.bind(("127.0.0.1", 0))
                    return sock.getsockname()[1]
            front, health = free_port(), free_port()
            while health == front:
                health = free_port()
            config = (ROOT / "nginx.conf").read_text()
            config = config.replace("127.0.0.1:8081", f"127.0.0.1:{health}")
            config = config.replace("listen 8080 default_server", f"listen 127.0.0.1:{front} default_server")
            config = config.replace("/home/frappe/frappe-bench/sites", str(sites))
            for url in ("http://backend:8000", "http://websocket:9000"):
                config = config.replace(url, f"http://127.0.0.1:{backend.server_port}")
            (root / "site.conf").write_text(config)
            (root / "nginx.conf").write_text(
                f"worker_processes 1;\npid {root}/nginx.pid;\nerror_log stderr;\n"
                "events { worker_connections 64; }\nhttp { access_log off;\n" +
                "\n".join(f"{kind}_temp_path {root}/{kind};" for kind in
                          ("client_body", "proxy", "fastcgi", "uwsgi", "scgi")) +
                f"\ninclude {root}/site.conf;\n}}\n")
            proc = subprocess.Popen(["nginx", "-e", "stderr", "-c", str(root / "nginx.conf"),
                                     "-g", "daemon off;"], stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE)
            def request(host, path, headers=None, port=front):
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
                try:
                    conn.request("GET", path, headers={"Host": host, **(headers or {})})
                    res = conn.getresponse()
                    return res.status, dict(res.getheaders()), res.read()
                finally:
                    conn.close()
            try:
                for _ in range(50):
                    if proc.poll() is not None:
                        self.fail("nginx failed to start: " + proc.stderr.read().decode())
                    try:
                        if request("localhost", "/healthz", port=health)[0] == 200:
                            break
                    except OSError:
                        pass
                    time.sleep(0.1)
                else:
                    self.fail("nginx health check did not start")
                self.assertEqual(request("unknown.invalid", "/api", {"X-Frappe-Site-Name": "fashion.localhost"})[0], 404)
                self.assertEqual(request("partial.localhost", "/api")[0], 404)
                self.assertEqual(request("fashion.localhost", "/protected/private/files/secret.txt")[0], 404)
                for name in ("fashion.localhost", "mobile.localhost"):
                    self.assertEqual(request(name, "/files/item.txt")[2], name.encode())
                self.assertEqual(request("fashion.localhost", "/assets/test.js")[2], b"asset")
                self.assertEqual(request("fashion.localhost", "/files/test.svg")[1].get("Content-Disposition"), "attachment")
                host = f"fashion.localhost:{front}"
                code, _, body = request(host, "/api", {"X-Frappe-Site-Name": "mobile.localhost",
                                                        "X-Forwarded-Host": "mobile.localhost"})
                self.assertEqual(code, 200, body)
                self.assertEqual(json.loads(body), {"site": "fashion.localhost", "host": host,
                                                   "forwarded_host": None})
            finally:
                if proc.poll() is None:
                    proc.terminate()
                proc.communicate(timeout=5)
                backend.shutdown()
                backend.server_close()
                thread.join(timeout=5)

if __name__ == "__main__":
    unittest.main()

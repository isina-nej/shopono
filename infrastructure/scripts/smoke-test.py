#!/usr/bin/env python3
"""Read-only local HTTP smoke checks; not an authenticated isolation test."""
import argparse
import http.client
import json
import re

SITE = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+localhost\Z")

def request(port, host, path, extra=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        conn.request("GET", path, headers={"Host": host, **(extra or {})})
        response = conn.getresponse()
        return response.status, response.read()
    finally:
        conn.close()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8089)
    parser.add_argument("sites", nargs="+")
    args = parser.parse_args()
    for site in args.sites:
        if not SITE.fullmatch(site):
            parser.error("Expected local Site hostname")
        status, body = request(args.port, site, "/api/method/ping")
        if status != 200 or json.loads(body).get("message") != "pong":
            raise SystemExit("FAIL: Site ping " + site)
        status, _ = request(args.port, site, "/protected/private/files/nonexistent.txt")
        if status not in (403, 404):
            raise SystemExit("FAIL: public protected route " + site)
        print("PASS: ping and protected route", site)
    status, _ = request(args.port, "not-a-shopono-site.invalid", "/api/method/ping",
                        {"X-Frappe-Site-Name": args.sites[0]})
    if status != 404:
        raise SystemExit("FAIL: unknown host with forged Site header")
    print("PASS: unknown Host rejected despite forged Site header")
    print("NOTE: authenticated isolation, assets, jobs, checkout and backups need integration tests.")

if __name__ == "__main__":
    main()

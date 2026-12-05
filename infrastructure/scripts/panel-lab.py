#!/usr/bin/env python3
"""Opt-in local two-Site panel lab. Never operates on existing merchant/platform stacks."""
import argparse
import getpass
import http.client
from http.cookies import SimpleCookie
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".panel-lab"
PORT = 8094
SITES = ("panel-a.localhost", "panel-b.localhost")
BASE_IMAGE = "shopono/commerce:16.61.0-1"
APPS = {"frappe", "erpnext", "payments", "webshop", "builder", "commerce_merchant"}
spec = importlib.util.spec_from_file_location("platform_dev", ROOT / "scripts/platform-dev.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)

def require(condition):
    if not condition:
        raise RuntimeError("Panel lab guard refused operation")

def identity(project):
    require(re.fullmatch(r"shopono-panel-lab-[0-9a-f]{12}", project) is not None)
    image = "shopono/panel-lab:" + project.rsplit("-", 1)[-1]
    return {"COMPOSE_PROJECT_NAME": project, "FRAPPE_IMAGE": image, "SITE_NAME": SITES[0],
            "HTTP_PORT": str(PORT), "MARIADB_IMAGE": "mariadb:11.8",
            "REDIS_IMAGE": "redis:7-alpine", "GUNICORN_WORKERS": "2", "GUNICORN_THREADS": "4"}

def prepare(root=ROOT, work=WORK):
    require(not work.exists() and not work.is_symlink())
    env = identity("shopono-panel-lab-" + secrets.token_hex(6))
    with tempfile.TemporaryDirectory(prefix=".panel-lab-prepare-", dir=root) as tmp:
        dest = Path(tmp) / "workspace"
        dest.mkdir(mode=0o700)
        for name in ("compose.yaml", "nginx.conf", "scripts/configure.sh", "scripts/provision.py"):
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / name, target)
        path = dest / "compose.yaml"
        text = p.once(path.read_text(), "name: shopono-phase-zero", "name: " + env["COMPOSE_PROJECT_NAME"])
        text = p.once(text, BASE_IMAGE, env["FRAPPE_IMAGE"])
        path.write_text(p.once(text, "HTTP_PORT:-8090", "HTTP_PORT:-8094"))
        path = dest / "nginx.conf"
        host_rule = next(line for line in path.read_text().splitlines() if 'localhost$" $host;' in line)
        path.write_text(p.once(path.read_text(), host_rule, "\n".join("    " + site + " $host;" for site in SITES)))
        path = dest / "scripts/configure.sh"
        path.write_text(path.read_text() + "\nbench set-config -gp server_script_enabled 0\n")
        path = dest / "scripts/provision.py"
        text = p.once(path.read_text(), '("frappe", "erpnext", "payments", "webshop", "builder")',
                      '("frappe", "erpnext", "payments", "webshop", "builder", "commerce_merchant")')
        path.write_text(p.once(text, "return len(site) <= 253 and SITE_RE.fullmatch(site) is not None",
                               "return site in " + repr(SITES)))
        fd = os.open(dest / ".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as out:
            for k, v in env.items():
                out.write(k + "=" + v + "\n")
            out.write("DB_ROOT_PASSWORD=" + secrets.token_hex(32) + "\n")
        (dest / ".shopono-panel-lab").write_text(env["COMPOSE_PROJECT_NAME"] + "\n")
        dest.rename(work)
    return env

def validate(work=WORK):
    marker, envpath = work / ".shopono-panel-lab", work / ".env"
    require(not work.is_symlink() and marker.is_file() and not marker.is_symlink())
    require(envpath.is_file() and not envpath.is_symlink() and stat.S_IMODE(envpath.stat().st_mode) == 0o600)
    env = identity(marker.read_text().strip())
    pairs = [line.split("=", 1) for line in envpath.read_text().splitlines() if line]
    values = dict(pairs)
    require(len(pairs) == len(values) and set(values) == set(env) | {"DB_ROOT_PASSWORD"})
    require(all(values[k] == v for k, v in env.items()))
    require(re.fullmatch(r"[a-f0-9]{64}", values["DB_ROOT_PASSWORD"]) is not None)
    return env

def call(work, lab_env, *args, **kwargs):
    # lab_env is the project identity; env in kwargs is the subprocess environment.
    return p.compose(*args, cwd=work, project=lab_env["COMPOSE_PROJECT_NAME"], **kwargs)

def guard(work, env):
    project = env["COMPOSE_PROJECT_NAME"]
    p.validate_model(p.model(work, project), project, env["FRAPPE_IMAGE"], PORT)
    # Bind any existing project containers to this generated workspace.
    ids = call(work, env, "--profile", "ops", "ps", "-a", "-q", capture=True).stdout.split()
    for cid in ids:
        actual = p.run(["docker", "inspect", "-f", '{{index .Config.Labels "com.docker.compose.project.working_dir"}}',
                        cid], cwd=work, capture=True).stdout.strip()
        require(Path(actual).resolve() == work.resolve())

def build(work, env):
    p.run(["docker", "image", "inspect", BASE_IMAGE], cwd=work, capture=True)
    source = ROOT / "apps/commerce_merchant"
    p.run(["docker", "build", "--pull=false", "-t", env["FRAPPE_IMAGE"], "-f", str(source / "Dockerfile"), str(source)], cwd=work, capture=True)
    p.run(["docker", "run", "--rm", "--network", "none", "--entrypoint", "/home/frappe/frappe-bench/env/bin/python",
           env["FRAPPE_IMAGE"], "-c", "import frappe, erpnext, webshop, commerce_merchant"], cwd=work, capture=True)

def start(work, env):
    passwords = [p.password("Unique synthetic Administrator password for " + site + ": ") for site in SITES]
    require(len(set(passwords)) == 2)
    call(work, env, "up", "-d", "--wait", "--wait-timeout", "180", "mariadb", "redis-cache", "redis-queue")
    call(work, env, "up", "-d", "configurator")
    call(work, env, "wait", "configurator")
    cid = call(work, env, "ps", "-a", "-q", "configurator", capture=True).stdout.strip()
    require(bool(cid) and p.run(["docker", "inspect", "-f", "{{.State.ExitCode}}", cid],
                                cwd=work, capture=True).stdout.strip() == "0")
    for site, secret in zip(SITES, passwords):
        print("Provisioning synthetic Site:", site, flush=True)
        try:
            call(work, env, "run", "--rm", "--no-deps", "-T", "-e", "ADMIN_PASSWORD", "provisioner", site,
                 env=dict(p.clean_env(), ADMIN_PASSWORD=secret), capture=True)
        except subprocess.CalledProcessError:
            # Never expose subprocess arguments or captured output containing credentials.
            raise RuntimeError("Provisioning failed for " + site + "; inspect privately before retrying.") from None
        print("Provisioner completed:", site, flush=True)
    call(work, env, "up", "-d", "--wait", "--wait-timeout", "300")
    print("Synthetic Sites:", ", ".join("http://" + site + ":" + str(PORT) for site in SITES))

def request(site, path, method="GET", fields=None, sid=None):
    require(site in SITES)
    conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=30)
    headers = {"Host": site + ":" + str(PORT)}
    if sid:
        headers["Cookie"] = sid
    body = None
    if fields is not None:
        body = urlencode(fields)
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    try:
        conn.request(method, path, body=body, headers=headers)
        response = conn.getresponse()
        return response.status, response.read(1024 * 1024), response.getheaders()
    finally:
        conn.close()

def logged_user(site, sid):
    status, body, _ = request(site, "/api/method/frappe.auth.get_logged_user", sid=sid)
    if status in (401, 403):
        return None
    require(status == 200)
    user = json.loads(body).get("message")
    require(isinstance(user, str) and bool(user))
    return user

def login(site, user, password):
    require("@" in user and user.lower() not in ("administrator", "guest"))
    status, _, headers = request(site, "/api/method/login", "POST", {"usr": user, "pwd": password})
    require(status == 200)
    cookies = SimpleCookie()
    for key, value in headers:
        if key.lower() == "set-cookie":
            cookies.load(value)
    require("sid" in cookies and cookies["sid"].value not in ("", "Guest"))
    sid = "sid=" + cookies["sid"].value
    require(logged_user(site, sid) == user)
    return sid

def route_status(site, route, sid=None):
    return request(site, route, sid=sid)[0]

def check_persona(site, other, audience, sid):
    require(audience in ("merchant", "customer"))
    own = "/shopono-merchant" if audience == "merchant" else "/shopono-account"
    denied = "/shopono-account" if audience == "merchant" else "/shopono-merchant"
    require(route_status(site, own, sid) == 200)
    require(route_status(site, denied, sid) in (401, 403))
    require(logged_user(other, sid) in (None, "Guest"))
    for route in (own, denied):
        require(route_status(other, route, sid) in (401, 403))

def smoke(work, env, sessions=False):
    for site in SITES:
        apps = call(work, env, "exec", "-T", "backend", "bench", "--site", site, "list-apps", "--format", "json", capture=True)
        require(set(json.loads(apps.stdout)[site]) == APPS)
        code, body, _ = request(site, "/api/method/ping")
        require(code == 200 and json.loads(body).get("message") == "pong")
        for route in ("/shopono-merchant", "/shopono-account"):
            require(route_status(site, route) in (401, 403))
    print("PASS: exact app inventory, both Site pings and guest panel denial")
    if not sessions:
        print("SKIP: authenticated persona/session checks; use --sessions with existing synthetic users")
        return
    used, opened = set(), []
    try:
        for i, site in enumerate(SITES):
            for audience in ("merchant", "customer"):
                email = input("Synthetic " + audience + " email for " + site + ": ").strip()
                require(email.lower() not in used)
                used.add(email.lower())
                sid = login(site, email, getpass.getpass("Password: "))
                opened.append((site, sid))
                check_persona(site, SITES[1-i], audience, sid)
        print("PASS: four distinct non-admin sessions, role-specific route denial and cross-Site replay denial")
    finally:
        for site, sid in opened:
            try:
                request(site, "/api/method/logout", "POST", {}, sid)
            except Exception:
                pass

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "build", "start", "status", "smoke", "stop"))
    parser.add_argument("--sessions", action="store_true", help="Opt-in existing synthetic account probes")
    args = parser.parse_args()
    require(not args.sessions or args.action == "smoke")
    if args.action == "prepare":
        prepare()
        print("Prepared private isolated panel lab workspace:", WORK)
        return
    env = validate()
    guard(WORK, env)
    if args.action == "build":
        build(WORK, env)
        print("PASS: local derivative built and imports checked")
    elif args.action == "start":
        start(WORK, env)
    elif args.action == "status":
        call(WORK, env, "ps", "-a")
    elif args.action == "smoke":
        smoke(WORK, env, args.sessions)
    else:
        call(WORK, env, "down")  # never delete volumes

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        # Never output secret-bearing command arguments or captured output.
        print("Panel lab stopped:", type(exc).__name__, file=sys.stderr)
        if isinstance(exc, RuntimeError) and str(exc).startswith("Provisioning failed for "):
            print(str(exc), file=sys.stderr)
        sys.exit(1)

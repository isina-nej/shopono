#!/usr/bin/env python3
"""Disposable, single-site Frappe Shop evaluation; never run it on a merchant Bench."""
import argparse
import getpass
import json
import os
from pathlib import Path
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / ".shop-lab"
PROJECT = "shopono-shop-lab"
IMAGE = "shopono/shop-lab:fb328208"
SITE = "shop-lab.localhost"
PORT = 8091
SHOP = {"url": "https://github.com/frappe/shop", "branch": "develop",
        "ref": "refs/heads/develop", "commit": "fb3282081c50ad2d3d04963e8de1bf94b614547e"}
COPIES = ("compose.yaml", "nginx.conf", "scripts/configure.sh", "scripts/provision.py",
          "scripts/build-image.py", "scripts/smoke-test.py")
# Exact configuration for the disposable lab; never inherit a merchant's env overrides.
ENV = {"COMPOSE_PROJECT_NAME": PROJECT, "FRAPPE_IMAGE": IMAGE,
       "MARIADB_IMAGE": "mariadb:11.8", "REDIS_IMAGE": "redis:7-alpine",
       "SITE_NAME": SITE, "HTTP_PORT": str(PORT), "GUNICORN_WORKERS": "2",
       "GUNICORN_THREADS": "4"}

def clean_env():
    # Keep normal PATH, Docker daemon selection and user credentials, but remove
    # Compose project/model and interpolation overrides from the invoking shell.
    return {k: v for k, v in os.environ.items()
            if k not in ENV and k not in {"DB_ROOT_PASSWORD", "ADMIN_PASSWORD"}
            and not k.startswith("COMPOSE_")}

def replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError("Base infrastructure changed; review lab adapter: " + old)
    return text.replace(old, new)

def prepare(root=ROOT, lab=LAB):
    if lab.exists() or lab.is_symlink():
        raise RuntimeError("Lab workspace already exists; not overwritten")
    with tempfile.TemporaryDirectory(prefix=".shop-lab-prepare-", dir=root) as tmp:
        dest = Path(tmp) / "workspace"
        dest.mkdir(mode=0o700)
        for name in COPIES:
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / name, target)
        lock = json.loads((root / "dependencies.lock.json").read_text())
        if [x["url"].rsplit("/", 1)[-1] for x in lock["apps"]] != ["erpnext", "payments", "webshop", "builder"]:
            raise RuntimeError("Base app order changed; review lab dependencies")
        lock["apps"] = [x for x in lock["apps"] if not x["url"].endswith("/webshop")] + [SHOP]
        lock["notes"] = "Experimental single-site lab only. Source refs checked, not runtime-certified."
        (dest / "dependencies.lock.json").write_text(json.dumps(lock, indent=2) + "\n")
        (dest / "apps.json").write_text(json.dumps(
            [{"url": x["url"], "branch": x["branch"]} for x in lock["apps"]], indent=2) + "\n")
        compose = dest / "compose.yaml"
        text = replace_once(compose.read_text(), "name: shopono-phase-zero", "name: " + PROJECT)
        text = replace_once(text, "shopono/commerce:16.61.0-1", IMAGE)
        text = replace_once(text, "HTTP_PORT:-8090", "HTTP_PORT:-8091")
        compose.write_text(text)
        nginx = dest / "nginx.conf"
        text = replace_once(nginx.read_text(),
                            '"~^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\\.)+localhost$" $host;',
                            SITE + " $host;")
        nginx.write_text(text)
        configure = dest / "scripts/configure.sh"
        # This is deliberately absent from the shared-merchant configuration.
        configure.write_text(configure.read_text() +
                             "\n# Isolated Frappe Shop lab only\nbench set-config -gp server_script_enabled 1\n")
        provision = dest / "scripts/provision.py"
        text = replace_once(provision.read_text(), '("frappe", "erpnext", "payments", "webshop", "builder")',
                            '("frappe", "erpnext", "payments", "builder", "shop")')
        text = replace_once(text, "return len(site) <= 253 and SITE_RE.fullmatch(site) is not None",
                            "return site == " + repr(SITE))
        provision.write_text(text)
        env = dest / ".env"
        fd = os.open(env, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "w") as out:
            for k, v in ENV.items():
                out.write(k + "=" + v + "\n")
            out.write("DB_ROOT_PASSWORD=" + secrets.token_hex(32) + "\n")
        (dest / ".shopono-lab").write_text(PROJECT + "\n")
        dest.rename(lab)
    print("Prepared isolated workspace:", lab)

def validate(lab=LAB):
    if lab.is_symlink() or not (lab / ".shopono-lab").is_file() or (lab / ".shopono-lab").read_text().strip() != PROJECT:
        raise RuntimeError("Run prepare first; unexpected lab workspace")
    path = lab / ".env"
    if path.is_symlink() or stat.S_IMODE(path.stat().st_mode) != 0o600:
        raise RuntimeError("Lab .env must be a regular private mode-0600 file")
    pairs = [line.split("=", 1) for line in path.read_text().splitlines() if line]
    values = dict(pairs)
    if len(pairs) != len(values) or set(values) != set(ENV) | {"DB_ROOT_PASSWORD"}:
        raise RuntimeError("Unexpected lab environment keys")
    if any(values.get(k) != v for k, v in ENV.items()):
        raise RuntimeError("Lab identity changed; refusing to run")
    root = values["DB_ROOT_PASSWORD"]
    if len(root) != 64 or any(c not in "0123456789abcdef" for c in root):
        raise RuntimeError("Unexpected lab database secret")
    return root

def run(args, lab=LAB, env=None, capture=False):
    return subprocess.run(args, cwd=lab, env=clean_env() if env is None else env,
                          check=True, text=True, capture_output=capture)

def compose(*args, env=None, capture=False):
    return run(["docker", "compose", "-p", PROJECT, "--env-file", ".env",
                "-f", "compose.yaml", *args], env=env, capture=capture)

def validate_model(model):
    if model["name"] != PROJECT:
        raise RuntimeError("Unexpected Compose project")
    allowed = {"mariadb", "redis-cache", "redis-queue", "configurator", "backend",
               "websocket", "frontend", "scheduler", "worker-short", "worker-long", "provisioner"}
    services = model["services"]
    # Compose may omit the inactive ops profile from config output.
    if not (allowed - {"provisioner"} <= set(services) <= allowed):
        raise RuntimeError("Unexpected service definitions")
    for name, service in services.items():
        expected = {"mariadb": ENV["MARIADB_IMAGE"], "redis-cache": ENV["REDIS_IMAGE"],
                    "redis-queue": ENV["REDIS_IMAGE"]}.get(name, IMAGE)
        if service.get("image") != expected:
            raise RuntimeError("Unexpected image: " + name)
        if service.get("network_mode") or service.get("privileged"):
            raise RuntimeError("Unexpected privileged or host-network service")
        bindings = service.get("ports", [])
        if name == "frontend" and len(bindings) != 1:
            raise RuntimeError("Expected exactly one frontend port")
        for binding in bindings:
            if (name != "frontend" or str(binding.get("published")) != str(PORT)
                    or binding.get("host_ip") != "127.0.0.1"
                    or binding.get("target") != 8080):
                raise RuntimeError("Unexpected published port")
    volumes = model.get("volumes", {})
    if not {"mariadb-data", "redis-queue-data", "sites-data", "logs-data"} <= set(volumes):
        raise RuntimeError("Missing lab volumes")
    for key, volume in volumes.items():
        if volume.get("external") or volume.get("name") != PROJECT + "_" + key:
            raise RuntimeError("Unexpected/shared volume: " + key)
    networks = model.get("networks", {})
    if set(networks) != {"default"} or networks["default"].get("external") or networks["default"].get("name") != PROJECT + "_default":
        raise RuntimeError("Unexpected/shared network")

def check_model():
    model = json.loads(compose("--profile", "ops", "config", "--format", "json", capture=True).stdout)
    validate_model(model)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "build", "start", "status", "smoke", "stop"))
    args = parser.parse_args()
    if args.action == "prepare":
        prepare()
        return
    root = validate()
    check_model()
    if args.action == "build":
        run([sys.executable, "scripts/build-image.py"])
    elif args.action == "start":
        admin = getpass.getpass("Unique lab Administrator password (16+ characters): ")
        if len(admin) < 16 or admin == root or "\n" in admin or "\r" in admin or admin.startswith("change-this"):
            raise ValueError("Invalid lab administrator password")
        env = dict(clean_env(), ADMIN_PASSWORD=admin)
        compose("up", "-d", "--wait", "--wait-timeout", "180", "mariadb", "redis-cache", "redis-queue")
        compose("up", "-d", "configurator")
        compose("wait", "configurator")
        cid = compose("ps", "-a", "-q", "configurator", capture=True).stdout.strip()
        if not cid or run(["docker", "inspect", "-f", "{{.State.ExitCode}}", cid],
                          capture=True).stdout.strip() != "0":
            raise RuntimeError("Lab configurator failed")
        compose("run", "--rm", "--no-deps", "-T", "-e", "ADMIN_PASSWORD", "provisioner", SITE, env=env)
        compose("up", "-d", "--wait", "--wait-timeout", "300")
        print("Experimental storefront: http://shop-lab.localhost:8091 ; admin: /shop ; editor: /builder")
    elif args.action == "status":
        compose("ps", "-a")
    elif args.action == "smoke":
        run([sys.executable, "scripts/smoke-test.py", "--port", str(PORT), SITE])
        # These checks establish reachability only, not a successful theme/order lifecycle.
        import http.client
        conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=15)
        try:
            conn.request("GET", "/", headers={"Host": SITE + ":" + str(PORT)})
            res = conn.getresponse()
            res.read()
            if res.status != 200:
                raise RuntimeError("Storefront home did not return HTTP 200: " + str(res.status))
            print("PASS: storefront home returned HTTP 200")
        finally:
            conn.close()
    else:
        compose("down")  # intentionally preserve all lab volumes

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.CalledProcessError) as exc:
        # Never dump captured Compose config or secret-bearing subprocess arguments.
        print("Lab failed:", type(exc).__name__ if isinstance(exc, subprocess.CalledProcessError) else str(exc),
              file=sys.stderr)
        sys.exit(1)

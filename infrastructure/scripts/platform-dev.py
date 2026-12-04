#!/usr/bin/env python3
"""Local-only central platform launcher and explicit host operator bridge."""
import argparse
import getpass
import http.client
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

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".platform-dev"
PROJECT = "shopono-platform-dev"
SITE = "platform-dev.localhost"
PORT = 8092
IMAGE = "shopono/platform-dev:0.1.0"
BASE_IMAGE = "shopono/shop-lab:fb328208"
ENV = {"COMPOSE_PROJECT_NAME": PROJECT, "SITE_NAME": SITE, "HTTP_PORT": str(PORT),
       "FRAPPE_IMAGE": IMAGE, "MARIADB_IMAGE": "mariadb:11.8",
       "REDIS_IMAGE": "redis:7-alpine", "GUNICORN_WORKERS": "2", "GUNICORN_THREADS": "4"}

def clean_env():
    return {k: v for k, v in os.environ.items()
            if k not in ENV and k not in {"DB_ROOT_PASSWORD", "ADMIN_PASSWORD", "SHOPONO_REQUIRE_NEW"}
            and not k.startswith("COMPOSE_")}

def once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError("Base infrastructure changed: " + old)
    return text.replace(old, new)

def prepare(root=ROOT, work=WORK):
    if work.exists() or work.is_symlink():
        raise RuntimeError("Platform workspace already exists; not overwritten")
    with tempfile.TemporaryDirectory(prefix=".platform-dev-prepare-", dir=root) as tmp:
        dest = Path(tmp) / "workspace"
        dest.mkdir(mode=0o700)
        for name in ("compose.yaml", "nginx.conf", "scripts/configure.sh", "scripts/provision.py"):
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / name, target)
        p = dest / "compose.yaml"
        text = once(p.read_text(), "name: shopono-phase-zero", "name: " + PROJECT)
        text = once(text, "shopono/commerce:16.61.0-1", IMAGE)
        p.write_text(once(text, "HTTP_PORT:-8090", "HTTP_PORT:-8092"))
        p = dest / "nginx.conf"
        p.write_text(once(p.read_text(), '"~^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\\.)+localhost$" $host;',
                          SITE + " $host;"))
        p = dest / "scripts/configure.sh"
        p.write_text(p.read_text() + "\nbench set-config -gp server_script_enabled 0\n")
        p = dest / "scripts/provision.py"
        text = once(p.read_text(), '("frappe", "erpnext", "payments", "webshop", "builder")',
                    '("frappe", "commerce_platform")')
        p.write_text(once(text, "return len(site) <= 253 and SITE_RE.fullmatch(site) is not None",
                          "return site == " + repr(SITE)))
        fd = os.open(dest / ".env", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "w") as out:
            for k, v in ENV.items():
                out.write(k + "=" + v + "\n")
            out.write("DB_ROOT_PASSWORD=" + secrets.token_hex(32) + "\n")
        (dest / ".shopono-platform").write_text(PROJECT + "\n")
        dest.rename(work)
    print("Prepared", work)

def validate(work=WORK):
    if work.is_symlink() or not (work / ".shopono-platform").is_file() or (work / ".shopono-platform").read_text().strip() != PROJECT:
        raise RuntimeError("Run prepare first")
    path = work / ".env"
    if path.is_symlink() or stat.S_IMODE(path.stat().st_mode) != 0o600:
        raise RuntimeError("Expected a private .env")
    pairs = [line.split("=", 1) for line in path.read_text().splitlines() if line]
    values = dict(pairs)
    if len(pairs) != len(values) or set(values) != set(ENV) | {"DB_ROOT_PASSWORD"} or any(values.get(k) != v for k,v in ENV.items()):
        raise RuntimeError("Unexpected platform identity")
    if not re.fullmatch(r"[a-f0-9]{64}", values["DB_ROOT_PASSWORD"]):
        raise RuntimeError("Unexpected platform database credential")

def run(args, cwd=WORK, env=None, capture=False, check=True, timeout=None):
    return subprocess.run(args, cwd=cwd, env=clean_env() if env is None else env,
                          check=check, text=True, capture_output=capture, timeout=timeout)

def compose(*args, env=None, capture=False, cwd=WORK, project=PROJECT, check=True, timeout=None):
    return run(["docker", "compose", "-p", project, "--env-file", ".env", "-f", "compose.yaml", *args],
               cwd=cwd, env=env, capture=capture, check=check, timeout=timeout)

def model(cwd, project):
    return json.loads(compose("--profile", "ops", "config", "--format", "json",
                              cwd=cwd, project=project, capture=True).stdout)

def validate_model(m, project, image, port):
    if m["name"] != project:
        raise RuntimeError("Wrong Compose project")
    expected = {"mariadb": "mariadb:11.8", "redis-cache": "redis:7-alpine", "redis-queue": "redis:7-alpine"}
    services = m["services"]
    if set(services) != {"mariadb","redis-cache","redis-queue","configurator","backend","frontend",
                         "websocket","scheduler","worker-short","worker-long","provisioner"}:
        raise RuntimeError("Unexpected service definitions")
    for name, service in services.items():
        if service.get("image") != expected.get(name, image) or service.get("network_mode") or service.get("privileged"):
            raise RuntimeError("Unexpected image or privileged service")
        bindings = service.get("ports", [])
        if name == "frontend" and len(bindings) != 1:
            raise RuntimeError("Missing local frontend")
        for p in bindings:
            if name != "frontend" or str(p.get("published")) != str(port) or p.get("host_ip") != "127.0.0.1" or p.get("target") != 8080:
                raise RuntimeError("Unexpected public port")
    volumes = m.get("volumes", {})
    if not {"mariadb-data","redis-queue-data","sites-data","logs-data"} <= set(volumes):
        raise RuntimeError("Missing volumes")
    if any(v.get("external") or v.get("name") != project+"_"+k for k,v in volumes.items()):
        raise RuntimeError("Unexpected/shared volume")
    networks = m.get("networks", {})
    if set(networks) != {"default"} or networks["default"].get("external") or networks["default"].get("name") != project+"_default":
        raise RuntimeError("Unexpected/shared network")

def password(prompt):
    value = getpass.getpass(prompt)
    if len(value) < 16 or value.startswith("change-this") or "\n" in value or "\r" in value:
        raise ValueError("Use a unique strong password of at least 16 characters")
    return value

def start():
    admin = password("Platform Administrator password (16+ characters): ")
    compose("up","-d","--wait","--wait-timeout","180","mariadb","redis-cache","redis-queue")
    compose("up","-d","configurator")
    compose("wait","configurator")
    cid = compose("ps","-a","-q","configurator",capture=True).stdout.strip()
    if not cid or run(["docker","inspect","-f","{{.State.ExitCode}}",cid],capture=True).stdout.strip() != "0":
        raise RuntimeError("Platform configurator failed")
    compose("run","--rm","--no-deps","-T","-e","ADMIN_PASSWORD","provisioner",SITE,
            env=dict(clean_env(),ADMIN_PASSWORD=admin))
    compose("up","-d","--wait","--wait-timeout","300")
    # Sync app schema and native Page definitions on deliberate restart.
    compose("exec","-T","backend","bench","--site",SITE,"migrate")
    print("Platform: http://platform-dev.localhost:8092/desk/shopono-platform")

def call_operator(method, args, work=WORK):
    result = compose("exec","-T","backend","bench","--site",SITE,"execute",
                     "commerce_platform.operator."+method,"--kwargs",repr(args),capture=True,cwd=work)
    return json.loads(result.stdout.strip())

VERIFY = r"""
import json, sys
from pathlib import Path
site = sys.argv[1]
root = Path("sites")
path = root / site
target = json.loads((path / "site_config.json").read_text())
db = target.get("db_name")
user = target.get("db_user") or db
others = []
for conf in root.glob("*/site_config.json"):
    if conf.parent != path:
        data = json.loads(conf.read_text())
        others.append((data.get("db_name"),data.get("db_user") or data.get("db_name")))
print(json.dumps({"site_ready": (path/".shopono-ready").is_file(),
                  "distinct_database": bool(db) and all(db!=d for d,u in others),
                  "distinct_database_user": bool(user) and user!="root" and all(user!=u for d,u in others)}))
"""

def provision_job(job, merchant, platform_work=WORK, admin_password=None, timeout=None):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,140}", job):
        raise ValueError("Invalid job identifier")
    merchant = merchant.resolve()
    platform_work = platform_work.resolve()
    validate(platform_work)
    validate_model(model(platform_work, PROJECT), PROJECT, IMAGE, PORT)
    # Explicitly target the existing isolated Webshop baseline, not the Shop lab.
    if merchant == platform_work or merchant == (ROOT/".shop-lab").resolve():
        raise RuntimeError("Cannot provision onto a platform or Shop lab")
    project = "shopono-phase-zero"
    m = model(merchant, project)
    validate_model(m, project, "shopono/commerce:16.61.0-1", 8090)
    # Verify a running backend and scripts-disabled shared Bench before claiming.
    safe = compose("exec","-T","backend","python3","-c",
                   "import json; print(int(bool(json.load(open('sites/common_site_config.json')).get('server_script_enabled'))))",
                   cwd=merchant,project=project,capture=True).stdout.strip()
    if safe != "0":
        raise RuntimeError("Shared merchant Bench has server scripts enabled")
    pending = call_operator("inspect", {"job":job}, work=platform_work)
    if pending["status"] != "Queued":
        raise RuntimeError("Job is not queued")
    site = pending["tenant"]
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?\.localhost", site) or site in ("platform.localhost",SITE,"shop-lab.localhost"):
        raise ValueError("Invalid merchant target")
    # Reject incompatible provisioner before changing the queued job.
    script = (merchant/"scripts/provision.py").read_text()
    if 'os.environ.get("SHOPONO_REQUIRE_NEW") == "1"' not in script:
        raise RuntimeError("Merchant stack must use the updated provisioning script")
    admin = admin_password if admin_password is not None else password("New merchant Administrator password (16+ characters): ")
    if len(admin) < 16 or admin.startswith("change-this") or "\n" in admin or "\r" in admin:
        raise ValueError("Invalid merchant password")
    claimed = call_operator("claim", {"job":job}, work=platform_work)
    attempt = claimed["attempt"]
    try:
        # REQUIRE_NEW is checked inside the existing provisioner filesystem lock.
        compose("run","--rm","--no-deps","-T","-e","ADMIN_PASSWORD","-e","SHOPONO_REQUIRE_NEW=1",
                "provisioner",site,cwd=merchant,project=project,env=dict(clean_env(),ADMIN_PASSWORD=admin),capture=True,timeout=timeout)
        evidence = json.loads(compose("exec","-T","backend","python3","-c",VERIFY,site,
                                      cwd=merchant,project=project,capture=True).stdout)
        apps = json.loads(compose("exec","-T","backend","bench","--site",site,"list-apps","--format","json",
                                  cwd=merchant,project=project,capture=True).stdout)[site]
        evidence["required_apps"] = {"frappe","erpnext","payments","webshop","builder"} <= set(apps)
        conn = http.client.HTTPConnection("127.0.0.1",8090,timeout=30)
        try:
            conn.request("GET","/api/method/ping",headers={"Host":site+":8090"})
            res = conn.getresponse()
            evidence["http_ping"] = res.status==200 and json.loads(res.read()).get("message")=="pong"
        finally:
            conn.close()
        if not all(evidence.values()):
            raise RuntimeError("Merchant readiness verification failed")
        call_operator("finish",{"job":job,"attempt":attempt,"evidence":evidence},work=platform_work)
        print("Provisioned and verified:",site)
    except subprocess.TimeoutExpired:
        # The Docker CLI may exit while its container is still running. Leave the
        # claimed attempt Running for explicit reconciliation; never retry blindly.
        raise
    except Exception:
        # A failed/ambiguous attempt may leave an actual Site. No force or auto-adoption.
        try:
            call_operator("fail",{"job":job,"attempt":attempt},work=platform_work)
        except Exception:
            print("Job result could not be recorded; inspect before retrying.",file=sys.stderr)
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare","build","start","status","stop","provision"))
    parser.add_argument("--job")
    parser.add_argument("--merchant-dir",type=Path,default=ROOT)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare()
        return
    validate()
    validate_model(model(WORK,PROJECT),PROJECT,IMAGE,PORT)
    if args.action == "build":
        run(["docker","image","inspect",BASE_IMAGE],capture=True)
        run(["docker","build","--pull=false","-t",IMAGE,"-f",str(ROOT/"apps/commerce_platform/Dockerfile"),
             str(ROOT/"apps/commerce_platform")])
    elif args.action == "start":
        start()
    elif args.action == "status":
        compose("ps","-a")
    elif args.action == "stop":
        compose("down")
    else:
        if not args.job:
            parser.error("--job is required for provision")
        provision_job(args.job,args.merchant_dir)

if __name__ == "__main__":
    try:
        main()
    except (OSError,ValueError,RuntimeError,KeyError,subprocess.CalledProcessError) as exc:
        print("Platform operation failed:",type(exc).__name__ if isinstance(exc,subprocess.CalledProcessError) else str(exc),file=sys.stderr)
        sys.exit(1)

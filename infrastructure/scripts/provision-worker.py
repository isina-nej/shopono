#!/usr/bin/env python3
"""Explicit local development worker; no web or container-side Docker access."""
import argparse
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import stat
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("platform_dev",ROOT/"scripts/platform-dev.py")
p=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
JOB=re.compile(r"[a-zA-Z0-9_-]{1,140}\Z")
SITE=re.compile(r"[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?\.localhost\Z")
PROJECT="shopono-phase-zero"

def ensure(condition):
    if not condition:
        raise RuntimeError("Worker guard refused operation")

def identity(work,project):
    out=p.compose("ps","-q","backend",cwd=work,project=project,capture=True,timeout=30).stdout.split()
    ensure(len(out)==1)
    actual=p.run(["docker","inspect","-f",'{{index .Config.Labels "com.docker.compose.project.working_dir"}}',out[0]],
                 cwd=work,capture=True,timeout=30).stdout.strip()
    ensure(Path(actual).resolve()==work)

def preflight(platform,merchant):
    ensure(platform!=merchant)
    p.validate(platform)
    p.validate_model(p.model(platform,p.PROJECT),p.PROJECT,p.IMAGE,p.PORT)
    p.validate_model(p.model(merchant,PROJECT),PROJECT,"shopono/commerce:16.61.0-1",8090)
    identity(platform,p.PROJECT)
    identity(merchant,PROJECT)
    for work,project in ((platform,p.PROJECT),(merchant,PROJECT)):
        out=p.compose("exec","-T","backend","python3","-c",
              "import json; print(int(bool(json.load(open('sites/common_site_config.json')).get('server_script_enabled'))))",
              cwd=work,project=project,capture=True,timeout=30).stdout.strip()
        ensure(out=="0")
    ensure('os.environ.get("SHOPONO_REQUIRE_NEW") == "1"' in (merchant/"scripts/provision.py").read_text())

# Frappe v16 bench execute suppresses falsey return values (including []).
# Use a fixed local Python query with an explicit JSON envelope. Never interpret
# empty stdout as an empty queue, and never fall back to another Site.
QUEUE_QUERY = r"""
import json
import os
import frappe
os.chdir("/home/frappe/frappe-bench/sites")
frappe.init("platform-dev.localhost")
try:
    frappe.connect()
    from commerce_platform.security import require_local
    require_local()
    if set(frappe.get_installed_apps()) != {"frappe", "commerce_platform"}:
        raise RuntimeError("Unexpected platform app inventory")
    rows = frappe.get_all("Shopono Provisioning Job", filters={"status": "Queued"},
        fields=["name", "tenant", "status", "attempt"],
        order_by="creation asc, name asc", limit_page_length=20)
    # No commit: this is a read-only query.
    frappe.db.rollback()
    print(json.dumps({"jobs": rows}))
finally:
    frappe.destroy()
"""

class WorkerStageError(RuntimeError):
    """Fixed stage and exception class only; no captured output."""

def stage(name, fn):
    try:
        return fn()
    except Exception as exc:
        raise WorkerStageError(name + ": " + type(exc).__name__) from None

def decode_queue(stdout):
    payload=json.loads(stdout)
    ensure(isinstance(payload,dict) and set(payload)=={"jobs"})
    rows=payload["jobs"]
    ensure(isinstance(rows,list) and len(rows)<=20)
    seen=set()
    for row in rows:
        ensure(isinstance(row,dict) and set(row)=={"name","tenant","status","attempt"}
               and row["status"]=="Queued"
               and isinstance(row["name"],str) and JOB.fullmatch(row["name"])
               and isinstance(row["tenant"],str) and SITE.fullmatch(row["tenant"])
               and type(row["attempt"]) is int and row["attempt"]>=0
               and row["name"] not in seen)
        seen.add(row["name"])
    return rows

def queue(platform):
    for i in range(3):
        try:
            result=p.compose("exec","-T","backend","env/bin/python","-c",QUEUE_QUERY,
                             cwd=platform,capture=True,timeout=30)
            return decode_queue(result.stdout)
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
            if i==2:
                raise
            time.sleep(2**i)
    raise RuntimeError("Queue read failed")


def private_dir(path):
    ensure(not path.is_symlink())
    path.mkdir(parents=True,mode=0o700,exist_ok=True)
    st=path.stat()
    ensure(st.st_uid==os.getuid() and stat.S_IMODE(st.st_mode)==0o700 and path.is_dir())
    return path

def exclusive_json(path,data):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"w") as out:
        json.dump(data,out)
        out.flush()
        os.fsync(out.fileno())
    # Durable reservation before any remote mutation.
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)

def pending_journals(state):
    return [x for x in state.glob("*.started.json")
            if not (state/(x.name.removesuffix(".started.json")+".done.json")).is_file()]

def process_one(platform,merchant,state,row,timeout):
    job=row["name"]
    ensure(JOB.fullmatch(job) and SITE.fullmatch(row["tenant"]))
    ensure(not pending_journals(state))
    # Preserve credentials privately even if the command is interrupted.
    secret=secrets.token_urlsafe(36)
    exclusive_json(state/(job+".credential.json"),{"site":row["tenant"],"administrator_password":secret})
    exclusive_json(state/(job+".started.json"),{"job":job,"tenant":row["tenant"],"prior_attempt":row["attempt"]})
    p.provision_job(job,merchant,platform_work=platform,admin_password=secret,timeout=timeout)
    after=p.call_operator("inspect",{"job":job},work=platform)
    ensure(after["status"]=="Succeeded" and after["tenant"]==row["tenant"] and after["attempt"]==row["attempt"]+1)
    exclusive_json(state/(job+".done.json"),{"job":job,"tenant":row["tenant"],"attempt":after["attempt"]})
    print("Worker verified:",row["tenant"],"job",job,flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform-dir",type=Path,required=True)
    parser.add_argument("--merchant-dir",type=Path,required=True)
    parser.add_argument("--state-dir",type=Path,default=Path.home()/".local/state/shopono/provision-worker")
    parser.add_argument("--apply",action="store_true",help="Actually process queued requests; default read-only")
    parser.add_argument("--watch",action="store_true",help="Poll continuously until stopped, requires --apply")
    parser.add_argument("--timeout",type=int,default=900)
    parser.add_argument("--poll",type=int,default=15)
    args=parser.parse_args()
    ensure(not args.watch or args.apply)
    ensure(60<=args.timeout<=3600 and 5<=args.poll<=300)
    platform=args.platform_dir.resolve()
    merchant=args.merchant_dir.resolve()
    stage("preflight",lambda:preflight(platform,merchant))
    if not args.apply:
        print(json.dumps(stage("queue read",lambda:queue(platform)),indent=2))
        return
    ensure(not args.state_dir.is_symlink())
    state=args.state_dir.resolve()
    ensure(not state.is_relative_to(ROOT.parent) and not state.is_relative_to(platform) and not state.is_relative_to(merchant))
    private_dir(state)
    lock=os.open(state/"worker.lock",os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        binding=state/"binding.json"
        expected={"platform":str(platform),"merchant":str(merchant)}
        if binding.exists():
            ensure(not binding.is_symlink() and json.loads(binding.read_text())==expected)
        else:
            exclusive_json(binding,expected)
        while True:
            ensure(not pending_journals(state))
            stage("preflight",lambda:preflight(platform,merchant))
            rows=stage("queue read",lambda:queue(platform))
            if rows:
                process_one(platform,merchant,state,rows[0],args.timeout)
            elif not args.watch:
                print("Queue empty")
            if not args.watch:
                return
            time.sleep(args.poll)
    finally:
        os.close(lock)

if __name__=="__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Worker stopped; inspect any unfinished journal before resuming.",file=sys.stderr)
        sys.exit(130)
    except Exception as exc:
        # Never output raw commands, captured stdout or secrets.
        print("Worker stopped:",str(exc) if isinstance(exc,WorkerStageError) else type(exc).__name__,
              "; inspect local job/journal before retrying.",file=sys.stderr)
        sys.exit(1)

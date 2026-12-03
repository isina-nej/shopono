#!/usr/bin/env python3
"""A1/B1 local acceptance. Read-only by default; optional fresh isolated native tests."""
import argparse
import http.client
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT.parents[1]
spec = importlib.util.spec_from_file_location("platform_dev", ROOT/"scripts/platform-dev.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
TEST_PROJECT = "shopono-a1-test"
TEST_IMAGE = "shopono/platform-a1:0.1.0"
TEST_PORT = 8093
TEST_WORK = ROOT / ".a1-test"
REPORT = []

def record(name, state, detail=""):
    REPORT.append({"check":name,"status":state,"detail":detail})
    print(f"{state}: {name}" + (f" — {detail}" if detail else ""), flush=True)

def checked(name, fn):
    try:
        detail = fn()
        record(name,"PASS",detail or "")
        return True
    except Exception as exc:
        # Never output captured stdout, command arguments, configuration or raw DB exceptions.
        detail = str(exc) if isinstance(exc, NativeFailure) else type(exc).__name__
        record(name,"FAIL",detail)
        return False

def require(condition):
    if not condition:
        raise RuntimeError("Acceptance condition failed")

def http_get(site, port, path, extra=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    try:
        conn.request("GET",path,headers={"Host":f"{site}:{port}",**(extra or {})})
        response = conn.getresponse()
        return response.status,response.read(1024*1024)
    finally:
        conn.close()

def ping(site,port):
    code,body = http_get(site,port,"/api/method/ping")
    require(code==200 and json.loads(body).get("message")=="pong")
    return "HTTP 200 pong"

def verify_platform(work):
    p.validate(work)
    p.validate_model(p.model(work,p.PROJECT),p.PROJECT,p.IMAGE,p.PORT)
    return "Compose identity and local-only port verified"

def apps(work,project,site):
    result=p.compose("exec","-T","backend","bench","--site",site,"list-apps","--format","json",
                     cwd=work,project=project,capture=True)
    return set(json.loads(result.stdout)[site])

def safe_exec(work,project):
    out=p.compose("exec","-T","backend","python3","-c",
                 "import json; print(int(bool(json.load(open('sites/common_site_config.json')).get('server_script_enabled'))))",
                 cwd=work,project=project,capture=True).stdout.strip()
    require(out in ("0","1"))
    return out=="1"

def platform_readonly(work):
    require(apps(work,p.PROJECT,p.SITE)=={"frappe","commerce_platform"})
    require(not safe_exec(work,p.PROJECT))
    return "Only Frappe + commerce_platform; server scripts disabled"

def guest_denied():
    for path in ("/api/method/commerce_platform.api.overview",
                 "/api/resource/Shopono%20Tenant",
                 "/api/method/commerce_platform.operator.inspect?job=invalid"):
        status,_=http_get(p.SITE,p.PORT,path)
        require(status in (401,403))
    return "Guest API/DocType/local operator method blocked"

def shop_readonly(work):
    # Reuse the lab's own validation logic, without preparing/starting anything.
    spec=importlib.util.spec_from_file_location("shop_lab",ROOT/"scripts/shop-lab.py")
    lab=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lab)
    lab.validate(work)
    lab.validate_model(p.model(work,lab.PROJECT))
    require(apps(work,lab.PROJECT,lab.SITE)=={"frappe","erpnext","payments","builder","shop"})
    require(safe_exec(work,lab.PROJECT))
    for route in ("/","/shop","/builder","/products","/cart","/checkout"):
        status,_=http_get(lab.SITE,lab.PORT,route)
        require(status==200)
    return "Five apps and six routes; no theme changes"

DB_CHECK = r"""
import json, re, sys
from pathlib import Path
import pymysql
root=Path("sites")
common=json.loads((root/"common_site_config.json").read_text())
def settings(site):
    c={**common,**json.loads((root/site/"site_config.json").read_text())}
    db=c["db_name"]
    user=c.get("db_user") or db
    if not re.fullmatch(r"[a-zA-Z0-9_]+",db) or user.lower()=="root":
        raise RuntimeError("Unexpected database identity")
    return db,user,c
a,b=map(settings,sys.argv[1:3])
assert a[0]!=b[0] and a[1]!=b[1]
def inspect(own,other):
    db,user,c=own
    conn=pymysql.connect(host=c["db_host"],port=int(c.get("db_port",3306)),user=user,
        password=c["db_password"],database=db,connect_timeout=8,read_timeout=8,write_timeout=8)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT DATABASE(), CURRENT_USER()")
            actual_db,actual_user=cur.fetchone()
            assert actual_db==db and actual_user.split("@",1)[0]==user
            cur.execute("SELECT 1 FROM "+chr(96)+"tabDocType"+chr(96)+" LIMIT 1")
            assert cur.fetchone()
            try:
                cur.execute("SELECT 1 FROM "+chr(96)+other[0]+chr(96)+"."+chr(96)+"tabDocType"+chr(96)+" LIMIT 1")
            except pymysql.MySQLError as exc:
                if exc.args[0] not in (1044,1142):
                    raise
            else:
                raise RuntimeError("Cross-database SELECT unexpectedly allowed")
    finally:
        conn.close()
inspect(a,b)
inspect(b,a)
print(json.dumps({"distinct_databases":True,"distinct_users":True,"own_read":True,"cross_read_denied_both_directions":True}))
"""

def db_isolation(work,sites):
    project="shopono-phase-zero"
    p.validate_model(p.model(work,project),project,"shopono/commerce:16.61.0-1",8090)
    require(not safe_exec(work,project))
    require(len(set(sites))==2 and all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,46}[a-z0-9])?\.localhost",s) for s in sites))
    for site in sites:
        require({"frappe","erpnext","payments","webshop","builder"}<=apps(work,project,site))
        ping(site,8090)
    out=p.compose("exec","-T","backend","env/bin/python","-c",DB_CHECK,*sites,
                  cwd=work,project=project,capture=True).stdout
    evidence=json.loads(out)
    require(set(evidence)=={"distinct_databases","distinct_users","own_read","cross_read_denied_both_directions"}
            and all(v is True for v in evidence.values()))
    return "Real DB credentials: own SELECT works; cross SELECT denied in both directions"

def same_running_workdir(work, project):
    ids=p.compose("ps","-q","backend",cwd=work,project=project,capture=True).stdout.split()
    require(len(ids)==1)
    actual=p.run(["docker","inspect","-f",'{{index .Config.Labels "com.docker.compose.project.working_dir"}}',
                  ids[0]],cwd=work,capture=True).stdout.strip()
    require(Path(actual).resolve()==work.resolve())

def acceptance_password(suffix, other=None):
    while True:
        try:
            value=p.password("Unique test store "+suffix.upper()+" Administrator password (16+ chars): ")
        except ValueError:
            print("Password rejected: use at least 16 characters, no placeholder prefix or line breaks.",flush=True)
            continue
        if other is not None and value==other:
            print("Use a different password for the second store.",flush=True)
            continue
        return value


def resume_site_a(platform,merchant,job):
    require(re.fullmatch(r"[a-zA-Z0-9_-]{1,140}",job) is not None)
    existing=p.call_operator("inspect",{"job":job},work=platform)
    site=existing["tenant"]
    require(existing["job"]==job and existing["status"]=="Succeeded"
            and re.fullmatch(r"a1-[0-9a-f]{10}-a\.localhost",site) is not None)
    require(apps(merchant,"shopono-phase-zero",site)=={"frappe","erpnext","payments","webshop","builder"})
    ping(site,8090)
    record("Existing synthetic store A","PASS",site+" / job "+job)
    return site


def provision_pair(platform, merchant, resume_job=None):
    platform=platform.resolve()
    merchant=merchant.resolve()
    verify_platform(platform)
    platform_readonly(platform)
    same_running_workdir(platform,p.PROJECT)
    project="shopono-phase-zero"
    p.validate_model(p.model(merchant,project),project,"shopono/commerce:16.61.0-1",8090)
    same_running_workdir(merchant,project)
    require(not safe_exec(merchant,project))
    require('os.environ.get("SHOPONO_REQUIRE_NEW") == "1"' in (merchant/"scripts/provision.py").read_text())
    sites=[]
    if resume_job:
        sites.append(resume_site_a(platform,merchant,resume_job))
        # Never ask for, reset or retain A's existing password.
        pending=[("b",acceptance_password("b"))]
    else:
        first=acceptance_password("a")
        pending=[("a",first),("b",acceptance_password("b",first))]
    for suffix,admin in pending:
        slug="a1-"+secrets.token_hex(5)+"-"+suffix
        result=p.compose("exec","-T","backend","bench","--site",p.SITE,"execute",
                         "commerce_platform.api.request_store","--kwargs",
                         repr({"slug":slug,"display_name":"A1 synthetic "+suffix.upper()}),
                         cwd=platform,project=p.PROJECT,capture=True)
        request=json.loads(result.stdout.strip())
        require(request["tenant"]==slug+".localhost" and request["status"]=="Queued")
        record("Synthetic request "+suffix.upper(),"PASS",request["tenant"]+" / job "+request["job"])
        p.provision_job(request["job"],merchant,platform_work=platform,admin_password=admin)
        after=p.call_operator("inspect",{"job":request["job"]},work=platform)
        require(after["status"]=="Succeeded" and after["tenant"]==request["tenant"])
        sites.append(request["tenant"])
        record("Synthetic store "+suffix.upper()+" ready","PASS",request["tenant"])
    return db_isolation(merchant,sites)

class NativeFailure(RuntimeError):
    """Contains only fixed stage names, exit codes and allowlisted error types."""

NATIVE_STAGES = {"preflight","prepare","validate model","base image","build image","start db/redis",
                 "configure","wait configurator","check configurator","provision Site",
                 "enable tests","run Frappe tests","verify summary","stop scratch"}

def native_stage(stage, fn):
    require(stage in NATIVE_STAGES)
    print("NATIVE: "+stage,flush=True)
    try:
        return fn()
    except Exception as exc:
        detail=stage+": "+type(exc).__name__
        if isinstance(exc, subprocess.CalledProcessError):
            detail+=" (exit "+str(exc.returncode)+")"
            output=(exc.stdout or "")+"\n"+(exc.stderr or "")
            # Never include raw output, traceback locals, passwords or command args.
            allowed=("ModuleNotFoundError","ImportError","AssertionError","AttributeError",
                     "ValidationError","PermissionError","OperationalError","IntegrityError",
                     "TypeError","ValueError","RuntimeError","UsageError","FileNotFoundError")
            errors=sorted(set(re.findall(r"(?m)^\s*(?:[a-zA-Z_][\w.]*\.)?("+"|".join(allowed)+r"):",output)))
            if errors:
                detail+="; error types: "+", ".join(errors)
        raise NativeFailure(detail) from None

def test_compose(*args,env=None,capture=False,check=True):
    return p.compose(*args,env=env,capture=capture,check=check,cwd=TEST_WORK,project=TEST_PROJECT)

def enable_native_tests():
    # Frappe v16 set-config --parse uses ast.literal_eval, not JSON.
    return test_compose("run","--rm","--no-deps","-T","backend","bench","--site",p.SITE,
                        "set-config","-p","allow_tests",repr(True),capture=True)

def native_tests(fresh=False):
    global TEST_WORK, TEST_PROJECT, TEST_IMAGE
    if fresh:
        suffix=secrets.token_hex(4)
        TEST_WORK=ROOT/(".a1-test-"+suffix)
        TEST_PROJECT="shopono-a1-test-"+suffix
        TEST_IMAGE="shopono/platform-a1:retry-"+suffix
    # Fresh scratch, no reuse of the failed Site. Nothing is deleted.
    def preflight():
        require(not TEST_WORK.exists() and not TEST_WORK.is_symlink())
        for command in (
            ["docker","ps","-aq","--filter","label=com.docker.compose.project="+TEST_PROJECT],
            ["docker","volume","ls","-q","--filter","label=com.docker.compose.project="+TEST_PROJECT],
            ["docker","network","ls","-q","--filter","label=com.docker.compose.project="+TEST_PROJECT]):
            require(not p.run(command,cwd=ROOT,capture=True).stdout.strip())
    native_stage("preflight",preflight)
    def prepare():
        p.prepare(ROOT,TEST_WORK)
        env=TEST_WORK/".env"
        value=env.read_text().replace("COMPOSE_PROJECT_NAME="+p.PROJECT,"COMPOSE_PROJECT_NAME="+TEST_PROJECT).replace("FRAPPE_IMAGE="+p.IMAGE,"FRAPPE_IMAGE="+TEST_IMAGE).replace("HTTP_PORT="+str(p.PORT),"HTTP_PORT="+str(TEST_PORT))
        env.write_text(value)
        (TEST_WORK/".shopono-platform").write_text(TEST_PROJECT+"\n")
    native_stage("prepare",prepare)
    print("NATIVE scratch project: "+TEST_PROJECT,flush=True)
    native_stage("validate model",lambda:p.validate_model(p.model(TEST_WORK,TEST_PROJECT),TEST_PROJECT,TEST_IMAGE,TEST_PORT))
    native_stage("base image",lambda:p.run(["docker","image","inspect",p.BASE_IMAGE],cwd=ROOT,capture=True))
    native_stage("build image",lambda:p.run(["docker","build","--pull=false","-t",TEST_IMAGE,"-f",str(ROOT/"apps/commerce_platform/Dockerfile"),
           str(ROOT/"apps/commerce_platform")],cwd=ROOT,capture=True))
    try:
        native_stage("start db/redis",lambda:test_compose("up","-d","--wait","--wait-timeout","180","mariadb","redis-cache","redis-queue",capture=True))
        native_stage("configure",lambda:test_compose("up","-d","configurator",capture=True))
        native_stage("wait configurator",lambda:test_compose("wait","configurator",capture=True))
        def configurator():
            cid=test_compose("ps","-a","-q","configurator",capture=True).stdout.strip()
            require(bool(cid) and p.run(["docker","inspect","-f","{{.State.ExitCode}}",cid],cwd=ROOT,capture=True).stdout.strip()=="0")
        native_stage("check configurator",configurator)
        native_stage("provision Site",lambda:test_compose("run","--rm","--no-deps","-T","-e","ADMIN_PASSWORD","provisioner",p.SITE,
                     env=dict(p.clean_env(),ADMIN_PASSWORD=secrets.token_hex(32)),capture=True))
        native_stage("enable tests",enable_native_tests)
        result=native_stage("run Frappe tests",lambda:test_compose("run","--rm","--no-deps","-T","backend","bench","--site",p.SITE,"run-tests",
                            "--app","commerce_platform",capture=True))
        def summary():
            combined=result.stdout+"\n"+result.stderr
            combined=re.sub(r"\x1b\[[0-9;]*m","",combined)
            match=re.search(r"Ran (\d+) tests?",combined)
            require(match is not None and int(match.group(1))>=3 and re.search(r"(?m)^OK\s*$",combined) is not None
                    and re.search(r"skipped=\d+",combined) is None)
            return match.group(1)
        count=native_stage("verify summary",summary)
    except BaseException:
        # Keep DB volumes and workspace; stop only this verified scratch project.
        try:
            native_stage("stop scratch",lambda:test_compose("down",capture=True))
        except NativeFailure:
            print("Scratch stop failed; inspect this scratch project locally.",flush=True)
        raise
    native_stage("stop scratch",lambda:test_compose("down",capture=True))
    return count+" native Frappe tests passed on fresh isolated DB; stopped, volumes preserved"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform-dir",type=Path,default=PARENT/"shopono-platform-dev/infrastructure/.platform-dev")
    parser.add_argument("--shop-dir",type=Path,default=PARENT/"shopono-shop-lab/infrastructure/.shop-lab")
    parser.add_argument("--native-tests",action="store_true",help="Create fresh isolated test DB and build lightweight app image")
    parser.add_argument("--native-retry",action="store_true",help="Use a new uniquely named scratch project; keep prior artifacts")
    parser.add_argument("--merchant-dir",type=Path)
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--sites",nargs=2)
    group.add_argument("--provision-pair",action="store_true",help="Create two new synthetic stores on a running Webshop baseline")
    parser.add_argument("--resume-job",help="With --provision-pair, reuse an explicitly identified successful synthetic A job")
    args=parser.parse_args()
    if args.resume_job and not args.provision_pair:
        parser.error("--resume-job requires --provision-pair")
    if args.native_retry and not args.native_tests:
        parser.error("--native-retry requires --native-tests")
    if bool(args.merchant_dir)!=bool(args.sites or args.provision_pair):
        parser.error("--merchant-dir requires --sites or --provision-pair")
    offline_ok=checked("Offline tests and native validators",lambda: (p.run(["bash","scripts/check.sh"],cwd=ROOT,capture=True), "check.sh passed")[1])
    platform_ok=checked("Platform model",lambda:verify_platform(args.platform_dir.resolve()))
    if platform_ok:
        app_ok=checked("Platform installed apps / scripts",lambda:platform_readonly(args.platform_dir.resolve()))
        ping_ok=checked("Platform HTTP ping",lambda:ping(p.SITE,p.PORT))
        guest_ok=checked("Platform anonymous access denied",guest_denied)
        platform_ok=app_ok and ping_ok and guest_ok
    else:
        record("Platform runtime","BLOCKED","Existing environment not verified")
    checked("Shop lab installed apps and routes",lambda:shop_readonly(args.shop_dir.resolve()))
    if args.native_tests and offline_ok:
        checked("Native Frappe lifecycle and role tests",lambda:native_tests(fresh=args.native_retry))
    elif args.native_tests:
        record("Native Frappe lifecycle and role tests","BLOCKED","Offline checks failed")
    else:
        record("Native Frappe lifecycle and role tests","SKIP","Pass --native-tests to run on a new isolated DB")
    if args.provision_pair and offline_ok and platform_ok:
        checked("Provision two stores and negative DB isolation",lambda:provision_pair(args.platform_dir,args.merchant_dir,args.resume_job))
    elif args.provision_pair:
        record("Provision two stores and negative DB isolation","BLOCKED","Platform or offline checks failed")
    elif args.sites:
        checked("Merchant database negative isolation",lambda:db_isolation(args.merchant_dir.resolve(),args.sites))
    else:
        record("Merchant database negative isolation","SKIP","Requires two existing synthetic Webshop Sites")
    print("===== A1 SAFE REPORT =====")
    print(json.dumps(REPORT,indent=2))
    print("No credentials or raw database records included. Native test artifacts are retained.")
    return int(any(r["status"] in ("FAIL","BLOCKED") for r in REPORT))

if __name__=="__main__":
    sys.exit(main())

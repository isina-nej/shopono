#!/usr/bin/env python3
"""Read-only application probes and zero-row cross-DB authorization checks for synthetic A1 sites."""
import argparse
import getpass
import http.client
import importlib.util
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlencode

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("a1",ROOT/"scripts/a1-acceptance.py")
a=importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
p=a.p
SITE=re.compile(r"a1-[0-9a-f]{10}-[ab]\.localhost\Z")
PROJECT="shopono-phase-zero"

# Statements have a false predicate and cannot change rows. Explicitly require
# SQL access denial, not generic failure. Run only on synthetic test Sites.
WRITE_PROBE=r"""
import json,re,sys
from pathlib import Path
import pymysql
root=Path("sites")
common=json.loads((root/"common_site_config.json").read_text())
def settings(site):
    c={**common,**json.loads((root/site/"site_config.json").read_text())}
    db=c["db_name"]
    user=c.get("db_user") or db
    if not re.fullmatch(r"[a-zA-Z0-9_]+",db) or user.lower()=="root":
        raise RuntimeError("Unexpected identity")
    return db,user,c
a,b=map(settings,sys.argv[1:3])
if a[0]==b[0] or a[1]==b[1]:
    raise RuntimeError("Shared database identity")
def deny(own,other):
    db,user,c=own
    conn=pymysql.connect(host=c["db_host"],port=int(c.get("db_port",3306)),user=user,
        password=c["db_password"],database=db,connect_timeout=8,read_timeout=8,write_timeout=8,autocommit=False)
    try:
        table=chr(96)+other[0]+chr(96)+"."+chr(96)+"tabDocType"+chr(96)
        with conn.cursor() as cur:
            cur.execute("SELECT DATABASE(), CURRENT_USER()")
            actual_db,actual_user=cur.fetchone()
            if actual_db!=db or actual_user.split("@",1)[0]!=user:
                raise RuntimeError("Identity mismatch")
            for sql in ("UPDATE "+table+" SET name=name WHERE 1=0",
                        "DELETE FROM "+table+" WHERE 1=0",
                        "INSERT INTO "+table+" (name) SELECT 'a1-probe' WHERE 1=0"):
                try:
                    cur.execute(sql)
                except pymysql.MySQLError as exc:
                    if exc.args[0] not in (1044,1142,1143):
                        raise
                else:
                    raise RuntimeError("Cross-database write permission unexpectedly allowed")
    finally:
        conn.rollback()
        conn.close()
deny(a,b)
deny(b,a)
print(json.dumps({"cross_zero_row_insert_update_delete_denied_both_directions":True}))
"""

def require(condition):
    if not condition:
        raise RuntimeError("Security acceptance condition failed")

def request(site,path,method="GET",fields=None,cookie=None):
    conn=http.client.HTTPConnection("127.0.0.1",8090,timeout=30)
    headers={"Host":site+":8090"}
    body=None
    if fields is not None:
        body=urlencode(fields)
        headers["Content-Type"]="application/x-www-form-urlencoded"
    if cookie:
        headers["Cookie"]=cookie
    try:
        conn.request(method,path,body=body,headers=headers)
        res=conn.getresponse()
        return res.status,res.read(1024*1024),res.getheaders()
    finally:
        conn.close()

def logged_user(site,sid):
    code,body,_=request(site,"/api/method/frappe.auth.get_logged_user",cookie=sid)
    if code in (401,403):
        return None
    require(code==200)
    user=json.loads(body).get("message")
    require(isinstance(user,str) and bool(user))
    return user

def login(site,user,password):
    require(user.lower() not in ("administrator","guest") and "@" in user)
    code,_,headers=request(site,"/api/method/login","POST",{"usr":user,"pwd":password})
    require(code==200)
    from http.cookies import SimpleCookie
    cookie=SimpleCookie()
    for key,value in headers:
        if key.lower()=="set-cookie":
            cookie.load(value)
    require("sid" in cookie and cookie["sid"].value not in ("","Guest"))
    sid="sid="+cookie["sid"].value
    require(logged_user(site,sid)==user)
    return sid

def session_check(sites):
    users=[]
    sessions=[]
    try:
        for i,site in enumerate(sites):
            user=input("Synthetic merchant email for "+site+": ").strip()
            require(user not in users)
            users.append(user)
            sessions.append(login(site,user,getpass.getpass("Merchant password: ")))
        for i in (0,1):
            require(logged_user(sites[1-i],sessions[i]) in (None,"Guest"))
        return "Own authenticated identity correct; replayed session denied on other Site"
    finally:
        # Best effort logout only from the original Site, not other tenants.
        for site,sid in zip(sites,sessions):
            try:
                request(site,"/api/method/logout","POST",{},sid)
            except Exception:
                pass

def storefront(work,sites):
    for site in sites:
        require(a.apps(work,PROJECT,site)=={"frappe","erpnext","payments","webshop","builder"})
        a.ping(site,8090)
        for route in ("/","/all-products"):
            code,_,_=request(site,route)
            require(code==200)
    return "Exact app inventory, ping, home and Webshop catalog return success on both Sites"

def write_check(work,sites):
    result=p.compose("exec","-T","backend","env/bin/python","-c",WRITE_PROBE,*sites,
                     cwd=work,project=PROJECT,capture=True,timeout=90)
    require(json.loads(result.stdout)=={"cross_zero_row_insert_update_delete_denied_both_directions":True})
    return "Cross INSERT/UPDATE/DELETE denied in both directions (zero-row statements; no row changes)"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--merchant-dir",type=Path,required=True)
    parser.add_argument("--sites",nargs=2,required=True)
    parser.add_argument("--sessions",action="store_true",help="Opt-in test using two distinct existing synthetic non-admin merchant users")
    args=parser.parse_args()
    require(len(set(args.sites))==2 and all(SITE.fullmatch(x) for x in args.sites))
    work=args.merchant_dir.resolve()
    p.validate_model(p.model(work,PROJECT),PROJECT,"shopono/commerce:16.61.0-1",8090)
    a.same_running_workdir(work,PROJECT)
    require(not a.safe_exec(work,PROJECT))
    results=[a.checked("Storefront smoke",lambda:storefront(work,args.sites)),
             a.checked("Read isolation",lambda:a.db_isolation(work,args.sites)),
             a.checked("Write isolation",lambda:write_check(work,args.sites))]
    if args.sessions:
        results.append(a.checked("Authenticated session isolation",lambda:session_check(args.sites)))
    else:
        a.record("Authenticated session isolation","SKIP","Requires two distinct non-admin synthetic merchant accounts")
    print("===== TENANT SECURITY SAFE REPORT =====")
    print(json.dumps(a.REPORT,indent=2))
    return int(not all(results))

if __name__=="__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print("Security probe stopped:",type(exc).__name__,file=sys.stderr)
        sys.exit(1)

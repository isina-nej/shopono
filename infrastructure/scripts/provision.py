#!/usr/bin/env python3
"""Privileged local operator job. Never expose through a public API."""
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BENCH = Path("/home/frappe/frappe-bench")
APPS = ("frappe", "erpnext", "payments", "webshop", "builder")
SITE_RE = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+localhost\Z")

def valid_site(site):
    return len(site) <= 253 and SITE_RE.fullmatch(site) is not None

def validate_password(value, label):
    if len(value) < 16 or value.startswith("change-this") or "\n" in value or "\r" in value:
        raise ValueError(label + " must be a non-placeholder password of at least 16 characters")

def installed(site):
    result = subprocess.run(["bench", "--site", site, "list-apps", "--format", "json"],
                            cwd=BENCH, check=True, text=True, capture_output=True)
    return set(json.loads(result.stdout)[site])

def provision(site, root, admin):
    if not valid_site(site):
        raise ValueError("Invalid local Site hostname")
    validate_password(root, "Database root password")
    validate_password(admin, "Administrator password")
    if root == admin:
        raise ValueError("Administrator password must differ from DB root password")
    sites = BENCH / "sites"
    with (sites / ".shopono-provision.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        directory = sites / site
        marker = directory / ".shopono-ready"
        if directory.is_symlink() or marker.is_symlink():
            raise ValueError("Unexpected Site symlink")
        if directory.exists():
            if os.environ.get("SHOPONO_REQUIRE_NEW") == "1":
                raise ValueError("Site already exists; refusing automatic adoption")
            if not marker.is_file() or not set(APPS).issubset(installed(site)):
                raise ValueError("Existing or incomplete Site; inspect and recover manually")
            print("Site already provisioned; unchanged:", site)
            return
        command = ["bench", "new-site", site, "--db-type", "mariadb",
                   "--db-host", "mariadb", "--db-port", "3306",
                   "--db-root-username", "root", "--db-root-password=" + root,
                   "--mariadb-user-host-login-scope", "%", "--admin-password=" + admin]
        for app in APPS[1:]:
            command.extend(["--install-app", app])
        subprocess.run(command, cwd=BENCH, check=True)
        if not set(APPS).issubset(installed(site)):
            raise ValueError("Site created but required apps are missing; not activated")
        marker.touch(mode=0o600, exist_ok=False)
        print("Provisioned and activated:", site)

if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("Expected one Site hostname")
        provision(sys.argv[1], os.environ.get("DB_ROOT_PASSWORD", ""), os.environ.get("ADMIN_PASSWORD", ""))
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        print("Provisioning failed:", "Bench command failed; inspect sanitized logs" if
              isinstance(exc, subprocess.CalledProcessError) else str(exc), file=sys.stderr)
        sys.exit(1)

#!/usr/bin/env python3
"""Build via pinned upstream frappe_docker; refuse moved application refs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def run(args, **kwargs):
    return subprocess.run(args, check=kwargs.pop('check', True), text=True, **kwargs)

def resolve_ref(entry):
    ref = entry["ref"]
    lines = run(["git", "ls-remote", "--exit-code", entry["url"], ref, ref + "^{}"],
                capture_output=True).stdout.splitlines()
    values = {line.split()[1]: line.split()[0] for line in lines}
    return values.get(ref + "^{}", values.get(ref))

def verify(lock):
    for entry in [lock["frappe"], *lock["apps"]]:
        if resolve_ref(entry) != entry["commit"]:
            raise RuntimeError("Upstream ref moved: " + entry["url"] + " " + entry["ref"] +
                               "; review compatibility and update lock deliberately")

def harden_download(containerfile):
    """Apply one reviewed local patch to the pinned upstream recipe."""
    original = "curl -fsSLO https://github.com/wkhtmltopdf/packaging/releases/download/$WKHTMLTOPDF_VERSION/$downloaded_file"
    replacement = "curl --retry 4 --retry-all-errors --retry-delay 2 --connect-timeout 30 --max-time 300 -fsSLO https://github.com/wkhtmltopdf/packaging/releases/download/$WKHTMLTOPDF_VERSION/$downloaded_file"
    if containerfile.count(original) != 1:
        raise RuntimeError("Pinned wkhtmltopdf download instruction changed; review builder patch")
    return containerfile.replace(original, replacement, 1)


def harden_python_downloads(containerfile, reuse_cache=False):
    """Tune only the pinned builder's bench init step, preserving TLS/index policy."""
    anchor = "RUN --mount=type=secret,id=apps_json,target=/opt/frappe/apps.json,uid=1000,gid=0"
    marker = '  : "${CACHE_BUST}" && '
    if containerfile.count(anchor) != 1 or containerfile.count(marker) != 1:
        raise RuntimeError("Pinned bench init instruction changed; review builder patch")
    settings = ("UV_HTTP_CONNECT_TIMEOUT=45 UV_HTTP_TIMEOUT=120 UV_HTTP_RETRIES=8 "
                "UV_CONCURRENT_DOWNLOADS=4 UV_CONCURRENT_BUILDS=2")
    if reuse_cache:
        mount = (" --mount=type=cache,id=shopono-uv-builder-v1,"
                 "target=/home/frappe/.cache/shopono-uv,uid=1000,gid=0,mode=0700,sharing=locked")
        containerfile = containerfile.replace(anchor, anchor + mount, 1)
        settings += " UV_CACHE_DIR=/home/frappe/.cache/shopono-uv UV_LINK_MODE=copy"
    return containerfile.replace(marker, "  export " + settings + " && " + "\\" + "\n" + marker, 1)


def cache_flags(reuse_cache):
    return [] if reuse_cache else ["--no-cache"]


LAB_IMAGE = "shopono/shop-lab:fb328208"
LAB_DIGEST = "84fb6c8e47ee5f0afa63ca5edda674b50997685a0c1fde01a093f5fb4a3ac11f"
WEB_IMAGE = "shopono/commerce:16.61.0-1"
LAB_COMPATIBLE_LOCK = {
    "https://github.com/frappe/frappe": "8b19f8c8e334b48e14ecee7231a1a98774c2ebd5",
    "https://github.com/frappe/erpnext": "d770a3a62e21113b61c0c9fb932ad5ee236b74ef",
    "https://github.com/frappe/payments": "b51f7a9887e1182d114598f0b8ab3ff06150ca0e",
    "https://github.com/frappe/webshop": "5d14c61f4a771587ebdc0b6a1fec2c8921cf60bf",
    "https://github.com/frappe/builder": "1ecc0a51c50efa68fd5d5c8a2cba5d903f927d30",
}

# This Dockerfile deliberately has no external syntax directive.
# Keep the already-built framework assets. Only build Webshop's two bundles.
LAB_DOCKERFILE = r"""FROM shopono/shop-lab:fb328208
USER frappe
WORKDIR /home/frappe/frappe-bench
ENV PATH=/home/frappe/.nvm/current/bin:$PATH
ENV UV_HTTP_CONNECT_TIMEOUT=45 UV_HTTP_TIMEOUT=120 UV_HTTP_RETRIES=8 UV_CONCURRENT_DOWNLOADS=4
COPY --chown=frappe:0 webshop apps/webshop
COPY --chown=frappe:0 asset-check.py /tmp/shopono-asset-check.py
RUN set -eu; \
    node --version; yarn --version; \
    test -d apps/frappe/node_modules; test -d assets; \
    test ! -e sites/assets; test ! -L sites/assets; \
    env/bin/python -m pip uninstall -y shop; \
    rm -rf apps/shop assets/shop; \
    uv pip install --no-deps --python env/bin/python -e apps/webshop; \
    printf 'frappe\nerpnext\npayments\nbuilder\nwebshop\n' > sites/apps.txt; \
    ln -s /home/frappe/frappe-bench/assets sites/assets; \
    ln -s /home/frappe/frappe-bench/apps/webshop/webshop/public assets/webshop; \
    env/bin/python /tmp/shopono-asset-check.py prepare; \
    cd apps/frappe; \
    FRAPPE_DOCKER_BUILD=1 CI=1 yarn run production --apps webshop; \
    cd /home/frappe/frappe-bench; \
    env/bin/python /tmp/shopono-asset-check.py verify; \
    rm sites/assets
"""

LAB_ASSET_CHECK = r"""import importlib.util
import json
from pathlib import Path
import sys

root = Path("/home/frappe/frappe-bench")
assets = root / "assets"
snapshot = Path("/tmp/shopono-prior-assets.json")
names = ("assets.json", "assets-rtl.json")
def load(name):
    p = assets / name
    return json.loads(p.read_text()) if p.is_file() else {}
def require(condition, message):
    if not condition:
        raise RuntimeError(message)

if sys.argv[1] == "prepare":
    old = {}
    require((assets / "assets.json").is_file(), "Missing framework asset manifest")
    for name in names:
        current = load(name)
        old[name] = {k:v for k,v in current.items()
                     if not (isinstance(v,str) and v.startswith("/assets/shop/"))}
        (assets / name).write_text(json.dumps(old[name], indent=2))
    snapshot.write_text(json.dumps(old))
elif sys.argv[1] == "verify":
    previous = json.loads(snapshot.read_text())
    for name in names:
        current = load(name)
        require(all(current.get(k)==v for k,v in previous[name].items()),
                "Existing framework asset manifest changed: "+name)
    # The normal Frappe esbuild task produces both LTR and RTL CSS.
    for name, key in (("assets.json", "web.bundle.js"),
                      ("assets.json", "webshop-web.bundle.css"),
                      ("assets-rtl.json", "rtl_webshop-web.bundle.css")):
        v = load(name).get(key, "")
        require(isinstance(v,str) and v.startswith("/assets/webshop/"),
                "Missing Webshop bundle mapping: "+key)
        file = root / v.lstrip("/")
        require(file.is_file() and file.stat().st_size>0, "Missing Webshop bundle file: "+key)
    require(importlib.util.find_spec("webshop") is not None, "Webshop not importable")
    require(importlib.util.find_spec("shop") is None, "Shop still importable")
    require({p.name for p in (root/"apps").iterdir() if p.is_dir()} ==
            {"frappe","erpnext","payments","builder","webshop"}, "Unexpected application directories")
    print("Webshop assets and app isolation verified")
else:
    raise RuntimeError("Unknown verification mode")
"""

def verify_lab_base():
    ids = run(["docker","image","ls","--no-trunc","--format","{{.ID}}",LAB_IMAGE],
              capture_output=True).stdout.split()
    if [x.removeprefix("sha256:") for x in ids] != [LAB_DIGEST]:
        raise RuntimeError("Local Shop Lab image differs from recorded manifest; review before reuse")


def build_from_lab(lock, tag):
    """Explicit local development fallback, not the canonical clean build."""
    if tag != WEB_IMAGE or {x["url"]:x["commit"] for x in [lock["frappe"], *lock["apps"]]} != LAB_COMPATIBLE_LOCK:
        raise RuntimeError("Local fallback is restricted to the Webshop merchant image")
    if run(["docker","image","inspect",tag],capture_output=True,check=False).returncode == 0:
        raise RuntimeError("Merchant image already exists; refusing to overwrite it")
    verify_lab_base()
    entry = next(x for x in lock["apps"] if x["url"]=="https://github.com/frappe/webshop")
    with tempfile.TemporaryDirectory(prefix="shopono-merchant-from-lab-") as tmp:
        work = Path(tmp)
        app = work/"webshop"
        run(["git","init","-q",str(app)])
        run(["git","-C",str(app),"fetch","--depth=1",entry["url"],entry["commit"]])
        run(["git","-C",str(app),"checkout","--detach","FETCH_HEAD"])
        if run(["git","-C",str(app),"rev-parse","HEAD"],capture_output=True).stdout.strip()!=entry["commit"]:
            raise RuntimeError("Unexpected Webshop checkout")
        import shutil
        shutil.rmtree(app/".git")
        (work/"Dockerfile").write_text(LAB_DOCKERFILE)
        (work/"asset-check.py").write_text(LAB_ASSET_CHECK)
        iid = work/"image-id"
        run(["docker","build","--pull=false","--iidfile",str(iid),str(work)])
        verify_lab_base()
        verify(lock)
        image_id = iid.read_text().strip()
        run(["docker","run","--rm","--pull=never","--network","none","--entrypoint","/bin/sh",
             image_id,"-c","cd /home/frappe/frappe-bench && env/bin/python /tmp/shopono-asset-check.py verify"])
        run(["docker","tag",image_id,tag])
        print("Built local development fallback",tag,image_id,"; Site provisioning still requires validation.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reuse-cache", action="store_true",
                        help="Reuse local BuildKit layers for a development retry")
    parser.add_argument("--from-shop-lab", action="store_true",
                        help="Build development merchant image from the verified local Shop Lab image")
    args = parser.parse_args()
    lock_bytes = (ROOT / "dependencies.lock.json").read_bytes()
    lock = json.loads(lock_bytes)
    manifest = json.loads((ROOT / "apps.json").read_text())
    if manifest != [{"url": x["url"], "branch": x["branch"]} for x in lock["apps"]]:
        raise RuntimeError("apps.json differs from dependency lock")
    if not (ROOT / ".env").is_file():
        raise RuntimeError("Run scripts/init-env.sh first")
    cfg = run(["docker", "compose", "--env-file", str(ROOT / ".env"),
               "-f", str(ROOT / "compose.yaml"), "config", "--format", "json"],
              capture_output=True)
    tag = json.loads(cfg.stdout)["services"]["backend"]["image"]
    verify(lock)
    if args.from_shop_lab:
        return build_from_lab(lock, tag)
    with tempfile.TemporaryDirectory(prefix="shopono-frappe-docker-") as tmp:
        run(["git", "init", "-q", tmp])
        run(["git", "-C", tmp, "fetch", "--depth=1", lock["upstream_build"]["url"],
             lock["upstream_build"]["commit"]])
        run(["git", "-C", tmp, "checkout", "--detach", "FETCH_HEAD"])
        revision = run(["git", "-C", tmp, "rev-parse", "HEAD"], capture_output=True).stdout.strip()
        if revision != lock["upstream_build"]["commit"]:
            raise RuntimeError("Unexpected upstream builder revision")
        containerfile = Path(tmp) / "images/custom/Containerfile"
        containerfile.write_text(harden_python_downloads(harden_download(containerfile.read_text()), args.reuse_cache))
        print("Using reviewed wkhtmltopdf/uv retry patches (TLS verification unchanged).", flush=True)
        if args.reuse_cache:
            print("Local BuildKit layers and uv package cache enabled.", flush=True)
        with tempfile.TemporaryDirectory(prefix="shopono-iid-") as iid_dir:
            iid = Path(iid_dir) / "image-id"
            run(["docker", "build", "--pull", *cache_flags(args.reuse_cache),
                 "--iidfile", str(iid), "--build-arg", "FRAPPE_BRANCH=" + lock["frappe"]["branch"],
                 "--build-arg", "CACHE_BUST=" + hashlib.sha256(lock_bytes).hexdigest(),
                 "--secret", "id=apps_json,src=" + str(ROOT / "apps.json"),
                 "-f", str(containerfile), tmp])
            verify(lock)
            image_id = iid.read_text().strip()
            run(["docker", "tag", image_id, tag])
            print("Built", tag, image_id, "; runtime validation still required.")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.CalledProcessError) as exc:
        print("Build failed:", type(exc).__name__ if isinstance(exc, subprocess.CalledProcessError) else str(exc),
              file=sys.stderr)
        sys.exit(1)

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
    return subprocess.run(args, check=True, text=True, **kwargs)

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reuse-cache", action="store_true",
                        help="Reuse local BuildKit layers for a development retry")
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

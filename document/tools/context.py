#!/usr/bin/env python3
"""Read-only local knowledge checker, task router and curated context exporter."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / "document/project-map.json"
ADAPTERS = {"AGENTS.md", "CLAUDE.md", "llms.txt", ".github/copilot-instructions.md"}

def knowledge_path(name):
    return name in ADAPTERS or name.startswith("document/")

def safe_file(name):
    path = ROOT / name
    if Path(name).is_absolute() or not path.resolve().is_relative_to(ROOT):
        raise ValueError(f"unsafe path: {name}")
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"not a regular file: {name}")
    return path

def git_inventory():
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    return {p.decode("utf-8") for p in raw.split(b"\0") if p}

def blob_sha(path):
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def check(m):
    errors = []
    tracked = git_inventory()
    source = m["source_files"]
    paths = [entry["path"] for entry in source]
    if len(set(paths)) != len(paths):
        errors.append("duplicate source inventory path")
    actual = {p for p in tracked if not knowledge_path(p)}
    for name in sorted(actual - set(paths)):
        errors.append(f"unmapped source: {name}")
    for name in sorted(set(paths) - actual):
        errors.append(f"mapped source not tracked: {name}")
    for entry in source:
        try:
            if blob_sha(safe_file(entry["path"])) != entry["blob_sha"]:
                errors.append(f"stale source fingerprint: {entry['path']}")
        except ValueError as exc:
            errors.append(str(exc))
    references = [m["entrypoint"]] + m["context_pack"]
    for route in m["task_routes"].values():
        references.extend(route)
    for name in set(references):
        try:
            safe_file(name)
        except ValueError as exc:
            errors.append(str(exc))
    for name in m["context_pack"]:
        if not knowledge_path(name) or not name.endswith((".md", ".json")):
            errors.append(f"pack path not approved: {name}")
    docs = sorted(p for p in tracked if knowledge_path(p) and p.endswith((".md", ".txt")))
    for name in docs:
        try:
            path = safe_file(name)
            content = path.read_text(encoding="utf-8")
            # Conventional inline Markdown links; external URLs and anchors are not fetched.
            for link in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", content):
                target = urlsplit(link)
                if target.scheme or target.netloc or not target.path:
                    continue
                dest = (path.parent / unquote(target.path)).resolve()
                if not dest.is_relative_to(ROOT) or not dest.exists():
                    errors.append(f"broken/unsafe link: {name} -> {link}")
        except (ValueError, OSError) as exc:
            errors.append(str(exc))
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--route", metavar="TASK")
    action.add_argument("--pack", action="store_true")
    args = parser.parse_args()
    m = json.loads(MAP.read_text(encoding="utf-8"))
    if m.get("schema_version") != 1:
        parser.error("unsupported project-map schema")
    if args.route:
        routes = m["task_routes"]
        if args.route not in routes:
            parser.error("unknown task; choose: " + ", ".join(sorted(routes)))
        print("\n".join(routes[args.route]))
        return 0
    errors = check(m)
    if errors:
        print("\n".join("ERROR: " + error for error in errors), file=sys.stderr)
        return 1
    if args.check:
        print(f"OK: {len(m['source_files'])} source files, {len(m['task_routes'])} routes, {len(m['context_pack'])} pack entries; links and fingerprints checked")
        return 0
    print("# Shopono curated context pack")
    print("Reviewed source: " + m["reviewed_source_commit"])
    for name in m["context_pack"]:
        print("\n---\n\n## File: " + name + "\n")
        print(safe_file(name).read_text(encoding="utf-8").rstrip())
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

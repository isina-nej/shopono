#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/.."
umask 077
python3 - <<'PY'
from pathlib import Path
import os
import secrets
data = Path(".env.example").read_text().replace("DB_ROOT_PASSWORD=\n", "DB_ROOT_PASSWORD=" + secrets.token_hex(32) + "\n")
try:
    fd = os.open(".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
except FileExistsError:
    raise SystemExit(".env already exists; not overwritten.")
with os.fdopen(fd, "w") as out:
    out.write(data)
print("Created private .env. Keep it outside version control.")
PY

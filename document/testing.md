# Verification and acceptance

Separate static checks from runtime checks. A successful docs check does not imply Shopono runs.

## Documentation checks (implemented tooling)
```bash
python3 document/tools/context.py --check
python3 document/tools/context.py --route infra
python3 document/tools/context.py --pack > /tmp/shopono-context.md
```
Check validates local link targets, task paths, source inventory and reviewed blob fingerprints. Export is allowlisted. No external Python dependencies.

## Static source checks (run after infrastructure changes)
```bash
bash -n infrastructure/scripts/create-site.sh
bash -n infrastructure/scripts/create-tenant.sh
cd infrastructure
docker compose --env-file .env config --quiet
```
Run Docker commands only with a valid local .env. Shell syntax and Compose parsing do not prove successful setup.

## Runtime gates (planned; disposable environment)
| Gate | Expected evidence |
|---|---|
| R1 | Custom image builds; exact app versions recorded |
| R2 | Configurator exits 0; required shared config keys correct |
| R3 | Platform Site and two tenant Sites created; distinct DBs and credentials |
| R4 | HTTP ping, static assets, WebSocket and worker job succeed |
| R5 | Webshop product -> cart -> test checkout -> order |
| R6 | Negative isolation tests for data, sessions, files and spoofed host |
| R7 | Independent backup and restore, migration rehearsal |
| R8 | Provisioning retry, duplicate request and cleanup behavior |

No runtime gate is marked passed until exact commands, environment, commit/image, outcome and relevant sanitized evidence are recorded. Use synthetic tenant data only.

## Test evidence template
Date; source commit; image digests/app versions; environment; command; expected result; actual result; PASS/FAIL/SKIPPED; artifact or sanitized log location; follow-up.

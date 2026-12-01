# Security and tenancy

Local implementation plus threat model; not a penetration-test certification.

Public browser -> local nginx -> Site context -> Site DB and files. Only loopback frontend is published; operator-only provisioner uses DB root while backend/workers do not receive it. Local Docker administrators can inspect container environments and command arguments, and are trusted. Never mount Docker socket into web application or expose provisioner as API.

| Threat | Phase-zero change | Remaining evidence |
|---|---|---|
| Host/header confusion | strict *.localhost host, readiness marker, overwrite Site header, strip forwarded host | real Frappe request and authenticated isolation |
| Cross-Site data | independent Bench new-site intended | prove distinct DB users/data, sessions and roles |
| Private file leaks | internal protected route, per-Site public lookup, active content attachment | authenticated private file access checks |
| Credential exposure | random private .env, operator-only root, password validation | production secret manager and credential rotation |
| Shell injection | strict hostname, argument arrays, no user-controlled shell | malicious inputs and end-to-end tests |
| Provisioning race | flock, no force, fail closed for incomplete Site | failure reconciliation and concurrency test |
| Resource exhaustion | readiness and restart policies | quotas, rate limits and job fairness |
| Payment replay | planned | signature/idempotency and amount/currency tests |
| Data loss | manual Bench backup wrapper | encrypted off-host copy, restore drill and schedule |
| Supply chain | verified app refs | image digest, package pinning and scanning |

Real Nginx tested against synthetic files and mock upstream: unknown Host and incomplete Site rejected, forged Site header overwritten, forwarded Host removed, original port preserved, protected external URL denied, Site-specific public files and shared assets returned, active SVG attachment. This does not prove complete tenant isolation or live Frappe authentication.

Never commit .env, site configs, keys, database dumps, backups or customer data. Do not paste expanded Compose configs. No public TLS or domain management implemented; loopback-only by design.

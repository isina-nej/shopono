# Security and tenancy

Status: threat model and acceptance requirements, not an audit certification.

## Trust boundaries
Public browser -> trusted reverse proxy -> Site-specific request/session -> Site database and file storage. Operator -> authenticated platform -> audited privileged provisioner. Provisioner credentials are isolated from public backend handlers. Shared Bench is not VM/container isolation per tenant.

| Threat | Control required | Acceptance evidence |
|---|---|---|
| Host/header tenant confusion | allow verified host mapping; overwrite inbound X-Frappe-Site-Name; reject unknown host | wrong-host and spoofed-header requests denied |
| Cross-tenant record access | Site DB users, tenant context, upstream authorization | distinct test data cannot be accessed across Sites |
| Private file leaks | Site-aware private file authorization, safe nginx mapping | anonymous/cross-site requests fail |
| Credential exposure | per-tenant random admin credentials, scoped DB provisioning, secret store | no secrets in Git, logs, packs or APIs |
| Shell injection | strict hostname validation, argument arrays, no user-controlled shell | invalid names rejected; jobs audited |
| Resource exhaustion | quotas, rate limits, job timeouts, monitoring | bounded load and fair queue tests |
| Payment replay | signature verification, idempotency, exact amount/currency | duplicate callback creates no duplicate payment |
| Data loss | encrypted off-host backup, restore drills, retention | independent Site restored in isolation |
| Operator abuse | least privilege, audited support grants, revocation | access and actions attributable |
| Supply chain | pinned refs, vulnerability review, trusted CI | reproducible image and checks |

At upstream Frappe version-16, frappe/app.py uses X-Frappe-Site-Name in Site resolution. Baseline Nginx does not explicitly overwrite that header. This is a risk requiring an authorized test, not a demonstrated exploit.

## Handling sensitive data
Never commit .env, private keys, live site configs, database dumps, backups, customer data or access tokens. Do not send expanded configs to AI. Read-only inspection first; no destructive restore/drop/migrate on live tenants without separate approval and recovery plan. Do not expose Docker socket or MariaDB root to public code.

# Commerce Platform

Native Frappe app v0.1.0: dedicated Frappe-only platform Site, three read-only DocTypes, two platform roles, Desk page Shopono Super Admin, request/retry API and transactional operator claim/finish/fail. No shell or Docker in web methods. Administrator is trusted; audit records are append-only for ordinary platform users, not tamper-proof against database administrators.

Local launch uses infrastructure/scripts/platform-dev.py. Do not install on merchant Sites. The dedicated Site is platform-dev.localhost, server scripts disabled. Provisioning targets the existing local phase-zero Webshop merchant stack through an explicit host-side operator command; Frappe Shop remains experimental. No public activation, suspension, subscription billing or production domain routing yet.

# Architecture — phase-zero local implementation

Reviewed source: `224b516146e41843f8ab2f9491e1dc95670f11da`. Topology is configured, not verified end-to-end.

## System context (target)
```mermaid
flowchart LR
  Merchant --> Shopono
  Shopper --> Shopono
  Operator --> Shopono
  Shopono -. planned .-> Payment
  Shopono -. planned .-> Shipping
```

## Current containers
```mermaid
flowchart TD
  Browser -->|127.0.0.1:8090| Edge[nginx in shared image]
  Edge -->|8000| Backend[Gunicorn]
  Edge -->|9000| WS[Socket.IO]
  Config[configurator one-shot] --> Sites[(sites-data)]
  Ops[provisioner ops profile] --> DB[(MariaDB)]
  Ops --> Sites
  Backend --> DB
  Backend --> Cache[(redis-cache)]
  Backend --> Queue[(redis-queue)]
  WS --> Queue
  Scheduler --> Queue
  Short[worker-short] --> Queue
  Long[worker-long] --> Queue
  Backend --> Sites
  Edge --> Sites
  Short --> DB
  Long --> DB
```

11 service definitions: nine long-running (mariadb, redis-cache, redis-queue, backend, websocket, frontend, scheduler, worker-short, worker-long) and configurator/provisioner one-shot. Shared image for all Frappe roles, with baked assets linked once by configurator. Configurator fails closed on legacy assets directories. DB and Redis readiness checks gate application startup. Backend and websocket use TCP probes; nginx has an internal health endpoint. Scheduler and worker functional health remains a runtime gate.

Default isolated Compose project shopono-phase-zero and port 8090. Loopback only. No DB, Redis, backend or websocket published ports. Persist DB, queue, sites and logs. A legacy cache volume name is retained for compatibility but cache persistence is disabled.

## Site request path
Validated local Host -> readiness marker -> static files or trusted Site header -> Frappe request -> Site DB. Inbound X-Frappe-Site-Name is replaced and X-Forwarded-Host stripped. Protected internal redirects not externally accessible. No production trust proxy, domain or TLS support yet.

## Target control plane (not implemented)
```mermaid
flowchart TD
  Edge --> Platform[Platform Site]
  Edge --> A[Merchant Site A]
  Edge --> B[Merchant Site B]
  Platform --> Registry[(Platform DB)]
  Platform -. validated jobs .-> Provisioner[Privileged provisioner]
  Provisioner -. lifecycle .-> A
  Provisioner -. lifecycle .-> B
  A --> DA[(DB A)]
  B --> DB[(DB B)]
```

The current provisioner is a manually invoked operator job, not a remote API. Shared Bench is not process-level or resource isolation. Separate deployment groups, domain registry, quotas, observability and public ingress are future work.

## Native platform MVP development topology
Separate Compose project at 8092, Frappe-only platform Site and own DB; separate phase-zero Webshop merchant stack at 8090; isolated experimental Shop Site at 8091. A local host operator is the only bridge between platform queued jobs and merchant provisioner. No cross-project DB/Redis volumes or HTTP shell. See [control plane](control-plane.md).

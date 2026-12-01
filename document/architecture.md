# Architecture — observed and target

Status: source-observed topology; runtime unverified. C4-inspired context and container views; no component implementation invented.

## System context (target)
```mermaid
flowchart LR
  Merchant[Merchant] --> Shopono[Shopono SaaS]
  Shopper[Shopper] --> Shopono
  Operator[Platform operator] --> Shopono
  Shopono -. future .-> Payment[Payment providers]
  Shopono -. future .-> Shipping[Shipping and SMS providers]
```

## Container topology (configured)
```mermaid
flowchart TD
  Browser -->|8089 default| Front[frontend: nginx 8080]
  Front -->|HTTP 8000| Back[backend: bench serve]
  Front -->|socket.io| WS[websocket: 9000]
  Init[configurator: one-shot] --> Sites[(sites-data)]
  Front --> Sites
  Back --> Sites
  WS --> Sites
  Back --> DB[(MariaDB 11.8)]
  Back --> Cache[(redis-cache)]
  Back --> Queue[(redis-queue)]
  WS --> Queue
  Scheduler --> Queue
  Short[worker-short] --> Queue
  Long[worker-long] --> Queue
  Scheduler --> Sites
  Short --> Sites
  Long --> Sites
  Short --> DB
  Long --> DB
```

| Service | Role / observations |
|---|---|
| mariadb | Shared DB server, persistent volume; individual Site databases created by Bench |
| redis-cache | Cache, no AOF |
| redis-queue | Queue and configured socketio Redis, AOF enabled |
| configurator | Writes shared site config; known fragile heredoc |
| backend | Development HTTP via bench serve on 8000 |
| frontend | Standalone nginx, 8080 mapped to HTTP_PORT |
| websocket | Node socketio, host port exposed |
| scheduler | bench schedule |
| worker-short | queues short,default |
| worker-long | queue long |

Shared named volumes: mariadb-data, redis-cache-data, redis-queue-data, sites-data, logs-data. Not all services mount all volumes; see Compose. No independent DB server per tenant is implied.

## Target logical boundaries
```mermaid
flowchart TD
  Edge[Trusted edge and domain routing] --> Platform[Platform Site: control plane]
  Edge --> StoreA[Store A Site]
  Edge --> StoreB[Store B Site]
  Platform --> Registry[(Platform DB)]
  Platform -. validated jobs .-> Provisioner[Privileged provisioner]
  Provisioner -. lifecycle .-> StoreA
  Provisioner -. lifecycle .-> StoreB
  StoreA --> A[(DB A)]
  StoreB --> B[(DB B)]
  Shared[Shared pinned Frappe application image] -. code .-> Platform
  Shared -. code .-> StoreA
  Shared -. code .-> StoreB
```

Tenant request flow: validate domain at edge, map to authorized Site, rewrite trusted site header, initialize Site-specific database/session, run business logic, return only authorized records. Current nginx does not implement all these controls.

Platform data is metadata only; business data stays in tenant Site. Shared workers/cache are not hard process isolation. Future deployment groups may distribute sites across Bench clusters; do not claim this exists.

## Key cross-cutting concerns
Tenant identity and routing; permission model; job isolation and idempotency; migration order; data ownership; backup/restore; observability; dependency compatibility. See [contracts](contracts.md), [security](security.md), [decisions](decisions.md).

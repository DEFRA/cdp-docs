# 🗂️ Frontend, backend, and database

**Use it when** data is stored and shown to users.

The standard CDP service: a frontend in the public zone calls a backend API in the protected zone, and the backend owns
a MongoDB database. This is the shape most services start from.

The split exists because long-term storage is only available in the protected zone, which can't be reached from the
internet. A frontend can't connect to MongoDB, so all reads and writes go through the backend.

## How it fits together

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    U(["icon:users User"]):::user
    API["icon:internet External API"]:::ext
    subgraph CDP["CDP environment"]
        direction LR
        ALB["icon:waf icon:alb WAF + ALB"]:::platform
        subgraph PZ["Public zone"]
            FE["icon:ecs-service Frontend"]:::fe
        end
        subgraph PRZ["Protected zone"]
            BLB["icon:waf icon:alb Internal ALB"]:::platform
            BE["icon:ecs-service Backend"]:::be
        end
        MONGO[("icon:mongodb MongoDB")]:::data
        PROXY["icon:ecs-service Squid proxy"]:::platform
    end
    U -->|"🔒"| ALB -->|"🔒"| FE
    FE -->|"🔒"| BLB -->|"🔒"| BE
    BE -->|"🔒 IAM auth"| MONGO
    BE -->|"🔒"| PROXY -->|"🔒"| API

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style CDP fill:#ffffff,stroke:#546e7a,stroke-width:2px
    style PZ fill:#f2fbfa,stroke:#00796b,stroke-dasharray:4
    style PRZ fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
```

## How it works on CDP

1. Create a Node.js frontend and a Node.js or .NET backend in the Portal.
1. Creating the backend also creates its own database in the shared MongoDB cluster. The credentials injected into the
   backend can only reach that database.
1. The frontend calls the backend on its internal URL. The call leaves the public cluster and comes back in through
   the internal load balancer and NGINX ingress of the protected zone.
1. If the backend refreshes data from an outside API, it calls out through the
   [outbound proxy](outbound-calls-via-proxy.md). The API's domain must be on the backend's proxy allow list.

## Things to know

- Default write concern is `majority` and default read preference is `secondary`. Override them in the connection
  string if a journey must read its own writes immediately.
- MongoDB is backed up hourly. If data is lost in production, the CDP team restores it. See
  [Get data back after a loss](../../build/operate/inspect-data.md#get-data-back-after-a-loss).
- Any CDP service in the same environment can call your backend by default. If that isn't acceptable, add
  [service-to-service authentication](service-to-service-authentication.md).
- Manage indexes from code at start-up rather than by hand.

## Build it

- [Use MongoDB](../../build/develop/use-mongodb.md)
- [Call other CDP services](../../build/develop/call-other-cdp-services.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Separate ingestion service](separate-ingestion-service.md)
- [Frontend session state](frontend-session-state.md)

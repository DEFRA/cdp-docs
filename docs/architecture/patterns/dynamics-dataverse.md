# 🔄 Dynamics and Dataverse

**Use it when** data must be kept in step with Dynamics 365.

Services that work alongside Dynamics 365 keep their own database on CDP and sync with Microsoft Dataverse in the
background. Dataverse isn't used as the service's main data store, because an internet-hosted API is far less
reliable than a database next to the service.

Each sync is started either by an event in the CDP service or by an event in Dataverse. Either way, the data moves
through calls to the Dataverse Web API.

## How it fits together

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    subgraph CDP["Protected zone"]
        BE["icon:ecs-service Backend"]:::be
        SYNC["icon:ecs-service Sync worker"]:::be
        API["icon:cognito icon:api-gateway API (optional)"]:::platform
        BLB["icon:waf icon:alb Internal ALB"]:::platform
    end
    MONGO[("icon:mongodb Data + outbox")]:::data
    subgraph MS["Microsoft cloud"]
        ENTRA["icon:microsoft Entra ID"]:::ext
        DV["icon:dynamics-365 Dataverse"]:::ext
    end
    ENTRA ~~~ DV
    BE -->|"🔒 1"| MONGO
    MONGO -->|"🔒 2"| SYNC
    SYNC -->|"🔒 3 token"| ENTRA
    SYNC -->|"🔒 4 upsert"| DV
    DV -.->|"🔒 webhook"| API
    API -.->|"🔒"| BLB -.->|"🔒"| SYNC

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style CDP fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
    style MS fill:#fffdf5,stroke:#f9a825,stroke-dasharray:4
```

## How it works on CDP

1. The service writes to its own MongoDB first, so users are never kept waiting on Dataverse.
1. Changes to sync are recorded in an outbox collection or on an SQS queue. Either gives you retries when Dataverse is
   unavailable. If the worker is a separate service, the backend publishes to a topic, and the worker's own queue
   subscribes to it.
1. A worker gets a token from Entra ID with an app registration, then calls the Dataverse Web API. Both calls go
   through the outbound proxy. Prefer
   [federated credentials](../../build/develop/sign-in-users.md#set-up-a-federated-credential) to a client secret. Add your Dataverse domain
   to the service's [proxy allow list](outbound-calls-via-proxy.md).
1. If Dataverse needs to start a sync, it calls a webhook on an API gateway endpoint protected by Cognito. The
   gateway passes the call to the worker through its internal load balancer.

## Things to know

- Prefer syncs started from the CDP side. A webhook from Dataverse adds a second auth mechanism and more to operate.
- Dataverse calls in from the internet, so a webhook needs a `PUBLIC` API. These exist only in `ext-test` and `prod`,
  so plan how you will test webhook-started syncs in non-production environments.
- For timer-based syncs, the next run fixing earlier failures may be enough. If so, you may not need an outbox.
- The worker can be part of the backend or a separate service. See [Long-running work](long-running-work.md).
- If staff only need a few extra screens, an [internal frontend](public-and-internal-frontends.md) may be simpler than
  Dynamics.

## Build it

- [Sign in users: federated credentials](../../build/develop/sign-in-users.md#set-up-a-federated-credential)
- [Call services outside CDP](../../build/develop/call-services-outside-cdp.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Dynamics Integration](../reference-architectures.md#g-dynamics-integration)
- [API gateway](api-gateway.md)

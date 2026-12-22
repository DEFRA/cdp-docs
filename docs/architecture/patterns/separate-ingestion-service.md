# 📥 Separate ingestion service

**Use it when** loading data from elsewhere needs to scale apart from serving it.

An extension of [Frontend, backend and database](frontend-backend-mongo.md). Fetching and transforming data from
elsewhere moves out of the backend that serves users and into its own backend service. Each service can then be scaled
and deployed on its own.

Choose this when ingestion is heavy, bursty or slow enough to affect the API users depend on. Don't split services
just because you can: each one is another thing to build, deploy and monitor.

## How it fits together

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    U(["icon:users User"]):::user
    SRC["icon:internet External data"]:::ext
    subgraph CDP["CDP environment"]
        direction LR
        ALB["icon:waf icon:alb WAF + ALB"]:::platform
        subgraph PZ["Public zone"]
            FE["icon:ecs-service Frontend"]:::fe
        end
        subgraph PRZ["Protected zone"]
            ING["icon:ecs-service Ingestion"]:::be
            T[/"icon:sns SNS topic"/]:::data
            Q[/"icon:sqs Backend's queue"/]:::data
            BLB["icon:waf icon:alb Internal ALB"]:::platform
            BE["icon:ecs-service Backend"]:::be
        end
        MONGO[("icon:mongodb MongoDB")]:::data
        PROXY["icon:ecs-service Squid proxy"]:::platform
    end
    U -->|"🔒"| ALB -->|"🔒"| FE -->|"🔒"| BLB -->|"🔒"| BE
    ING -->|"🔒 fetch"| PROXY -->|"🔒"| SRC
    ING -->|"🔒 write"| BLB
    ING -.->|"🔒 or publish"| T -.->|"🔒"| Q -.->|"🔒"| BE
    BE -->|"🔒"| MONGO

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

1. The ingestion service is a backend created in the Portal. It gets its own database, but it doesn't have to use it.
1. It calls the data source through the [outbound proxy](outbound-calls-via-proxy.md) and transforms the data.
1. It hands the data to the main backend, which stays the only owner of the data. It can do this in either of two ways:
   - call the backend's write API directly
   - publish to an SNS topic that the backend's own SQS queue subscribes to, which smooths out bursts. The ingestion
     service owns the topic, and the backend owns and manages the queue. Request both through the Portal
     ([SQS/SNS](../../build/develop/send-and-receive-messages.md)).

## Things to know

- Services can't read each other's databases. Pass data through an API or a topic.
- Two services never share a queue. Only the backend uses its queue, so the ingestion service can't send to it directly.
- If ingestion runs on a timer, see [Scheduled tasks](scheduled-tasks.md) to make sure only one instance runs it.
- Protect the write API so that only the ingestion service can call it. See
  [service-to-service authentication](service-to-service-authentication.md).

## Build it

- [Send and receive messages](../../build/develop/send-and-receive-messages.md)
- [Run scheduled jobs](../../build/develop/run-scheduled-jobs.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Publish and subscribe](publish-subscribe.md)

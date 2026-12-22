# 🪟 Public and internal frontends

**Use it when** staff review or manage what the public submits.

One backend serves two frontends. The public frontend is on the internet and signs users in with Defra ID. The internal
frontend is on the Defra network only and signs staff in with Entra ID. The backend owns the data and enforces what
each kind of user may do.

This fits any service where staff review, approve or manage what the public submits.

## How it fits together

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    PU(["icon:users Public"]):::user
    STAFF(["icon:office Defra network"]):::user
    DID["Defra ID"]:::ext
    ENTRA["icon:microsoft Entra ID"]:::ext
    subgraph CDP["CDP environment"]
        direction LR
        PUB_LB["icon:waf icon:alb Public ALB"]:::platform
        INT_LB["icon:waf icon:alb Internal ALB"]:::platform
        subgraph PZ["Public zone"]
            PFE["icon:ecs-service Frontend"]:::fe
            AFE["icon:ecs-service Admin"]:::fe
        end
        subgraph PRZ["Protected zone"]
            BLB["icon:waf icon:alb Internal ALB"]:::platform
            BE["icon:ecs-service Backend"]:::be
        end
        REDIS[("icon:redis Redis")]:::data
        MONGO[("icon:mongodb MongoDB")]:::data
    end
    PU -->|"🔒"| PUB_LB -->|"🔒"| PFE
    STAFF -->|"🔒"| INT_LB -->|"🔒"| AFE
    PFE -.-|"🔒 sign in"| DID
    AFE -.-|"🔒 sign in"| ENTRA
    PFE -->|"🔒"| REDIS
    AFE -->|"🔒"| REDIS
    PFE -->|"🔒 token"| BLB -->|"🔒"| BE
    AFE -->|"🔒 token"| BLB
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

1. Create two frontends and one backend in the Portal.
1. Request a [vanity URL](public-vanity-url.md) for the public frontend only. Without one, the internal frontend can
   only be reached from the Defra network.
1. The backend accepts tokens from both issuers and applies different rules to each. For example, a public user sees
   their own organisation's records while staff with the right Entra group can see all of them.

## Variations

- **Dynamics instead of an internal frontend.** If staff processes are complex, they can work in Dynamics 365. The
  backend then syncs data with Dataverse. See [Dynamics and Dataverse](dynamics-dataverse.md).
- **Separate admin backend.** If staff operations need different scaling or stricter isolation, give the admin frontend
  its own backend. It must still call the main backend's API for data, because services can't share a database.

## Things to know

- Treat the two frontends as separate applications, each with its own sign-in and sessions. Don't try to share a
  session between them.
- Never put admin pages behind a password on the public frontend. See [Build an admin service](../../build/operate/inspect-data.md#build-an-admin-service-for-routine-work).

## Build it

- [Sign in users](../../build/develop/sign-in-users.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Public users with Defra ID](public-users-defra-id.md)
- [Internal users with Entra ID](internal-users-entra-id.md)

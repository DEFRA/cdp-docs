# 🗺️ Reference architectures

These architectures show how CDP's building blocks fit together into whole services. Each one adds a single new
idea to the one before, so read them in order. Each is built from smaller **[patterns](#patterns)**, one for each
design concern, such as signing users in or running work in the background. Use the patterns when you need the
detail of one concern. Start with the simplest pattern that meets your needs, and add services
when a real requirement drives it: independent scaling, a separate team, or a separate domain.

All of these use standard CDP services and resources. Apart from the 🟡 and 🔴 items in
[Building blocks](building-blocks.md), your team can build every pattern here without the CDP team.

| | Architecture | Adds |
| --- | --- | --- |
| A | [Frontend only](#a-frontend-only) | A single interactive service with no stored data |
| B | [Frontend and backend](#b-frontend-and-backend) | Stored data, behind an API |
| C | [Split ingestion](#c-split-ingestion) | A second backend, a topic, and a queue, to scale work separately |
| D | [Internal and external users](#d-internal-and-external-users) | Two frontends sharing one backend, with different sign-in |
| E | [API for third parties](#e-api-for-third-parties) | A public API gateway, with no frontend |
| F | [File uploads](#f-file-uploads) | Virus-scanned uploads into S3 |
| G | [Dynamics integration](#g-dynamics-integration) | Event-driven sync with Dataverse |
| H | [A complete system](#h-a-complete-system) | Several backends, events, and storage together |

## A. Frontend only

A frontend with no database. All its data and logic live in the code, so it suits calculators, eligibility checkers,
and lookups whose data changes rarely enough to update with a release.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    U(["icon:users Public"]) -->|"🔒"| LB["icon:waf icon:alb Public ALB"] -->|"🔒"| FE["icon:ecs-service eligibility-checker"]
    FE -->|"🔒"| R[("icon:redis Redis")]

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class U user
    class FE fe
    class R data
    class LB platform
```

**Use when** the data changes slowly enough to ship with the code.
**Move on when** the data needs updating without a release: you need pattern B.

> [!NOTE]
> Purely static content isn't a good fit for CDP. Use a content management system or GOV.UK instead.

**Patterns:** [Frontend only](patterns/frontend-only.md), [Frontend session state](patterns/frontend-session-state.md), [Public website on a vanity URL](patterns/public-vanity-url.md).

## B. Frontend and backend

The most common shape. A backend owns the data and exposes an API; the frontend calls it. Here the backend also
refreshes its data from an external API on a schedule.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    U(["icon:users Public"]) -->|"🔒"| LB["icon:waf icon:alb Public ALB"] -->|"🔒"| FE["icon:ecs-service Frontend"]
    FE -->|"🔒"| R[("icon:redis Redis")]
    FE -->|"🔒"| BLB["icon:waf icon:alb Internal ALB"] -->|"🔒"| BE["icon:ecs-service Backend"]
    BE -->|"🔒"| DB[("icon:mongodb MongoDB")]
    BE -->|"🔒 scheduled"| X(["icon:internet External API"])

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class U user
    class FE fe
    class BE be
    class R,DB data
    class X ext
    class LB platform
    class BLB platform
```

**Design decisions that matter here:** the API contract between frontend and backend, the data model, and how the
scheduled job behaves when several instances run (it needs a lock).

**Patterns:** [Frontend, backend, and database](patterns/frontend-backend-mongo.md), [Scheduled tasks](patterns/scheduled-tasks.md), [Outbound calls through the proxy](patterns/outbound-calls-via-proxy.md).

## C. Split ingestion

The same service, with ingestion moved into its own backend. The ingestion service fetches and transforms external
data, then publishes it to a topic. The data backend reads it from its own queue, subscribed to that topic. Each can
now scale and deploy on its own.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    U(["icon:users Public"]) -->|"🔒"| LB["icon:waf icon:alb Public ALB"] -->|"🔒"| FE["icon:ecs-service Frontend"]
    FE -->|"🔒"| BLB["icon:waf icon:alb Internal ALB"] -->|"🔒"| BE["icon:ecs-service Backend"]
    BE -->|"🔒"| DB[("icon:mongodb MongoDB")]
    X(["icon:internet External API"]) -->|"🔒"| ING["icon:ecs-service Ingestion"]
    ING -->|"🔒"| T[/"icon:sns SNS topic"/] -->|"🔒"| Q[/"icon:sqs Backend's queue"/]
    Q -->|"🔒"| BE

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class U user
    class FE fe
    class BE,ING be
    class DB,T,Q data
    class X ext
    class LB platform
    class BLB platform
```

**Use when** ingestion is heavy, bursty, or owned separately. The queue smooths out bursts and retries failures;
failed messages go to a dead-letter queue you can redrive from the Portal.
**Design decisions that matter here:** message schema and versioning, idempotent consumers (standard queues can
deliver a message more than once), and what happens to dead-lettered messages.

> [!TIP]
> The ingestion service could call the backend's API directly instead of publishing. Choose the topic and queue when you need
> to absorb bursts or survive the backend being briefly unavailable.

**Patterns:** [Separate ingestion service](patterns/separate-ingestion-service.md), [Publish and subscribe](patterns/publish-subscribe.md), [Service-to-service authentication](patterns/service-to-service-authentication.md).

## D. Internal and external users

One backend serves two frontends: one for the public, signing in with Defra ID, and one for Defra staff, signing in
with Microsoft Entra ID. Only the public frontend is on the internet; the staff frontend is on the Defra network only.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 28, "subGraphTitleMargin": {"top": 4, "bottom": 22}}}}%%
flowchart TB
    PUB(["icon:users Public"]) -->|"🔒"| PLB["icon:waf icon:alb Public ALB"] -->|"🔒"| FEP
    STAFF(["icon:office Defra network"]) -->|"🔒"| ILB["icon:waf icon:alb Internal ALB"] -->|"🔒"| FEI
    DID(["Defra ID"]) <-.->|"🔒 sign-in"| FEP
    AAD(["icon:microsoft Entra ID"]) <-.->|"🔒 sign-in"| FEI
    subgraph PZ["Public zone"]
        FEP["icon:ecs-service Frontend"]
        FEI["icon:ecs-service Admin frontend"]
    end
    subgraph PR["Protected zone"]
        BLB["icon:waf icon:alb Internal ALB"] -->|"🔒"| BE["icon:ecs-service Backend"]
    end
    FEP -->|"🔒"| RP[("icon:redis Redis")]
    FEI -->|"🔒"| RI[("icon:redis Redis")]
    FEP -->|"🔒"| BLB
    FEI -->|"🔒"| BLB
    BE -->|"🔒"| DB[("icon:mongodb MongoDB")]

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class PUB,STAFF user
    class FEP,FEI fe
    class BE be
    class RP,RI,DB data
    class DID,AAD ext
    style PZ fill:#f2fbfa,stroke:#00796b,stroke-dasharray:4
    style PR fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
    class PLB,ILB platform
    class BLB platform
```

**Use when** staff need to review, approve, or correct what the public submits. The staff frontend is also where
your admin features live, since nobody can edit production data directly.
**Design decisions that matter here:** how the backend authorises each caller, since both frontends reach the same
API, and the roles staff need (Entra ID groups arrive in the sign-in token).

**Patterns:** [Public and internal frontends](patterns/public-and-internal-frontends.md), [Public users with Defra ID](patterns/public-users-defra-id.md), [Internal users with Entra ID](patterns/internal-users-entra-id.md).

## E. API for third parties

A backend exposed to systems outside Defra through a public API gateway, with no frontend. Third parties test against
`ext-test` and go live against `prod`.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    TP(["icon:internet Third party"]) -->|"🔒 1 token"| COG{{"icon:cognito Cognito"}}
    TP -->|"🔒 2 call"| GW{{"icon:waf icon:api-gateway Public API"}}
    GW -->|"🔒"| LB["icon:waf icon:alb Internal ALB"] -->|"🔒"| BE["icon:ecs-service Backend"]
    BE -->|"🔒"| DB[("icon:mongodb MongoDB")]
    BE -->|"🔒"| T[/"icon:sns SNS"/]

    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class BE be
    class DB,T data
    class COG,GW,LB platform
    class TP ext
```

**Use when** organisations outside Defra need to integrate with your service.
**Design decisions that matter here:** the published API contract and how you version it, rate limits, and how you
onboard and identify each client. Public APIs exist only in `ext-test` and `prod`; non-production environments get a private
API. You can't change an API between private and public in place: it becomes a new API with a new name.

**Patterns:** [API gateway](patterns/api-gateway.md), [Machine clients with Cognito](patterns/machine-clients-cognito.md).

## F. File uploads

Files reach your service or bucket only after a virus scan. The browser posts the file to CDP Uploader through your
frontend's own address; the uploader scans it, and only clean files land in your bucket.

```mermaid
sequenceDiagram
    box rgb(250,250,250)
    participant User as icon:users User
    end
    box rgb(236,239,241)
    participant LB as icon:alb Public ALB
    end
    box rgb(224,242,241)
    participant FE as icon:ecs-service Frontend
    end
    box rgb(236,239,241)
    participant UP as icon:ecs-service CDP Uploader
    end
    box rgb(243,229,245)
    participant S3 as icon:s3 Your bucket
    end
    Note over User,S3: 🔒 TLS on every call

    FE->>UP: Start upload
    UP-->>FE: Upload URL
    User->>LB: Post file
    LB->>UP: Post file
    UP-->>User: Redirect
    UP->>UP: Virus scan
    alt File is clean
        UP->>S3: Store file
        UP-->>FE: Callback: ready
    else Virus found
        UP-->>FE: Callback: rejected
    end
```

**Design decisions that matter here:** what the user sees while scanning runs, whether to use the callback or poll
for status, and which service reads the file from S3 afterwards.

**Patterns:** [File upload](patterns/file-upload.md).

## G. Dynamics integration

Many Defra services sync data with Microsoft Dynamics through the Dataverse API. The usual pattern is event-driven:
your service publishes an event to a topic, and an integration backend reads it from its own queue and calls Dataverse
through the proxy.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    U(["icon:users Public"]) -->|"🔒"| LB["icon:waf icon:alb Public ALB"] -->|"🔒"| FE["icon:ecs-service Frontend"]
    FE -->|"🔒"| BLB["icon:waf icon:alb Internal ALB"] -->|"🔒"| BE["icon:ecs-service Backend"]
    BE -->|"🔒"| DB[("icon:mongodb MongoDB")]
    BE -->|"🔒"| T[/"icon:sns SNS topic"/] -->|"🔒"| Q[/"icon:sqs Sync queue"/]
    Q -->|"🔒"| SYNC["icon:ecs-service Sync service"]
    SYNC -->|"🔒 OAuth"| DV(["icon:dynamics-365 Dataverse"])

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef user fill:#fafafa,stroke:#616161,color:#212121
    class U user
    class FE fe
    class BE,SYNC be
    class DB,T,Q data
    class DV ext
    class LB,BLB platform
```

The sync service signs in with an Entra ID app registration. Use
[federated credentials](../build/develop/sign-in-users.md#set-up-a-federated-credential) so
it doesn't need a stored client secret.

> [!TIP]
> Before adding Dynamics, check whether you need it. If staff only need to review and update submissions, an admin
> frontend (pattern D) is simpler and removes the sync entirely.

**Patterns:** [Dynamics and Dataverse](patterns/dynamics-dataverse.md), [Long-running work](patterns/long-running-work.md).

## H. A complete system

The CDP Portal itself runs on CDP, built with the same templates and patterns available to every team. It combines
most of the patterns above.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    STAFF(["icon:office Defra network"]) -->|"🔒"| LB["icon:waf icon:alb Internal ALB"] -->|"🔒"| FE["icon:ecs-service Portal frontend"]
    AAD(["icon:microsoft Entra ID"]) <-.->|"🔒 sign-in"| FE
    FE -->|"🔒"| R[("icon:redis Redis")]
    subgraph PR["Protected zone"]
        BLB["icon:waf icon:alb Internal ALB"]
        B1["icon:ecs-service Backend A"]
        B2["icon:ecs-service Backend B"]
        B3["icon:ecs-service Backend C"]
        BLB <-->|"🔒"| B1
        BLB <-->|"🔒"| B2
        BLB <-->|"🔒"| B3
    end
    FE -->|"🔒"| BLB
    B1 -->|"🔒"| D1[("icon:mongodb A")]
    B2 -->|"🔒"| D2[("icon:mongodb B")]
    B3 -->|"🔒"| D3[("icon:mongodb C")]
    PR <-->|"🔒"| USES
    subgraph USES["Used by the backends"]
        direction LR
        Q[/"icon:sns icon:sqs Events"/]
        S3[("icon:s3 S3")]
        X(["icon:internet Internet"])
    end

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class STAFF user
    class FE fe
    class B1,B2,B3 be
    class R,D1,D2,D3,Q,S3 data
    class AAD,X ext
    style USES fill:#ffffff,stroke:#616161,stroke-dasharray:4
    style PR fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
    class LB platform
    class BLB platform
```

Each backend owns its own database, and all data moves between them through API calls. The Portal also uses queues
and topics to track events in external systems, stores files in S3, and makes authenticated calls out to internet
services.

**Patterns:** most of them, including [Internal users with Entra ID](patterns/internal-users-entra-id.md), [Publish and subscribe](patterns/publish-subscribe.md), and [Outbound calls through the proxy](patterns/outbound-calls-via-proxy.md).

<!-- VERIFY: the source describes the Portal's three backends generically. Name them, and show which ones use the
queues, topics, and S3, if the CDP team is happy to publish that. -->

## Patterns

Each pattern solves one design concern on CDP, with a diagram, how it works, and what to watch for. Most services
combine several. They're starting points, not mandatory designs.

### Core service shapes

| Pattern | Use it when |
| --- | --- |
| [🖥️ Frontend only](patterns/frontend-only.md) | Calculators, checkers, and other services with no stored data |
| [🗂️ Frontend, backend, and database](patterns/frontend-backend-mongo.md) | Data is stored and shown to users |
| [📥 Separate ingestion service](patterns/separate-ingestion-service.md) | Loading data from elsewhere needs to scale apart from serving it |
| [🍪 Frontend session state](patterns/frontend-session-state.md) | Multi-page journeys need to hold answers before they're submitted |

### Users and authentication

| Pattern | Use it when |
| --- | --- |
| [👤 Public users with Defra ID](patterns/public-users-defra-id.md) | Members of the public or businesses sign in |
| [🏢 Internal users with Entra ID](patterns/internal-users-entra-id.md) | Defra staff sign in to an internal tool |
| [🪟 Public and internal frontends](patterns/public-and-internal-frontends.md) | Staff review or manage what the public submits |
| [🔐 Service-to-service authentication](patterns/service-to-service-authentication.md) | A backend must only accept calls from services it trusts |
| [🔌 Machine clients with Cognito](patterns/machine-clients-cognito.md) | Systems outside CDP call your API without a user |

### Asynchronous work and data

| Pattern | Use it when |
| --- | --- |
| [📣 Publish and subscribe](patterns/publish-subscribe.md) | Several services react to the same event |
| [⏳ Long-running work](patterns/long-running-work.md) | A request starts work that takes longer than an HTTP response |
| [🗓️ Scheduled tasks](patterns/scheduled-tasks.md) | Work runs on a timer, and only one instance should run it |
| [📤 File upload](patterns/file-upload.md) | Users or other systems send you files |
| [🗃️ Relational database](patterns/relational-database.md) | You have an approved need for PostgreSQL, such as PostGIS |

### Integration and the edge

| Pattern | Use it when |
| --- | --- |
| [🚦 Outbound calls through the proxy](patterns/outbound-calls-via-proxy.md) | Your service calls anything outside CDP |
| [🏷️ Public website on a vanity URL](patterns/public-vanity-url.md) | A frontend goes live on the internet |
| [🛂 API gateway](patterns/api-gateway.md) | Systems outside CDP call a backend directly |
| [🔄 Dynamics and Dataverse](patterns/dynamics-dataverse.md) | Data must be kept in step with Dynamics 365 |
| [✨ Generative AI with Bedrock](patterns/bedrock-ai.md) | You have an approved need to call a foundation model |

### How to read the pattern diagrams

- Colours show who builds what: frontends you build are green, backends you build are blue, data stores are purple,
  platform components CDP provides are grey, and systems outside CDP are yellow.
- The **public zone** holds frontends, which can use Redis but not MongoDB. The **protected zone** holds backends,
  which can use MongoDB but not Redis. The databases and Redis themselves sit outside both zones.
- A padlock (🔒) on an arrow means the connection is encrypted with TLS.
- Every call to something outside CDP goes through the
  [outbound proxy](patterns/outbound-calls-via-proxy.md). Most diagrams leave it out, to stay readable.
- A call from one CDP service to another goes through the internal load balancer in front of the service it calls, then
  the NGINX ingress. Most diagrams leave out the ingress, and sequence diagrams draw the call as a direct arrow.

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Your next page:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🏛️ [Architecture](README.md) | [When the answer is no](when-the-answer-is-no.md) | **[Architecture checklist](architecture-checklist.md)** |

🏠 [Start here](../README.md)

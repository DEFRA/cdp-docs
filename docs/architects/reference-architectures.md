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
| C | [Split ingestion](#c-split-ingestion) | A second backend and a queue, to scale work separately |
| D | [Internal and external users](#d-internal-and-external-users) | Two frontends sharing one backend, with different sign-in |
| E | [API for third parties](#e-api-for-third-parties) | A public API gateway, with no frontend |
| F | [File uploads](#f-file-uploads) | Virus-scanned uploads into S3 |
| G | [Dynamics integration](#g-dynamics-integration) | Event-driven sync with Dataverse |
| H | [A complete system](#h-a-complete-system) | Several backends, events, and storage together |

## A. Frontend only

A frontend with no database. All its data and logic live in the code, so it suits calculators, eligibility checkers,
and lookups whose data changes rarely enough to update with a release.

```mermaid
flowchart LR
    U(["👤 Public user"]) --> FE["eligibility-checker-frontend"]
    FE --> R[("Redis<br/>journey state")]

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    class U user
    class FE fe
    class R data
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
flowchart LR
    U(["👤 Public user"]) --> FE["find-a-site-frontend"]
    FE --> R[("Redis")]
    FE -- "REST" --> BE["find-a-site-backend"]
    BE --> DB[("MongoDB")]
    BE -- "scheduled pull,<br/>via proxy" --> X(["External data API"])

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class U user
    class FE fe
    class BE be
    class R,DB data
    class X ext
```

**Design decisions that matter here:** the API contract between frontend and backend, the data model, and how the
scheduled job behaves when several instances run (it needs a lock).

**Patterns:** [Frontend, backend, and database](patterns/frontend-backend-mongo.md), [Scheduled tasks](patterns/scheduled-tasks.md), [Outbound calls through the proxy](patterns/outbound-calls-via-proxy.md).

## C. Split ingestion

The same service, with ingestion moved into its own backend. The ingestion service fetches and transforms external
data, then hands it to the data backend through a queue. Each can now scale and deploy on its own.

```mermaid
flowchart LR
    U(["👤 Public user"]) --> FE["find-a-site-frontend"]
    FE --> BE["find-a-site-backend"]
    BE --> DB[("MongoDB")]
    X(["External data API"]) --> ING["find-a-site-ingestion"]
    ING -- "publish" --> Q[/"site-updates<br/>queue"/]
    Q -- "consume" --> BE

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class U user
    class FE fe
    class BE,ING be
    class DB,Q data
    class X ext
```

**Use when** ingestion is heavy, bursty, or owned separately. The queue smooths out bursts and retries failures;
failed messages go to a dead-letter queue you can redrive from the Portal.
**Design decisions that matter here:** message schema and versioning, idempotent consumers (standard queues can
deliver a message more than once), and what happens to dead-lettered messages.

> [!TIP]
> The ingestion service could call the backend's API directly instead of using a queue. Choose the queue when you need
> to absorb bursts or survive the backend being briefly unavailable.

**Patterns:** [Separate ingestion service](patterns/separate-ingestion-service.md), [Publish and subscribe](patterns/publish-subscribe.md), [Service-to-service authentication](patterns/service-to-service-authentication.md).

## D. Internal and external users

One backend serves two frontends: one for the public, signing in with Defra ID, and one for Defra staff, signing in
with Microsoft Entra ID. Only the public frontend is on the internet; the staff frontend is on the Defra network only.

```mermaid
flowchart TB
    PUB(["👤 Public user<br/><i>internet</i>"]) --> FEP
    STAFF(["👤 Defra staff<br/><i>Defra network</i>"]) --> FEI
    DID(["Defra ID"]) <-. "sign-in" .-> FEP
    AAD(["Microsoft Entra ID"]) <-. "sign-in" .-> FEI

    subgraph PZ["Public zone"]
        FEP["booking-frontend"]
        FEI["booking-admin-frontend"]
    end
    subgraph PR["Protected zone"]
        BE["booking-backend"]
    end

    FEP --> RP[("Redis")]
    FEI --> RI[("Redis")]
    FEP --> BE
    FEI --> BE
    BE --> DB[("MongoDB")]

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class PUB,STAFF user
    class FEP,FEI fe
    class BE be
    class RP,RI,DB data
    class DID,AAD ext
    style PZ fill:#f2fbfa,stroke:#00796b,stroke-dasharray:4
    style PR fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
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
flowchart LR
    TP(["🏢 Third-party system"]) -- "1 get token" --> COG{{"Cognito<br/>client credentials"}}
    TP -- "2 call with token" --> GW{{"Public API gateway<br/>WAF"}}
    GW --> BE["waste-tracking-api"]
    BE --> DB[("MongoDB")]
    BE -- "publish" --> T[/"waste-events<br/>topic"/]

    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class BE be
    class DB,T data
    class COG,GW platform
    class TP ext
```

**Use when** organisations outside Defra need to integrate with your service.
**Design decisions that matter here:** the published API contract and how you version it, rate limits, and how you
onboard and identify each client. Public APIs exist only in `ext-test` and `prod`; lower environments get a private
API. You can't change an API between private and public in place: it becomes a new API with a new name.

**Patterns:** [API gateway](patterns/api-gateway.md), [Machine clients with Cognito](patterns/machine-clients-cognito.md).

## F. File uploads

Files reach your service or bucket only after a virus scan. The browser posts the file to CDP Uploader through your
frontend's own address; the uploader scans it, and only clean files land in your bucket.

```mermaid
sequenceDiagram
    box rgb(250,250,250)
    actor User as 👤 User
    end
    box rgb(224,242,241)
    participant FE as Your frontend
    end
    box rgb(236,239,241)
    participant UP as CDP Uploader
    end
    box rgb(243,229,245)
    participant S3 as Your S3 bucket
    end

    FE->>UP: Start upload (bucket, redirect, callback)
    UP-->>FE: Upload URL
    User->>UP: Post file to /upload-and-scan/...
    UP-->>User: Redirect back to your frontend
    UP->>UP: Virus scan
    alt File is clean
        UP->>S3: Store file
        UP-->>FE: Callback: ready
    else Virus found
        UP-->>FE: Callback: rejected, file deleted
    end
```

**Design decisions that matter here:** what the user sees while scanning runs, whether to use the callback or poll
for status, and which service reads the file from S3 afterwards.

**Patterns:** [File upload](patterns/file-upload.md).

## G. Dynamics integration

Many Defra services sync data with Microsoft Dynamics through the Dataverse API. The usual pattern is event-driven:
your service publishes an event, and an integration backend calls Dataverse through the proxy.

```mermaid
flowchart LR
    FE["application-frontend"] --> BE["application-backend"]
    BE --> DB[("MongoDB")]
    BE -- "application<br/>submitted" --> Q[/"applications<br/>queue"/]
    Q --> SYNC["dynamics-sync"]
    SYNC -- "OAuth, via proxy" --> DV(["Dataverse API"])
    DV --> DYN(["Dynamics 365"])

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class FE fe
    class BE,SYNC be
    class DB,Q data
    class DV,DYN ext
```

The sync service signs in with an Entra ID app registration. Use
[federated credentials](../engineers/build/sign-in-users.md#set-up-a-federated-credential) so
it doesn't need a stored client secret.

> [!TIP]
> Before adding Dynamics, check whether you need it. If staff only need to review and update submissions, an admin
> frontend (pattern D) is simpler and removes the sync entirely.

**Patterns:** [Dynamics and Dataverse](patterns/dynamics-dataverse.md), [Long-running work](patterns/long-running-work.md).

## H. A complete system

The CDP Portal itself runs on CDP, built with the same templates and patterns available to every team. It combines
most of the patterns above.

```mermaid
flowchart LR
    STAFF(["👤 Defra staff"]) --> FE["portal-frontend"]
    AAD(["Microsoft Entra ID"]) <-. "sign-in" .-> FE
    FE --> R[("Redis")]

    subgraph PR["Protected zone"]
        B1["backend A"] --> D1[("MongoDB A")]
        B2["backend B"] --> D2[("MongoDB B")]
        B3["backend C"] --> D3[("MongoDB C")]
        B1 <--> B2
        B2 <--> B3
    end

    FE --> B1
    FE --> B2
    FE --> B3
    PR <-- "events" --> Q[/"Queues and topics"/]
    PR --> S3[("S3 buckets")]
    PR <-- "API calls and<br/>callbacks, via proxy" --> X(["Internet services"])

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class STAFF user
    class FE fe
    class B1,B2,B3 be
    class R,D1,D2,D3,Q,S3 data
    class AAD,X ext
    style PR fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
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
  which can use MongoDB but not Redis.
- Every call to something outside CDP goes through the
  [outbound proxy](patterns/outbound-calls-via-proxy.md). Most diagrams leave it out, to stay readable.
- A call from one CDP service to another leaves its cluster and comes back in through an internal load balancer and
  the NGINX ingress. The diagrams draw it as a direct arrow.

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Your next page:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🏛️ [Architects](README.md) | [When the answer is no](when-the-answer-is-no.md) | **[Architecture checklist](architecture-checklist.md)** |

🏠 [Start here](../README.md)

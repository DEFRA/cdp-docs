# 📐 Design rules

CDP's fixed infrastructure comes with a small set of rules. Each one closes off an infrastructure choice, and each
one has a direct consequence for your software design. Design with them from the start: they're checked at the
[platform readiness review](../onboarding/going-live.md), and some can't be worked around later. None of them is relaxed for one
service: see [When the answer is no](when-the-answer-is-no.md).

> [!TIP]
> Most of these rules are good microservice practice anyway. If your design already follows twelve-factor and
> domain-driven principles, CDP will feel natural.

## Data

> [!CAUTION]
> **One database belongs to exactly one service.** No other service can read or write it, and a service can't create
> databases outside the one it's given.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    A["icon:ecs-service Orders"] -->|"🔒"| ADB[("icon:mongodb Orders data")]
    B["icon:ecs-service Payments"] -->|"🔒"| BDB[("icon:mongodb Payments data")]
    B -->|"🔒 ✅ API or event"| A
    B -.->|"❌ direct access"| ADB

    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    class A,B be
    class ADB,BDB data
    linkStyle 3 stroke:#c62828,stroke-width:2px
```

| Rule | What it means for your design |
| --- | --- |
| One database per service | Draw service boundaries around data ownership. Share data through APIs or events, never a shared database |
| Frontends can't use MongoDB or PostgreSQL | Frontends hold no long-term data. Every write goes through a backend API |
| Backends can't use Redis | Session and journey state lives in the frontend's Redis. Backends are stateless between requests |
| Redis has no backups | Only put data in Redis that you can afford to lose. A user may have to restart a journey |
| No analytics or reporting against live databases | Expose data for reporting through an API or events into a separate store. Your database schema stays private |
| Schema changes must work with old and new versions | Use expand-and-contract migrations, because deployments roll out gradually |

## Services and scaling

| Rule | What it means for your design |
| --- | --- |
| Every service can run as several instances | Keep services stateless. Anything shared lives in a database, Redis, or S3 |
| Instances can be replaced at any time | Handle shutdown cleanly. Don't rely on local disk or in-memory caches surviving |
| Scheduled work runs inside a service | Use a scheduler library with a lock, so only one instance runs each job |
| Each service deploys independently | Version your APIs and events. Every change must be backwards compatible with the services already running |
| One container per service, Linux x86 | Split work into separate services, not extra processes or containers |
| Long-running work blocks Node.js | Move heavy processing off the request path: publish to a topic, and have a worker service read from its own queue |

## Integration

| Rule | What it means for your design |
| --- | --- |
| All outbound traffic goes through the proxy, and is blocked by default | List every external dependency in your design. Each domain must be added to the service's allow list |
| Service-to-service calls go through the load balancer | Expect network latency and failure between services. Use timeouts, retries, and idempotent operations |
| Any service in an environment can call your backend by default | Authenticate callers when the data needs it, for example with service-to-service tokens |
| Files must be virus-scanned before reaching your service | Accept uploads through CDP Uploader, which scans them and then puts them in your S3 bucket |
| Secrets can't be shared between services | If two services need the same credential, each stores its own copy. Prefer a token-based design |

## Security and operations

> [!CAUTION]
> **Nobody has routine access to production data**, including database administrators. See
> [Database red lines](../build/reference/database-red-lines.md) for every database rule, and what to do instead.

| Rule | What it means for your design |
| --- | --- |
| No routine production data access | Design an admin service, or admin features, for every routine task: correcting data, toggling flags, running reports |
| Personal data stays in production | Plan test data for non-production environments. Don't design processes that copy live data down |
| Logs are visible across Defra | Never log personal data. Record sensitive events with the audit library instead |
| Logs go to stdout in Elastic Common Schema | Use the template's logger. Agree log fields and correlation IDs across your services |
| Configuration comes from environment variables | Keep environment differences in configuration, not code |
| The platform health check only checks the container is alive | Design your own health signals and alerts for what "working" means |
| No technical gate on production deployment | Your team's change control and approvals still apply. Make releases small and frequent |

## What to record in your design

For each service in your architecture, record:

- its zone (public or protected) and template
- the data it owns, and its data store
- the APIs it exposes, and who calls them
- the events it publishes and consumes
- every external domain it calls through the proxy
- how users and calling services are authenticated
- how it's administered in production without data access

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Pick the row for the section you're reading:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 💻 [Build](../build/README.md) | [Build path](../build/README.md) | **[Platform requirements](../build/platform-requirements.md)** |
| 🏛️ [Architecture](README.md) | [Building blocks](building-blocks.md) | **[When the answer is no](when-the-answer-is-no.md)** |

🏠 [Start here](../README.md)

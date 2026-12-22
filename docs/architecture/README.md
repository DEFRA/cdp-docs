# 🏛️ Architecture

On most hosting platforms, an architect spends much of their time on infrastructure: networks, compute, load
balancers, certificates, logging stacks, and backup schedules. **On CDP, the platform has already made those
decisions.** Every service gets the same, approved infrastructure, so your design effort goes into the software:
how the service is decomposed, who owns which data, how services talk to each other, and how they fail.

> [!IMPORTANT]
> **The shift:** stop asking "what infrastructure does this service need?" Start asking "what are the right service
> boundaries, data ownership, and integration patterns for this domain?" CDP answers the first question the same way
> for every service.
<!-- -->
> [!WARNING]
> **The infrastructure decisions CDP takes away aren't yours to take back.** CDP doesn't make exceptions for one
> service's design. New capabilities are added for every team, when many teams need them. See
> [When the answer is no](when-the-answer-is-no.md).

## What changes for you

| You no longer design | You still design |
| --- | --- |
| VPCs, subnets, and routing | Service boundaries and decomposition |
| Compute, clusters, and scaling groups | Data ownership: which service owns which data |
| Load balancers, TLS, and certificates | API contracts between services |
| WAF and DDoS protection | Sync versus async integration, and event design |
| Logging, metrics, and alerting stacks | What to log, measure, and alert on |
| Database hosting, patching, and backups | Data models and schema evolution |
| CI/CD pipelines and deployment tooling | Authentication and authorisation design |
| Environments and promotion mechanics | Resilience: retries, idempotency, failure modes |
| Secret storage and injection | How the service is operated and administered |

## Read these pages in order

These pages assume you know what CDP is and how it works. If you don't, start with
[Onboarding](../onboarding/README.md).

| Step | Page | You'll come away knowing |
| --- | --- | --- |
| 1️⃣ | [Building blocks](building-blocks.md) | Every capability you can design with, and how to get it |
| 2️⃣ | [Design rules](design-rules.md) | The constraints that shape your software design |
| 3️⃣ | [When the answer is no](when-the-answer-is-no.md) | Why CDP won't change for one service, and how to ask for something new |
| 4️⃣ | [Reference architectures](reference-architectures.md) | Proven designs, from a single frontend to a full system |
| 5️⃣ | [Architecture checklist](architecture-checklist.md) | What to decide and document, phase by phase |

## Look up a pattern

Each pattern shows one part of a design in detail: when to use it, how it fits together, and what to watch for.

| Group | Patterns |
| --- | --- |
| **Core service shapes** | [Frontend only](patterns/frontend-only.md), [frontend, backend and MongoDB](patterns/frontend-backend-mongo.md), [separate ingestion service](patterns/separate-ingestion-service.md), [frontend session state](patterns/frontend-session-state.md) |
| **Users and authentication** | [Public users with Defra ID](patterns/public-users-defra-id.md), [internal users with Entra ID](patterns/internal-users-entra-id.md), [public and internal frontends](patterns/public-and-internal-frontends.md), [service-to-service authentication](patterns/service-to-service-authentication.md), [machine clients with Cognito](patterns/machine-clients-cognito.md) |
| **Asynchronous work and data** | [Publish and subscribe](patterns/publish-subscribe.md), [long-running work](patterns/long-running-work.md), [scheduled tasks](patterns/scheduled-tasks.md), [file upload](patterns/file-upload.md), [relational database](patterns/relational-database.md) |
| **Integration and the edge** | [Outbound calls through the proxy](patterns/outbound-calls-via-proxy.md), [public vanity URL](patterns/public-vanity-url.md), [API gateway](patterns/api-gateway.md), [Dynamics and Dataverse](patterns/dynamics-dataverse.md), [Bedrock AI](patterns/bedrock-ai.md) |

## When you've finished

You've covered everything an architect needs to design a service for CDP. Next:

- Work through the [architecture checklist](architecture-checklist.md) with your team.
- See how your design becomes evidence in [Service assessments](../onboarding/service-assessments.md), and what the
  readiness review in [Going live](../onboarding/going-live.md) checks.
- Send your engineers to [Build](../build/README.md), to get a first service running.
- Read [Shared responsibility](../onboarding/shared-responsibility.md), so your design fits what the team will have
  to run.
- Start conversations with the CDP team about any 🔴 [approval-needed building blocks](building-blocks.md).
- Check [Common questions](../build/reference/common-questions.md) for the questions teams ask most, such as
  which database to use or whether CDP can run Kubernetes.

## Platform source

The definitive answer to how CDP works is its code, in the
[CDP platform repositories](https://github.com/orgs/DEFRA/teams/cdp-platform/repositories).

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🏛️ ▶️ **Start the Architecture path:** [Building blocks](building-blocks.md) · 🏠 [Start here](../README.md)

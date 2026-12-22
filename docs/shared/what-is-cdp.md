# 🧭 What is CDP?

CDP is Defra's shared platform for hosting in-house web services and APIs. It provides the hosting, release pipelines,
databases, and monitoring your service runs on. In return, your team builds the way CDP supports, and runs the service
itself.

> [!IMPORTANT]
> **The deal:** CDP does the infrastructure work. Your team follows CDP's patterns and owns its service in production.
> Decide whether that suits you **before** you commit, while changing course is still cheap.

```mermaid
%%{init: {"themeVariables": {"fontSize": "20px"}, "flowchart": {"wrappingWidth": 400}}}%%
flowchart LR
    CDP["<b>🛠️ CDP gives you</b><br/><br/>Hosting and environments<br/>Release pipelines<br/>Databases and backups<br/>Monitoring tools<br/>Security and patching"]
    YOU["<b>👥 Your team gives back</b><br/><br/>Builds on supported patterns<br/>Watches alerts<br/>Fixes incidents<br/>Pays for what it uses"]
    CDP <-- "the deal" --> YOU

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class YOU fe
    class CDP platform
```

## What CDP is built for

CDP runs **transactional services**: online journeys and APIs where a user submits an application, checks the status
of a case, or updates their details. Each request needs a fast, reliable answer.

> [!NOTE]
> CDP is approved to host **Tier 1** services, Defra's most business-critical category.

## What your team gets

| | Benefit | What it means for you |
| --- | --- | --- |
| ⏱️ | **New service in about 10 minutes** | No infrastructure sprint before development starts |
| 🌍 | **Five ready-made environments** | Nothing to build or pay to set up |
| 🚢 | **Releases on your schedule** | CDP doesn't block deployments, even to production |
| 📈 | **Monitoring from day one** | Logs, dashboards, and default alerts included |
| 🔒 | **Security and maintenance** | CDP patches, backs up, and guards production data |
| 🛡️ | **Safe releases built in** | Build, test, and release pipelines come with security checks and safeguards in place |
| 🔗 | **Connected to Defra's network** | Your services can reach other Defra systems, through boundaries CDP controls |
| 🌱 | **A platform that keeps improving** | New capabilities arrive steadily, shaped by what teams ask for |

When engineers create a service from a template in the CDP Portal, CDP sets up its code repository, release
pipeline, hosting, database, and monitoring. Each production release automatically creates a ServiceNow change
record for audit.

> [!WARNING]
> The ServiceNow record is for audit only. It **doesn't** replace any approval your business area needs before a
> release.

## What CDP doesn't do

| CDP doesn't | So your team |
| --- | --- |
| 🚫 Operate your service | Handles alerts and incidents, everywhere |
| 🌙 Cover out-of-hours by default | Needs an agreement, a fee, and its own rota |
| 🔐 Allow routine access to live data | Gets emergency access only: 2 hours, logged |
| 📦 Run off-the-shelf (COTS) products | Hosts only software it develops |
| 📊 Run analytics or bulk processing | Builds a route to send data elsewhere |
| 🧰 Run any technology you like | Works with supported languages and patterns |
| 👀 Keep code private by default | Shares code across Defra; only you can change it |

Out-of-hours support applies to Tier 1 and Tier 2 services: see [Costs](costs.md). Emergency access to live data
is approved case by case, and there are no exceptions for any role, including database administrators. Technologies
outside the supported set need approval and get less support. CDP doesn't make exceptions for one service: see
[When the answer is no](../architects/when-the-answer-is-no.md).

To understand why CDP works this way, and what each part of the bargain asks of you, read
[Principles and trade-offs](principles.md).

## Checklist

> [!TIP]
> **Good fit.** Your service is likely to suit CDP if **all** of these are true:
>
> - It's a web service or API that your team develops in-house.
> - Your team can run it in production: monitoring alerts, fixing incidents, and keeping it patched.
> - You can get a Defra service code for cost tagging.

<!-- -->

> [!CAUTION]
> **Talk to the CDP team first** if **any** of these are true:
>
> - You plan to hand the finished service to a separate operations or support team.
> - The service needs out-of-hours support from launch.
> - You need to run an off-the-shelf product.
> - Reporting or analytics is a core part of the service.
> - Your engineers need technologies other than Node.js or .NET.
> - Someone expects routine access to live data, for example to fix records or run reports.

## What it means for your role

| Role | What changes most |
| --- | --- |
| 🏛️ Architect | Infrastructure is decided for you; your effort goes into software architecture |
| 👥 Delivery Lead | Your team runs the service, and owns its costs and go-live steps |
| 💻 Engineer | You build on templates and self-service, within a set of platform rules |
| 🛡️ Security and Assurance | Many controls are the same for every service; your questions focus on what each team builds |

Your next page depends on your role: pick your row in the table below.

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Pick the row for your role:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🏛️ [Architects](../architects/README.md) | [Architects path](../architects/README.md) | **[How CDP works](how-cdp-works.md)** |
| 👥 [Delivery Leads](../delivery-leads/README.md) | [Delivery Leads path](../delivery-leads/README.md) | **[Principles and trade-offs](principles.md)** |
| 💻 [Engineers](../engineers/README.md) | [Engineers path](../engineers/README.md) | **[How CDP works](how-cdp-works.md)** |
| 🛡️ [Security and Assurance](../security/README.md) | [Security and Assurance path](../security/README.md) | **[Shared responsibility](shared-responsibility.md)** |

🏠 [Start here](../README.md)

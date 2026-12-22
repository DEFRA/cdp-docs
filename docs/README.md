# 🚀 Core Delivery Platform (CDP)

CDP is Defra's shared platform for building and running web services and APIs. It provides the hosting, release
pipelines, databases, and monitoring every service needs, so your team doesn't build infrastructure. In return, your
team builds on CDP's supported patterns and runs its own service in production.

## Choose your path

Everyone starts with the same short introduction, then follows the path for their role.

| | Path | For | You'll learn |
| --- | --- | --- | --- |
| 🏛️ | [Architects](architects/README.md) | Solution and technical architects | What CDP decides for you, and how to design software on it |
| 👥 | [Delivery Leads](delivery-leads/README.md) | Delivery managers and service owners | What your team takes on, what it costs, and how to plan go-live |
| 💻 | [Engineers](engineers/README.md) | Developers, testers, and other engineers | How to build, deploy, and run a service |
| 🛡️ | [Security and Assurance](security/README.md) | Security advisers, assurance and risk teams, data protection officers | How CDP protects services and data, and ready answers for security questionnaires |

## The shared core

These pages apply to every role. Each role's path tells you which ones to read, and in what order.

| Page | Covers |
| --- | --- |
| [What is CDP?](shared/what-is-cdp.md) | What CDP gives you, what it doesn't do, and whether it fits your service |
| [How CDP works](shared/how-cdp-works.md) | Environments, zones, what a service looks like, and how code reaches production |
| [Shared responsibility](shared/shared-responsibility.md) | What your team owns, and what the CDP team owns |
| [Costs](shared/costs.md) | What you're charged for, examples, and out-of-hours fees |
| [Going live](shared/going-live.md) | Readiness review, penetration testing, and other steps before live traffic |

To see what the CDP team is working on next, check the [Roadmap](roadmap.md).

```mermaid
flowchart LR
    W["🧭 What is CDP?"] --> AR["🏛️ Architects"]
    W --> DL["👥 Delivery Leads"]
    W --> DV["💻 Engineers"]
    W --> SE["🛡️ Security and Assurance"]
    AR --> S["📚 Shared core<br/>responsibility, costs,<br/>going live"]
    DL --> S
    DV --> S
    SE --> S

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    class W,S user
    class AR,DL,DV,SE fe
```

## How to read this guide

### Coloured boxes

| Box | Means |
| --- | --- |
| 🔵 **Note** | Useful background |
| 🟢 **Tip** | Something that saves you time or money |
| 🟣 **Important** | Something everyone in that role needs to know |
| 🟡 **Warning** | Plan ahead: this has a lead time or a cost |
| 🔴 **Caution** | A hard rule, with no exceptions |

In tables, 👥 means **your team** and 🛠️ means **the CDP team**.

### Architecture diagrams

```mermaid
flowchart LR
    U(["👤 User or<br/>external system"]) --> FE["Frontend<br/>(public zone)"]
    FE --> BE["Backend<br/>(protected zone)"]
    BE --> D[("Data store")]
    BE --> Q[/"Queue or topic"/]
    BE --> P{{"Platform-managed<br/>component"}}
    P --> X(["External service"])

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class U user
    class FE fe
    class BE be
    class D,Q data
    class P platform
    class X ext
```

| Colour | Means |
| --- | --- |
| 🟩 Teal | Frontend services, in the public zone. Your team builds these |
| 🟦 Blue | Backend services, in the protected zone. Your team builds these |
| 🟪 Purple | Data stores, queues, and topics |
| ⬜ Grey | Platform-managed components. The CDP team runs these |
| 🟨 Amber | Systems outside CDP |
| ◽ White | People, and questions to answer |

The same colours work in every kind of diagram:

- **Process diagrams** colour each step by who does it: teal for your team, grey for the CDP team, and amber for
  anyone outside CDP, such as CCoE.
- **Sequence diagrams** put each participant in a band of its colour.
- **Zones** are dashed boxes: teal for the public zone, and blue for the protected zone.

## Get help

Before you ask, check [Common questions](engineers/reference/common-questions.md): most questions teams ask already
have an answer in this guide.

| Channel | Where |
| --- | --- |
| Slack | [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6) on `defra-digital-team.slack.com` |
| Email | [cdpteam@defra.gov.uk](mailto:cdpteam@defra.gov.uk) |
| Hours | 9am to 5pm, Monday to Friday, excluding bank holidays |

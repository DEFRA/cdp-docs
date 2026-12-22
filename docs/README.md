# 🚀 Core Delivery Platform (CDP)

CDP is Defra's shared platform for building and running web services and APIs. It provides the hosting, release
pipelines, databases, and monitoring every service needs, so your team doesn't build infrastructure. In return, your
team builds on CDP's supported patterns and runs its own service in production.

## Where to go

New to CDP? Start with **Onboarding**. It introduces the platform for everyone. Then go to the section for what you're
doing.

| | Section | Use it to | Mostly for |
| --- | --- | --- | --- |
| 👋 | [Onboarding](onboarding/README.md) | Learn what CDP is, decide whether it fits, set your team up, and plan go-live | Everyone new to CDP, and anyone planning delivery |
| 💻 | [Build](build/README.md) | Build, test, release, and run a service | Developers, testers, and other engineers |
| 🏛️ | [Architecture](architecture/README.md) | Design a service: building blocks, design rules, patterns, and reference architectures | Solution and technical architects |
| 🛡️ | [Security and Assurance](security/README.md) | See how CDP protects services and data, and answer security questionnaires | Security advisers, assurance and risk teams, data protection officers |
| 🗺️ | [Roadmap](roadmap.md) | See what the CDP team is working on next | Everyone |

```mermaid
flowchart LR
    O["👋 Onboarding"] --> B["💻 Build"]
    O --> A["🏛️ Architecture"]
    O --> S["🛡️ Security and Assurance"]

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    class O user
    class B,A,S fe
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
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    U(["icon:users User"]) -->|"🔒"| FE["icon:ecs-service Frontend"]
    FE -->|"🔒"| BE["icon:ecs-service Backend"]
    BE -->|"🔒"| D[("icon:mongodb Data store")]
    BE -->|"🔒"| Q[/"icon:sns Topic"/]
    BE -->|"🔒"| P{{"icon:ecs Platform"}}
    P -->|"🔒"| X(["icon:internet External"])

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
- **Zones** are dashed boxes: teal for the public zone, and blue for the protected zone. Databases and Redis sit outside
  both.
- **A padlock (🔒)** on an arrow means the connection is encrypted with TLS.

## Get help

Before you ask, check [Common questions](build/reference/common-questions.md): most questions teams ask already
have an answer in this guide.

| Channel | Where |
| --- | --- |
| Slack | [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6) on `defra-digital-team.slack.com` |
| Email | [cdpteam@defra.gov.uk](mailto:cdpteam@defra.gov.uk) |
| Hours | 9am to 5pm, Monday to Friday, excluding bank holidays |

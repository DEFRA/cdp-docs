# ⚙️ How CDP works

Every service on CDP runs on the same infrastructure, designed, approved, and operated by the CDP team. You don't
design it, and you can't change it per service. This page describes it so you know what you can rely on, not so you
can build it.

> [!TIP]
> **Architects:** in your design documents, call this "standard CDP hosting" rather than redrawing it.
> **Delivery Leads:** the environments and "How code reaches production" sections are the parts you need.

## Environments

Every service is deployed to the same five shared environments. Each environment is a separate AWS account with its
own network, running in the London region (`eu-west-2`) across three availability zones.

```mermaid
flowchart LR
    DEV["dev<br/>Try changes<br/><i>Defra network</i>"] --> TEST["test<br/>Testing and demos<br/><i>Defra network</i>"]
    TEST --> PERF["perf-test<br/>Load testing at<br/>production size<br/><i>Defra network</i>"]
    PERF --> PROD["prod<br/>Live service<br/><i>Defra network<br/>and internet</i>"]
    TEST -.-> EXT["ext-test<br/>Third-party testing<br/><i>Defra network<br/>and internet</i>"]

    classDef env fill:#eceff1,stroke:#546e7a,color:#263238
    classDef live fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef restricted fill:#fff8e1,stroke:#f9a825,stroke-dasharray:4,color:#5d4037
    class DEV,TEST,PERF env
    class PROD live
    class EXT restricted
```

`ext-test` (dashed) is only available to services that need third parties outside Defra to integrate with them.
You don't need it for penetration testing.

> [!NOTE]
> CDP doesn't create extra environments for individual services. Design your testing and release approach around
> these five.

## The platform at a glance

Each environment has two **zones**, and every service lives in one of them:

- **Public zone:** frontends that serve web pages. Reachable from the Defra network, and from the internet in `prod`
  and `ext-test`.
- **Protected zone:** backends that hold data and expose APIs. Reachable only from inside CDP, unless you add an
  [API gateway](../architects/building-blocks.md).

```mermaid
flowchart LR
    PUBLIC(["👤 Public users"]) --> EDGE
    STAFF(["👤 Defra staff"]) --> NET{{"Defra network"}}
    NET --> INT

    subgraph CDP["CDP environment"]
        EDGE{{"Public load balancer<br/>Shield and WAF"}}
        INT{{"Internal load balancer<br/>WAF"}}
        subgraph PUB["Public zone"]
            FE["Your frontends"]
        end
        subgraph PROT["Protected zone"]
            BE["Your backends"]
        end
        REDIS[("Redis")]
        DB[("MongoDB or<br/>PostgreSQL")]
        PROXY{{"Outbound proxy<br/>allow list"}}
    end

    EDGE --> FE
    INT --> FE
    INT --> BE
    FE -- "via internal<br/>load balancer" --> BE
    FE --> REDIS
    BE --> DB
    FE --> PROXY
    BE --> PROXY
    PROXY --> OUT(["Internet and<br/>Defra systems"])

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class PUBLIC,STAFF user
    class FE fe
    class BE be
    class REDIS,DB data
    class EDGE,INT,PROXY platform
    class OUT,NET ext
    style CDP fill:#ffffff,stroke:#546e7a,stroke-width:2px
    style PUB fill:#f2fbfa,stroke:#00796b,stroke-dasharray:4
    style PROT fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
```

What the platform handles along the way:

| Concern | What CDP does |
| --- | --- |
| Ingress | Load balancers in three availability zones, with AWS WAF on all of them and AWS Shield at the edge |
| TLS | Encryption everywhere: certificates are issued and renewed for you, including for vanity URLs |
| Routing | Each service gets an address: `https://<service>.<env>.cdp-int.defra.cloud` |
| Egress | All outbound calls go through a proxy, are logged, and are blocked unless on the service's allow list |
| Defra network | CDP sits on Defra's hub-and-spoke network, so it can reach other Defra systems with firewall rules |
| Compliance | Logs and network flow logs go to the Defra SOC; AWS Config compliance packs scan accounts against CIS and NIST standards |

> [!NOTE]
> Calls from one service to another leave the cluster and come back in through the internal load balancer. Design for
> network latency between services, even inside CDP.

## Anatomy of a service

Each service is a Docker container running on AWS ECS Fargate. CDP runs it alongside platform **sidecars**: small
containers that handle TLS, logs, and metrics so your code doesn't have to.

```mermaid
flowchart LR
    LB{{"Load balancer<br/>and NGINX routing"}} --> TLS

    subgraph TASK["One instance of your service (ECS task)"]
        TLS{{"TLS sidecar"}} --> APP["Your service<br/>port 8085"]
        LOGS{{"Logging sidecar"}}
        METRICS{{"Metrics sidecar"}}
    end

    APP -- "stdout" --> LOGS
    APP -- "metrics" --> METRICS
    LOGS --> OS[("OpenSearch")]
    METRICS --> CW[("CloudWatch<br/>and Grafana")]
    APP --> STORE[("Redis or MongoDB<br/>or PostgreSQL")]
    APP --> PROXY{{"Outbound proxy"}}

    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class APP be
    class STORE data
    class LB,TLS,LOGS,METRICS,PROXY,OS,CW platform
    style TASK fill:#ffffff,stroke:#1565c0,stroke-width:2px,stroke-dasharray:4
```

<!-- VERIFY: the old anatomy diagram showed a fourth "proxy" sidecar; architectural-overview.md lists three sidecars
(TLS, logging, metrics) and a shared Squid proxy. This diagram follows the text. Confirm which is current. -->

Everything inside the dashed box is dedicated to your service. Everything outside it is shared or managed by AWS.

What this means for your design:

- **Size instances with the sidecars in mind.** They share your instance's CPU and memory, using about 100 MB and
  0.07 vCPU between them.
- **You choose instance size and count** for each deployment. CPU and memory combinations are fixed by AWS.
- **CDP checks each instance is alive** by calling `http://localhost:8085/health` every 30 seconds. After three
  failures in a row, ECS replaces the instance. This checks the container is running, not that your service is
  healthy: design your own health signals too.

## How code reaches production

Deployments are declarative. Your team chooses a version and environment in the CDP Portal, and the platform makes
the environment match.

```mermaid
flowchart LR
    CODE["💻 Code in<br/>GitHub"] --> BUILD{{"GitHub Actions<br/>build and test"}}
    BUILD --> IMG[("Image in private<br/>registry")]
    IMG --> DEPLOY{{"Deploy from<br/>the Portal"}}
    CONFIG[("Config in GitHub<br/>and secrets<br/>in the Portal")] --> DEPLOY
    DEPLOY --> ECS{{"Rolling update<br/>with health checks"}}
    ECS --> LIVE(["✅ New version live"])
    ECS -. "fails 3 times" .-> ROLLBACK(["↩️ Previous version<br/>keeps running"])

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class CODE fe
    class IMG,CONFIG data
    class BUILD,DEPLOY,ECS,LIVE,ROLLBACK platform
```

- Each microservice deploys on its own. There is no "deploy the whole system" step, so **design every change to be
  backwards compatible** with the versions of other services currently running.
- Rolling updates run old and new versions side by side for a short time. Database changes must work with both.
- Every production deployment automatically creates a ServiceNow change record.

## What CDP runs and maintains

| Area | CDP takes care of |
| --- | --- |
| Databases | Hosting, patching, and backups for MongoDB and PostgreSQL. MongoDB is backed up hourly, kept 30 days, with nightly volume snapshots kept 90 days. PostgreSQL has point-in-time recovery |
| Platform | Patching the platform, NGINX, the proxy, and certificates on a [published schedule](../security/security-posture.md#patching-and-maintenance) |
| Observability | OpenSearch for logs, Grafana for metrics and alerts, with a default dashboard and alerts for every service |
| Security | WAF, Shield, encryption at rest and in transit, SOC log feeds, and controlled access to production data |

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Pick the row for your role:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🏛️ [Architects](../architects/README.md) | [What is CDP?](what-is-cdp.md) | **[Principles and trade-offs](principles.md)** |
| 💻 [Engineers](../engineers/README.md) | [What is CDP?](what-is-cdp.md) | **[Design rules](../architects/design-rules.md)** |

🏠 [Start here](../README.md)

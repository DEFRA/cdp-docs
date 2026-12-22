# ⚙️ How CDP works

Every service on CDP runs on the same infrastructure, designed, approved, and operated by the CDP team. You don't
design it, and you can't change it per service. This page describes it so you know what you can rely on, not so you
can build it.

> [!TIP]
> **Designing a service?** In your design documents, call this "standard CDP hosting" rather than redrawing it.
> **Planning delivery?** The environments and "How code reaches production" sections are the parts you need.

## Start on your own machine

Do most of your work on **your own machine**, before you use any CDP environment.

```mermaid
flowchart LR
    YOU(["icon:client You"]) -- "docker compose up" --> APP
    subgraph LOCAL["Docker Compose, on your machine"]
        APP["icon:docker Your service"]
        DB[("icon:mongodb MongoDB")]
        REDIS[("icon:redis-logo Redis")]
        AWS[("icon:s3 icon:sqs icon:sns Floci")]
        MOCKS["icon:docker Mocks"]
    end
    APP --> DB
    APP --> REDIS
    APP --> AWS
    APP --> MOCKS

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class YOU user
    class APP be
    class DB,REDIS,AWS data
    class MOCKS ext
    style LOCAL fill:#ffffff,stroke:#546e7a,stroke-dasharray:4
```

Local development is a first-class way to work on CDP, not a step before the real testing. Every template comes with a
Docker Compose setup that runs your service with its own MongoDB and Redis, and [Floci](https://floci.io), a stand-in for AWS queues, topics,
and buckets. Mock the other systems your service calls: for example, there's a
[stub for Defra ID](../build/develop/sign-in-users.md#which-defra-id-each-environment-uses). You get an answer in seconds, without deploying, and without
depending on a shared environment or another team's service. See [Test locally](../build/test/test-locally.md).

## Environments

> [!IMPORTANT]
> **If it works in `dev`, it works in `prod`.** Every environment is the same platform, with no snowflakes.

### Only `prod` means anything

`prod` is where your users are. `dev`, `test`, `perf-test`, and `ext-test` are all just **not production**, and their
names only follow convention.

- **No phases:** they aren't stages, and there's no path through them to production.
- **No order:** deploy any version to any of them, or to none.

### Every environment is the same

- **Same code:** CDP builds all five from the same code. None is set up by hand.
- **Same image:** the image you run in `dev` is the one you run in `prod`.
- **No repeat checks:** running the same check again in `test` tells you nothing new.

> [!WARNING]
> **Only what you bring can differ.** Before you deploy to `prod`, check your configuration and secrets, your data, how
> many instances you run, and which version of other systems you connect to.

### From your machine to an environment

When you merge to `main`, GitHub Actions builds your service and pushes the image to CDP's registry, Amazon ECR. You
then deploy that image to `prod`, or to any other environment, from the CDP Portal.

```mermaid
flowchart LR
    CODE["icon:github GitHub"] --> BUILD["icon:github-actions Build"]
    BUILD -- "push" --> ECR["icon:ecr ECR"]
    ECR ==> PROD["icon:ecs-service <b>prod</b>"]
    ECR -. "when you need one" .-> NONPROD
    subgraph NONPROD["Not production"]
        direction LR
        DEV["icon:ecs-service dev"] ~~~ PERF["icon:ecs-service perf-test"]
        TEST["icon:ecs-service test"] ~~~ EXT["icon:ecs-service ext-test"]
    end

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef env fill:#eceff1,stroke:#546e7a,color:#263238
    classDef live fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    classDef restricted fill:#fff8e1,stroke:#f9a825,stroke-dasharray:4,color:#5d4037
    class CODE fe
    class BUILD,ECR,DEV,TEST,PERF env
    class PROD live
    class EXT restricted
    style NONPROD fill:#ffffff,stroke:#546e7a,stroke-dasharray:4
```

### When to use a non-production environment

Deploy to one when you need something your machine can't show you. For most checks, any of them will do. This is how
teams use them by convention:

| Environment | Usually used to | Reachable from |
| --- | --- | --- |
| `dev` | Check your service runs on CDP itself, with its real configuration, permissions, and outbound proxy | Defra network |
| `test` | Show your work to others, or test it alongside other deployed services | Defra network |
| `perf-test` | Load test at production size | Defra network |
| `ext-test` | Let third parties outside Defra integrate with your service. It's only available to services that need this, and you don't need it for penetration testing | Defra network and internet |

Two things are tied to a name: performance tests only run in `perf-test`, and only `ext-test` and `prod` can be reached
from the internet.

Each environment is a separate AWS account with its own network, running in the London region (`eu-west-2`) across three
availability zones. Every service shares the same five.

> [!NOTE]
> CDP doesn't create extra environments for individual services. If you need another place to try something, run it
> locally.

## The platform at a glance

Each environment has two **zones**, and every service lives in one of them:

- **Public zone:** frontends that serve web pages. Reachable from the Defra network, and from the internet in `prod`
  and `ext-test`.
- **Protected zone:** backends that hold data and expose APIs. Reachable only from inside CDP, unless you add an
  [API gateway](../architecture/building-blocks.md).

```mermaid
%%{init: {"flowchart": {"rankSpacing": 44, "nodeSpacing": 60, "subGraphTitleMargin": {"top": 10, "bottom": 18}}}}%%
flowchart TB
    PUBLIC(["icon:users Public"])
    STAFF(["icon:office Defra network"])
    subgraph CDP["CDP environment"]
        EDGE["icon:shield icon:waf icon:alb Public ALB"]
        INT["icon:waf icon:alb Internal ALB"]
        subgraph PUB["Public zone"]
            N1["icon:nginx NGINX"]
            FE["icon:ecs-service Frontends"]
        end
        subgraph PROT["Protected zone"]
            BLB["icon:waf icon:alb Internal ALB"]
            N2["icon:nginx NGINX"]
            BE["icon:ecs-service Backends"]
        end
        REDIS[("icon:redis Redis")]
        DB[("icon:mongodb icon:aurora Databases")]
        PROXY["icon:ecs-service Squid proxy"]
    end
    OUT(["icon:internet Internet"])
    PUBLIC -- "🔒" --> EDGE
    STAFF -- "🔒" --> INT
    STAFF -- "🔒" --> BLB
    EDGE -- "🔒" --> N1
    INT -- "🔒" --> N1
    N1 -- "🔒" --> FE
    FE -- "🔒" --> PROXY
    FE -- "🔒" --> REDIS
    FE -- "🔒" --> BLB
    BLB -- "🔒" --> N2
    N2 -- "🔒" --> BE
    BE -- "🔒" --> PROXY
    BE -- "🔒" --> DB
    PROXY -- "🔒" --> OUT
    class PUBLIC,STAFF user
    class FE fe
    class BE be
    class REDIS,DB data
    class EDGE,INT,BLB,N1,N2,PROXY platform
    class OUT ext

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style CDP fill:#ffffff,stroke:#546e7a,stroke-width:2px
    style PUB fill:#f2fbfa,stroke:#00796b,stroke-dasharray:4
    style PROT fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
```

**Every connection inside CDP is encrypted with TLS**: from users to CDP, between services, and to data stores. Use
`https://` addresses for calls to the internet, so those are encrypted too.

What the platform handles along the way:

| Concern | What CDP does |
| --- | --- |
| Ingress | Load balancers in three availability zones, with AWS WAF on all of them and AWS Shield at the edge |
| TLS | Encryption on every connection: certificates are issued and renewed for you, including for vanity URLs |
| Routing | Each service gets an address, `https://<service>.<env>.cdp-int.defra.cloud`. NGINX in each zone sends requests to the right service |
| Egress | All calls to systems outside CDP go through a proxy, are logged, and are blocked unless on the service's allow list |
| Defra network | CDP sits on Defra's hub-and-spoke network, so it can reach other Defra systems with firewall rules |
| Compliance | Logs and network flow logs go to the Defra SOC; AWS Config compliance packs scan accounts against CIS and NIST standards |

> [!NOTE]
> Calls from one service to another leave the cluster and come back in through the internal load balancer. Design for
> network latency between services, even inside CDP.

## Anatomy of a service

Each service is a Docker container running on AWS ECS Fargate. CDP runs it alongside platform **sidecars**: small
containers that handle TLS, logs, metrics, and outbound calls so your code doesn't have to.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    LB{{"icon:alb icon:nginx Load balancer"}} -->|"🔒"| TLS
    subgraph TASK["ECS Fargate task"]
        TLS{{"icon:nginx TLS sidecar"}} --> APP["icon:container Your service"]
        LOGS{{"icon:fluent-bit Log sidecar"}}
        METRICS{{"icon:cloudwatch Metrics sidecar"}}
        PSC{{"icon:container Proxy sidecar"}}
    end
    APP --> LOGS
    APP --> METRICS
    LOGS -->|"🔒"| OS[("icon:opensearch OpenSearch")]
    METRICS -->|"🔒"| CW[("icon:cloudwatch icon:grafana Metrics")]
    APP --->|"🔒"| STORE[("icon:redis icon:mongodb icon:aurora Data")]
    APP --> PSC
    PSC -->|"🔒 direct"| INTERNAL["icon:ecs-service icon:s3 CDP and AWS services"]
    PSC -->|"🔒 outside CDP"| PROXY{{"icon:ecs-service Squid proxy"}}

    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class APP be
    class STORE data
    class LB,TLS,LOGS,METRICS,PSC,INTERNAL,PROXY,OS,CW platform
    style TASK fill:#ffffff,stroke:#1565c0,stroke-width:2px,stroke-dasharray:4
```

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
    CODE["icon:github Code"] --> BUILD{{"icon:github-actions Build"}}
    BUILD --> IMG[("icon:ecr ECR image")]
    IMG --> DEPLOY{{"icon:ecs-service Portal deploy"}}
    CONFIG[("icon:github icon:secrets-manager Config + secrets")] --> DEPLOY
    DEPLOY --> ECS{{"icon:ecs Rolling update"}}
    ECS --> LIVE(["✅ New version"])
    ECS -. "3 failures" .-> ROLLBACK(["↩️ Old version"])

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class CODE fe
    class IMG,CONFIG data
    class BUILD,DEPLOY,ECS,LIVE,ROLLBACK platform
```

- Each microservice deploys on its own. There is no "deploy the whole system" step, so **design every change to be
  backwards compatible** with the versions of other services currently running.
- If the rolling update fails 3 times, the previous version keeps running.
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

🧭 **Continue your path.** Your next page:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 👋 [Onboarding](README.md) | [What is CDP?](what-is-cdp.md) | **[Principles and trade-offs](principles.md)** |

🏠 [Start here](../README.md)

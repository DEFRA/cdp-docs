# 🚦 Outbound calls through the proxy

**Use it when** your service calls anything outside CDP.

Every call from your service to somewhere outside CDP goes through Squid, CDP's shared proxy. Squid knows which service
is calling and checks the destination against that service's allow list. Anything not on the list is blocked, and every
call is logged.

**Internal calls don't go through Squid.** Each service has its own proxy sidecar, which sends calls to other CDP
services and to AWS services directly.

Almost every other pattern relies on this one: calling an API, signing users in with Defra ID or Entra ID, sending
email with GOV.UK Notify, or syncing with Dataverse.

## How it fits together

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    subgraph TASK["ECS task"]
        APP["icon:container Your service"]:::be
        SC["icon:container Proxy sidecar"]:::platform
    end
    AWS["icon:s3 icon:sqs icon:bedrock AWS services"]:::platform
    BLB["icon:waf icon:alb Internal ALB"]:::platform
    CDP_SVC["icon:ecs-service CDP service"]:::be
    SQUID["icon:ecs-service Squid proxy"]:::platform
    BLOCK["❌ Blocked"]:::platform
    DEFRA["icon:office Defra network"]:::ext
    NET["icon:internet Internet"]:::ext
    APP --> SC
    SC -->|"🔒 direct"| AWS
    SC -->|"🔒 direct"| BLB -->|"🔒"| CDP_SVC
    SC -->|"🔒 everything else"| SQUID
    SQUID -->|"🔒 allowed"| DEFRA
    SQUID -->|"🔒 allowed"| NET
    SQUID -->|"not listed"| BLOCK

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style TASK fill:#ffffff,stroke:#1565c0,stroke-width:2px,stroke-dasharray:4
```

Your service sends calls to the proxy sidecar on `localhost:3128`. The sidecar decides where each one goes:

| Call to | Route |
| --- | --- |
| Another CDP service or API, at `{env}.cdp-int.defra.cloud` | Direct, to its internal load balancer |
| AWS services inside CDP's network, such as S3, SQS, SNS, DynamoDB, STS, Secrets Manager, Bedrock, and API Gateway | Direct |
| Anything else, including Cognito | Squid, which checks your allow list |

The sidecar identifies your service to Squid. A blocked call gets a `307` redirect. Allowed calls reach the internet, or
the Defra network, including Azure private links.

## How it works on CDP

1. Every service is deployed with `HTTP_PROXY` set. For Node.js 20 and later, set `NODE_USE_ENV_PROXY=1` in
   cdp-app-config and use native `fetch`. Other clients may need setting up. See [Proxy](../../build/develop/call-services-outside-cdp.md).
1. Some domains are allowed for every service by default, including GOV.UK Notify, Entra ID, Defra ID, Cognito and
   `.amazonaws.com`.
1. To add a domain, edit your service's file under `environments/{env}/squid` in
   [cdp-tenant-config](https://github.com/DEFRA/cdp-tenant-config) and raise a PR. A leading `.` allows all subdomains.
1. Check a service's current allow list on its **Proxy** tab in the Portal.

## Things to know

- Only ports 80 and 443 are allowed by default. Other ports, including `22` for SFTP, must be added to the service's
  config. Allowing port `22` allows SSH to every domain on your list.
- Third parties that need to allowlist CDP can be given CDP's fixed internet-facing IP addresses. They are listed in
  [Proxy](../../build/develop/call-services-outside-cdp.md#give-your-ip-addresses-to-a-third-party).
- Internal calls need no allow list entry, because they never reach Squid. The sidecar covers only the environment your
  service runs in.
- Test suites have their own allow lists, separate from the services they test.
- Your team is responsible for what is on your allow list. Keep it as short as possible.

## Build it

- [Call services outside CDP](../../build/develop/call-services-outside-cdp.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Proxy](../../build/develop/call-services-outside-cdp.md)
- [Accessing Azure Resources Privately](../../build/develop/call-services-outside-cdp.md#reach-azure-resources-privately)
- [Architectural Overview: Egress](../../onboarding/how-cdp-works.md)

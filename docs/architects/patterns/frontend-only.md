# 🖥️ Frontend only

**Use it when** calculators, checkers and other services with no stored data.

The simplest service on CDP is a single frontend with no database. All the data and business logic it needs live in
the code or its config.

Good fits are calculators, eligibility checkers and lookups over data that changes slowly enough to update with a code
or config release. If the data needs to update on its own, use [Frontend, backend and database](frontend-backend-mongo.md)
instead. If the content never varies with user input, a content management system is a better home than CDP.

## How it fits together

```mermaid
flowchart LR
    PU(["Public user"]):::user
    DU(["Defra user<br/>(VPN or Defra device)"]):::user

    subgraph CDP["CDP environment"]
        direction LR
        PUB_LB["Public ALB + WAF<br/>(prod and ext-test only)"]:::platform
        INT_LB["Internal ALB + WAF"]:::platform
        subgraph PZ["Public zone"]
            NGINX["NGINX ingress"]:::platform
            FE["my-service-frontend"]:::fe
        end
    end

    PU -->|"vanity URL"| PUB_LB
    DU -->|"my-service-frontend.env.cdp-int.defra.cloud"| INT_LB
    PUB_LB --> NGINX
    INT_LB --> NGINX
    NGINX --> FE

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style CDP fill:#ffffff,stroke:#546e7a,stroke-width:2px
    style PZ fill:#f2fbfa,stroke:#00796b,stroke-dasharray:4
```

## How it works on CDP

1. Create the service in the Portal from the Node.js frontend template.
1. In every environment it gets an internal URL, `my-service-frontend.{env}.cdp-int.defra.cloud`. Only people on the
   Defra network or the AWS VPN can resolve it.
1. To reach the public, request a [vanity URL](public-vanity-url.md). These are only available in `prod` and `ext-test`.
1. The load balancer terminates TLS and applies WAF rules. The NGINX ingress then spreads requests across your
   instances in all three availability zones.

## Things to know

- The frontend template comes with Redis enabled. You don't have to use it.
- Calls to anything outside CDP, such as GOV.UK Notify, go through the [outbound proxy](outbound-calls-via-proxy.md).
- The container must answer `/health` on port `8085`. See the [platform requirements](../../engineers/platform-requirements.md).

## Build it

- [Your first service](../../engineers/first-service.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Public website on a vanity URL](public-vanity-url.md)

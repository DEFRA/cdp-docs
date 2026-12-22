# 🏷️ Public website on a vanity URL

**Use it when** a frontend goes live on the internet.

A frontend goes live on the internet when a public domain is delegated to CDP and mapped to the service. Requests
meet the public WAF first, which is stricter than the one for internal traffic and includes bot control and shuttering.
Allowed requests then go through a dedicated public load balancer.

vanity URLs are only available in `prod` and `ext-test`, and only for frontends and public API gateways. Backends
never get one.

## How it fits together

```mermaid
flowchart LR
    U(["icon:users Public"]):::user
    subgraph PROD["CDP prod (or ext-test)"]
        direction LR
        WAF["icon:waf WAF"]:::platform
        PUB_LB["icon:alb Public ALB"]:::platform
        NGINX["icon:nginx NGINX"]:::platform
        FE["icon:ecs-service Frontend"]:::fe
        SHUT["Shutter page"]:::platform
        DENY["403"]:::platform
    end
    U -->|"🔒"| WAF
    WAF -->|"🔒"| PUB_LB -->|"🔒"| NGINX -->|"🔒"| FE
    WAF -->|"shuttered"| SHUT
    WAF -->|"blocked"| DENY

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style PROD fill:#ffffff,stroke:#546e7a,stroke-width:2px
```

**Traffic is encrypted with TLS all the way**, from the user's browser to your service. Requests over plain HTTP are
redirected to HTTPS.

A blocked request gets a `403`. A request to a shuttered service gets a `307` redirect to the shutter page.

## How it works on CDP

1. Ask in #cdp-support to set up the domain for your service. CDP creates the hosted zone.
1. Ask the domain owner to delegate it to CDP's name servers. For `defra.gov.uk` this is a MyIT DNS request. For
   `service.gov.uk` it is a request to GDS. In `ext-test`, CDP owns `ext-test.cdp.defra.gov.uk` and creates the
   records itself.
1. Once delegation works, CDP issues the ACM certificate and connects the URL to your service.
1. Requests pass through the public WAF. It applies AWS managed rules, bot control, shuttering, path blocks, optional
   IP restrictions and a check that the service is enabled. The full order is shown in [WAF](../../build/release/put-your-service-on-the-internet.md#the-web-application-firewall).

## Things to know

- The full name can be at most 63 characters. That leaves 50 characters for a `defra.gov.uk` subdomain and 48 for
  `service.gov.uk`.
- GDS usually only allows `service.gov.uk` after a beta assessment, so most private betas use `defra.gov.uk`. A service
  can have both URLs at once.
- Bot control blocks non-browser clients such as `curl`. Ask in #cdp-support to allowlist legitimate automated callers by
  User-Agent.
- A subdomain of another service's vanity URL means that service can't be decommissioned first.

## Build it

- [Put your service on the internet](../../build/release/put-your-service-on-the-internet.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [vanity URLs](../../build/release/put-your-service-on-the-internet.md)
- [WAF](../../build/release/put-your-service-on-the-internet.md#the-web-application-firewall)
- [Shuttering](../../build/release/put-your-service-on-the-internet.md#take-your-service-offline)

# 🏷️ Public website on a vanity URL

**Use it when** a frontend goes live on the internet.

A frontend goes live on the internet when a public domain is delegated to CDP and mapped to the service. Traffic
comes through a dedicated public load balancer with a stricter WAF than internal traffic gets, including bot control
and shuttering.

vanity URLs are only available in `prod` and `ext-test`, and only for frontends and public API gateways. Backends
never get one.

## How it fits together

```mermaid
flowchart LR
    U(["Public user"]):::user
    DNS["Domain owner<br/>defra.gov.uk via CCoE<br/>service.gov.uk via GDS"]:::ext

    subgraph PROD["CDP prod (or ext-test)"]
        direction LR
        R53["Route53<br/>delegated zone"]:::platform
        ACM["ACM certificate"]:::platform
        PUB_LB["Public ALB"]:::platform
        WAF{"WAF<br/>public ACL"}:::platform
        SHUT["Shutter page"]:::platform
        DENY["403 Forbidden"]:::platform
        NGINX["NGINX ingress"]:::platform
        FE["my-service-frontend"]:::fe
    end

    DNS -->|"NS delegation"| R53
    U -->|"my-service.defra.gov.uk"| PUB_LB
    R53 -.-> PUB_LB
    ACM -.-> PUB_LB
    PUB_LB --> WAF
    WAF -->|"blocked"| DENY
    WAF -->|"shuttered: 307"| SHUT
    WAF -->|"allowed"| NGINX --> FE

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style PROD fill:#ffffff,stroke:#546e7a,stroke-width:2px
```

## How it works on CDP

1. Ask in #cdp-support to set up the domain for your service. CDP creates the hosted zone.
1. Ask the domain owner to delegate it to CDP's name servers. For `defra.gov.uk` this is a MyIT DNS request. For
   `service.gov.uk` it is a request to GDS. In `ext-test`, CDP owns `ext-test.cdp.defra.gov.uk` and creates the
   records itself.
1. Once delegation works, CDP issues the ACM certificate and connects the URL to your service.
1. Requests pass through the public WAF. It applies AWS managed rules, bot control, shuttering, path blocks, optional
   IP restrictions and a check that the service is enabled. The full order is shown in [WAF](../../engineers/release/put-your-service-on-the-internet.md#the-web-application-firewall).

## Things to know

- The full name can be at most 63 characters. That leaves 50 characters for a `defra.gov.uk` subdomain and 48 for
  `service.gov.uk`.
- GDS usually only allows `service.gov.uk` after a beta assessment, so most private betas use `defra.gov.uk`. A service
  can have both URLs at once.
- Bot control blocks non-browser clients such as `curl`. Ask in #cdp-support to allowlist legitimate automated callers by
  User-Agent.
- A subdomain of another service's vanity URL means that service can't be decommissioned first.

## Build it

- [Put your service on the internet](../../engineers/release/put-your-service-on-the-internet.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [vanity URLs](../../engineers/release/put-your-service-on-the-internet.md)
- [WAF](../../engineers/release/put-your-service-on-the-internet.md#the-web-application-firewall)
- [Shuttering](../../engineers/release/put-your-service-on-the-internet.md#take-your-service-offline)

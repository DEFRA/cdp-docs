# 🛂 API gateway

**Use it when** systems outside CDP call a backend directly.

When systems outside CDP need to call a backend directly, with no web frontend, CDP puts an AWS API gateway REST API
in front of it. The gateway adds TLS, a WAF, throttling, access logs and optional Cognito authentication. By default
it passes every path and method straight through to your service.

Services inside CDP don't need this. They call each other's internal URLs directly.

## How it fits together

```mermaid
flowchart LR
    INT(["icon:client Government network"]):::user
    PUB(["icon:internet Internet"]):::user
    subgraph CDP["CDP environment"]
        direction LR
        W1["icon:waf WAF"]:::platform
        COG["icon:cognito Cognito"]:::platform
        W2["icon:waf WAF"]:::platform
        PRIV["icon:api-gateway Private API"]:::platform
        PUBL["icon:api-gateway Public API"]:::platform
        subgraph PRZ["Protected zone"]
            direction LR
            BLB["icon:alb Internal ALB"]:::platform
            BE["icon:ecs-service Backend"]:::be
        end
    end
    INT -->|"🔒"| W1
    INT -.->|"🔒 token"| COG
    PUB -.->|"🔒 token"| COG
    PUB -->|"🔒"| W2
    W1 -->|"🔒"| PRIV
    W2 -->|"🔒"| PUBL
    PRIV -->|"🔒"| BLB
    PUBL -->|"🔒"| BLB
    BLB -->|"🔒"| BE

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style CDP fill:#ffffff,stroke:#546e7a,stroke-width:2px
    style PRZ fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
```

**Traffic is encrypted with TLS all the way**, from the client to your service.

A private API's address is `my-service.api.{env}.cdp-int.defra.cloud`. Both types pass the whole request path to the
backend.

## How it works on CDP

1. Ask in #cdp-support for a REST API, giving the backend name, the type (`PRIVATE` or `PUBLIC`) and the environments.
   A `PUBLIC` API is created in `ext-test` and `prod`, with `PRIVATE` APIs in the non-production environments for development.
1. The API is defined in OpenAPI YAML in
   [cdp-tenant-config](https://github.com/DEFRA/cdp-tenant-config/tree/main/environments/dev/apis). The default is a
   greedy `/{proxy+}` route, so your service decides which methods and paths exist.
1. Cognito authentication is on by default. See [Machine clients with Cognito](machine-clients-cognito.md).
1. A `PUBLIC` API gets a [vanity URL](public-vanity-url.md) through the usual delegation process.
1. An API can also put messages straight onto an SQS queue for your backend to consume, which absorbs bursts.

## Defaults

| Environment | Type | Rate limit (requests/s) | Burst limit |
| --- | --- | --- | --- |
| `dev`, `test` | Private | 25 | 25 |
| `perf-test` | Private | 100 | 200 |
| `ext-test`, `prod` | Public | 100 | 200 |

When the limit is exceeded the gateway returns `429 Too Many Requests`. The limits can be changed on request.

## Things to know

- The type can't be changed later. Switching between `PRIVATE` and `PUBLIC` means a new API with a new name.
- A private API is reachable from the Defra network, VPN and Zscaler. Other government networks need their source IPs
  allowed and may need upstream firewall changes.
- An unauthenticated `/documentation/` route is added and maps to `/documentation` on your service.
- Access logs are in OpenSearch under `cdp-api-gw*`. Execution logs can contain sensitive data, so they are held in S3
  and only the CDP team can read them.
- Bot control doesn't apply to the API gateway WAF.

## Build it

- [Publish an API](../../build/develop/publish-an-api.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [APIs](../../build/develop/publish-an-api.md)
- [Machine clients with Cognito](machine-clients-cognito.md)

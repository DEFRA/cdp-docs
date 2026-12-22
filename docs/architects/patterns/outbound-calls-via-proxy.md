# 🚦 Outbound calls through the proxy

**Use it when** your service calls anything outside CDP.

All outbound traffic from a tenant service goes through the CDP proxy, apart from connections to the platform's data
stores. The proxy knows which service is calling and checks the destination against that service's allow list.
Anything not on the list is blocked, and every outbound call is logged.

Almost every other pattern relies on this one: calling an API, signing users in with Defra ID or Entra ID, sending
email with GOV.UK Notify, or syncing with Dataverse.

## How it fits together

```mermaid
flowchart LR
    subgraph TASK["my-service task"]
        direction TB
        APP["my-service<br/>uses HTTP_PROXY"]:::be
        SC["Proxy sidecar<br/>localhost:3128"]:::platform
    end

    SQUID{"Squid proxy<br/>per-service allow list"}:::platform
    BLOCK["Blocked<br/>(307 redirect)"]:::platform
    CDP_SVC["Other CDP service<br/>*.cdp-int.defra.cloud"]:::be
    TGW["Transit Gateway"]:::platform
    DEFRA["Defra network<br/>including Azure private link"]:::ext
    NET["Internet<br/>via Connectivity account"]:::ext

    APP --> SC -->|"authenticated as my-service"| SQUID
    SQUID -->|"not on the list"| BLOCK
    SQUID -->|"internal CDP URL"| CDP_SVC
    SQUID -->|"allowed"| TGW
    TGW --> DEFRA
    TGW --> NET

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style TASK fill:#ffffff,stroke:#1565c0,stroke-width:2px,stroke-dasharray:4
```

## How it works on CDP

1. Every service is deployed with `HTTP_PROXY` set. For Node.js 20 and later, set `NODE_USE_ENV_PROXY=1` in
   cdp-app-config and use native `fetch`. Other clients may need setting up. See [Proxy](../../engineers/build/call-services-outside-cdp.md).
1. Some domains are allowed for every service by default, including GOV.UK Notify, Entra ID, Defra ID, Cognito and
   `.amazonaws.com`.
1. To add a domain, edit your service's file under `environments/{env}/squid` in
   [cdp-tenant-config](https://github.com/DEFRA/cdp-tenant-config) and raise a PR. A leading `.` allows all subdomains.
1. Check a service's current allow list on its **Proxy** tab in the Portal.

## Things to know

- Only ports 80 and 443 are allowed by default. Other ports, including `22` for SFTP, must be added to the service's
  config. Allowing port `22` allows SSH to every domain on your list.
- Third parties that need to allowlist CDP can be given CDP's fixed internet-facing IP addresses. They are listed in
  [Proxy](../../engineers/build/call-services-outside-cdp.md#give-your-ip-addresses-to-a-third-party).
- Calling an internal CDP URL through the proxy is fine, because it routes those directly.
- Test suites have their own allow lists, separate from the services they test.
- Your team is responsible for what is on your allow list. Keep it as short as possible.

## Build it

- [Call services outside CDP](../../engineers/build/call-services-outside-cdp.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Proxy](../../engineers/build/call-services-outside-cdp.md)
- [Accessing Azure Resources Privately](../../engineers/build/call-services-outside-cdp.md#reach-azure-resources-privately)
- [Architectural Overview: Egress](../../shared/how-cdp-works.md)

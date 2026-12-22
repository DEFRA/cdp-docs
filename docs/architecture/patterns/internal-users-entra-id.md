<!-- cspell:ignore caseworking microsoftonline -->
# 🏢 Internal users with Entra ID

**Use it when** defra staff sign in to an internal tool.

Tools for Defra staff, such as caseworking or back-office screens, are hosted on CDP but reachable only from the Defra
network. Users sign in with Defra's Entra ID (previously Azure Active Directory, AAD). Group claims in the token drive
what each user is allowed to do. The CDP Portal itself works this way.

## How it fits together

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    subgraph DEFRA["Defra network"]
        ZS(["Zscaler"]):::ext
        WAN(["icon:office Office WAN"]):::ext
        VPN(["icon:openvpn OpenVPN"]):::ext
    end
    ENTRA["icon:microsoft Entra ID"]:::ext
    subgraph CDP["CDP environment"]
        direction LR
        INT_LB["icon:waf icon:alb Internal ALB"]:::platform
        subgraph PZ["Public zone"]
            ADMIN["icon:ecs-service Admin frontend"]:::fe
        end
        subgraph PRZ["Protected zone"]
            BLB["icon:waf icon:alb Internal ALB"]:::platform
            BE["icon:ecs-service Backend"]:::be
        end
        PROXY["icon:ecs-service Squid proxy"]:::platform
    end
    ZS -->|"🔒"| INT_LB
    WAN -->|"🔒"| INT_LB
    VPN -->|"🔒"| INT_LB
    INT_LB -->|"🔒"| ADMIN
    ADMIN -->|"🔒 token"| BLB -->|"🔒"| BE
    ADMIN -->|"🔒 OIDC"| PROXY -->|"🔒"| ENTRA

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style DEFRA fill:#fffdf5,stroke:#f9a825,stroke-dasharray:4
    style CDP fill:#ffffff,stroke:#546e7a,stroke-width:2px
    style PZ fill:#f2fbfa,stroke:#00796b,stroke-dasharray:4
    style PRZ fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
```

## How it works on CDP

1. Create the internal tool as a frontend in the Portal. Without a public vanity URL it can only be reached from the
   Defra network: Zscaler, office WAN or the AWS OpenVPN.
1. Request an Entra app registration through CCoE. Prefer
   [federated credentials](../../build/develop/sign-in-users.md#set-up-a-federated-credential) to a client secret, so there is no long-lived
   secret to rotate.
1. Sign users in with OIDC. `login.microsoftonline.com` is on the default proxy allow list.
1. Authorise with the Entra group claims in the token. Pass the token to the backend and validate it there too.

## Friendly internal URLs

The default address is `my-service-admin.{env}.cdp-int.defra.cloud`. For a friendlier internal address:

- `my-service.app.defra.gov.uk`, provided by CCoE
- `my-service.aws-int.defra.cloud`, set up by the CDP team

## Things to know

- Keep admin functions out of the public frontend. A separate frontend reduces the risk of broken access control. See
  [Build an admin service](../../build/operate/inspect-data.md#build-an-admin-service-for-routine-work).
- Production break-glass access isn't for routine admin tasks, so build the operations your team needs into a tool
  like this.
- Log and [audit](../../build/operate/audit-events.md) who did what.

## Build it

- [Sign in users](../../build/develop/sign-in-users.md#sign-in-defra-staff-with-entra-id)
- [Inspect and fix data](../../build/operate/inspect-data.md#build-an-admin-service-for-routine-work)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Public and internal frontends](public-and-internal-frontends.md)
- [Federated Credentials](../../build/develop/sign-in-users.md#set-up-a-federated-credential)

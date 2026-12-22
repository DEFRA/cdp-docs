<!-- cspell:ignore autonumber -->
# 🔐 Service-to-service authentication

**Use it when** a backend must only accept calls from services it trusts.

By default any CDP service in an environment can call any backend in that environment. If your backend should only
accept calls from services it trusts, the caller can prove its identity with a short-lived token signed by AWS. The
backend checks who sent it. No shared secret has to be issued or rotated.

## How it fits together

```mermaid
sequenceDiagram
    autonumber
    box rgb(227,242,253)
    participant C as icon:ecs-service Caller
    end
    box rgb(236,239,241)
    participant STS as icon:sts AWS STS
    end
    box rgb(227,242,253)
    participant B as icon:ecs-service Backend
    end
    box rgb(236,239,241)
    participant PX as icon:ecs-service Squid proxy
    participant J as icon:internet JWKS
    end
    Note over C,J: 🔒 TLS on every call

    C->>STS: GetWebIdentityToken
    Note over C,STS: Container credentials
    STS-->>C: Signed JWT
    C->>B: Request + JWT
    B->>PX: Get public keys
    PX->>J: GET JWKS
    J-->>B: Public keys
    B->>B: Check JWT
    B->>B: Check caller
    alt Caller allowed
        B-->>C: 200 OK
    else Unknown or wrong caller
        B-->>C: 401 or 403
    end
```

## How it works on CDP

1. The calling service needs no set-up. Its container credentials, provisioned at deployment, can call STS
   `GetWebIdentityToken`.
1. The caller sets the audience to the service it is calling, and caches the token until shortly before it expires.
1. The receiving service reads `CDP_JWT_ISSUER` and `CDP_JWT_JWKS_URI` from its environment and validates the token.
   The JWKS fetch must go through the proxy.
1. The `sub` claim identifies the caller, as `arn:aws:iam::{AWS_ACCOUNT}:role/{service-name}`. Allow only the services
   you expect.

## Alternative: basic auth

A shared password stored as a secret on both services is simpler to set up. But it has to be kept in sync by hand, it
gets harder to manage as callers are added, and it only proves the caller knows the password. Prefer web identity
tokens.

## Things to know

- Tokens last at most 15 minutes. Asking for longer fails with a permission error.
- Local tools such as LocalStack don't support `GetWebIdentityToken`. Make the auth strategy switchable in config for
  local runs.
- The same token can sign in to Entra ID as a [federated credential](../../build/develop/sign-in-users.md#set-up-a-federated-credential).

## Build it

- [Call other CDP services](../../build/develop/call-other-cdp-services.md#check-whos-calling-your-backend)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Service to Service Auth](../../build/develop/call-other-cdp-services.md#check-whos-calling-your-backend)
- [Machine clients with Cognito](machine-clients-cognito.md), for callers outside CDP

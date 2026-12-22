<!-- cspell:ignore autonumber -->
# 👤 Public users with Defra ID

**Use it when** members of the public or businesses sign in.

Defra ID is Defra's strategic sign-in service for members of the public and businesses. A frontend on CDP signs users
in with OpenID Connect (OIDC). It validates the returned token, keeps the user's session in Redis, and passes the
access token to its backend.

Defra ID is run by the Defra ID team, not CDP. Onboarding is described in [Defra ID with CDP](../../engineers/build/sign-in-users.md#sign-in-the-public-with-defra-id).

## How it fits together

```mermaid
sequenceDiagram
    autonumber
    box rgb(250,250,250)
    actor U as Browser
    end
    box rgb(224,242,241)
    participant FE as my-service-frontend
    end
    box rgb(243,229,245)
    participant R as Redis
    end
    box rgb(236,239,241)
    participant PX as Outbound proxy
    end
    box rgb(255,248,225)
    participant ID as Defra ID
    end
    box rgb(227,242,253)
    participant BE as my-service-backend
    end

    U->>FE: GET /account
    FE-->>U: 302 to Defra ID authorise URL
    U->>ID: Sign in
    ID-->>U: 302 to /auth/callback?code=...
    U->>FE: GET /auth/callback?code=...
    FE->>PX: Exchange code for tokens
    PX->>ID: POST token endpoint
    ID-->>FE: ID token + access token
    FE->>PX: Fetch signing keys (JWKS)
    PX->>ID: GET JWKS
    FE->>FE: Validate signature, issuer, audience
    FE->>R: Store session (tokens, user, organisation)
    FE-->>U: Set-Cookie: session=key
    U->>FE: GET /my-applications
    FE->>BE: GET /applications (Bearer access token)
    BE->>BE: Validate token, check organisation
    BE-->>FE: Applications
```

## How it works on CDP

1. Request an OIDC client from the Defra ID team. Register the callback URL for each environment, plus `localhost` for
   local development.
1. Store the client secret as a service secret in the Portal.
1. The Defra ID domains for each environment are already on the default
   [proxy allow list](../../engineers/build/call-services-outside-cdp.md#already-allowed), so token and key calls work without
   changes.
1. Users go to Defra ID directly in their browser. Only the frontend's server-side calls go through the proxy.

## Environments

| Environment | Defra ID used |
| --- | --- |
| `dev` | [CDP Defra ID stub](https://github.com/DEFRA/cdp-defra-id-stub) |
| `test` | Defra ID test |
| `perf-test`, `ext-test` | Defra ID pre-production |
| `prod` | Defra ID live |

## Things to know

- The backend should validate the access token as well. A valid frontend session isn't enough on its own, because
  any CDP service can call your backend by default.
- Users usually act for an organisation. Read the organisation relationships from the token and enforce them in the
  backend.
- For reference implementations see [marine-licensing-frontend](https://github.com/DEFRA/marine-licensing-frontend)
  and [cdp-defra-id-demo](https://github.com/DEFRA/cdp-defra-id-demo).

## Build it

- [Sign in users](../../engineers/build/sign-in-users.md#sign-in-the-public-with-defra-id)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Frontend session state](frontend-session-state.md)
- [Public and internal frontends](public-and-internal-frontends.md)

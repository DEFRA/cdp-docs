<!-- cspell:ignore autonumber -->
# 🔌 Machine clients with Cognito

**Use it when** systems outside CDP call your API without a user.

Systems outside CDP, such as another department, a data centre or a third-party integration, call a backend through
an [API gateway](api-gateway.md). The API is protected by AWS Cognito using the OAuth 2.0 client credentials flow. Each
client gets a client ID and secret, swaps them for a short-lived access token, and sends that token with every call.

This is for machine-to-machine access only. Cognito user sign-in isn't supported.

## How it fits together

```mermaid
sequenceDiagram
    autonumber
    box rgb(255,248,225)
    participant X as icon:internet Client
    end
    box rgb(236,239,241)
    participant COG as icon:cognito Cognito
    participant GW as icon:api-gateway API Gateway
    end
    box rgb(227,242,253)
    participant B as icon:ecs-service Backend
    end
    Note over X,B: 🔒 TLS on every call

    X->>COG: Client ID + secret
    COG-->>X: Access token
    X->>GW: Request + token
    GW->>GW: WAF, throttle, check token
    alt Token valid
        GW->>B: Request
        B-->>GW: Response
        GW-->>X: Response
    else Missing or invalid token
        GW-->>X: 401 Unauthorized
    end
```

The client requests its token from `/oauth2/token` with `grant_type=client_credentials`. The token's scope is
`my-service-backend-resource-srv/access`.

## How it works on CDP

1. Ask in #cdp-support for an API with Cognito enabled. Cognito is on by default for new APIs.
1. The CDP team creates an app client for each consumer and gives you the credentials to pass on.
1. Each environment has its own token URL, such as
   `https://my-service-backend-{suffix}.auth.eu-west-2.amazoncognito.com/oauth2/token`.
1. API gateway validates the token before the request reaches your service. Your backend can apply finer-grained rules
   using the client ID in the token.

## Things to know

- Client secrets are rotated periodically. Old and new credentials both work for a grace period, typically 7 to 14
  days. Consumers must switch before the cut-off.
- The `/documentation/` endpoint is always unauthenticated.
- Token requests per client are shown on a Grafana dashboard. See
  [Cognito Client Usage](../../build/develop/manage-api-credentials.md).
- A service on CDP calling another service on CDP doesn't need this. Use
  [service-to-service authentication](service-to-service-authentication.md) instead.

## Build it

- [Publish an API](../../build/develop/publish-an-api.md)
- [Manage API credentials](../../build/develop/manage-api-credentials.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [API gateway](api-gateway.md)
- [APIs](../../build/develop/publish-an-api.md)

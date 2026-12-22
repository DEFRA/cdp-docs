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
    participant X as External client
    end
    box rgb(236,239,241)
    participant COG as Cognito token endpoint
    participant GW as API gateway + WAF
    end
    box rgb(227,242,253)
    participant B as my-service-backend
    end

    X->>COG: POST /oauth2/token<br/>grant_type=client_credentials<br/>client ID + secret
    COG-->>X: Access token<br/>scope my-service-backend-resource-srv/access
    X->>GW: GET /things + Authorization: Bearer token
    GW->>GW: WAF rules, throttling, validate token
    alt Token valid
        GW->>B: Pass request through ({proxy+})
        B-->>GW: Response
        GW-->>X: Response
    else Missing or invalid token
        GW-->>X: 401 Unauthorized
    end
```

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
  [Cognito Client Usage](../../engineers/build/manage-api-credentials.md).
- A service on CDP calling another service on CDP doesn't need this. Use
  [service-to-service authentication](service-to-service-authentication.md) instead.

## Build it

- [Publish an API](../../engineers/build/publish-an-api.md)
- [Manage API credentials](../../engineers/build/manage-api-credentials.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [API gateway](api-gateway.md)
- [APIs](../../engineers/build/publish-an-api.md)

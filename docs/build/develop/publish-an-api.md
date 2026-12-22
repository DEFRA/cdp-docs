# 🚪 Publish an API

Let systems outside CDP call your backend through an API gateway, give each caller its own credentials, and publish
your API's documentation.

**How to get it:** 🟡 On request. The CDP team creates the gateway. You then manage your callers' credentials
yourself.

> [!TIP]
> **You don't need a gateway for calls between CDP services.** Frontends and other backends call your backend
> directly. See [Call other CDP services](call-other-cdp-services.md).

🧩 **Design patterns:** [API gateway](../../architecture/patterns/api-gateway.md) and
[Machine clients with Cognito](../../architecture/patterns/machine-clients-cognito.md): how the pieces fit together, and
what to decide first.

## Choose private or public

| | 🔒 Private | 🌍 Public |
| --- | --- | --- |
| Reachable from | The Defra network, the AWS VPN, and Zscaler | The internet |
| Environments | All | `ext-test` and `prod`. Non-production environments get a private gateway, for development |

Every gateway has:

- TLS 1.2 or 1.3, and a web application firewall
- authentication with Amazon Cognito, unless you agree otherwise with the CDP team
- an internal address
- an optional [vanity URL](../release/put-your-service-on-the-internet.md)

If you later need to change a gateway from private to public, or the other way round, talk to the CDP team.

## Request a gateway

Post this in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6):

```text
Hello CDP Support 👋
Please can I request a REST API for the following:

- Backend service name: <your backend>
- API type: PRIVATE or PUBLIC
- Environments: <where you need it>
```

The CDP team can also create a gateway that puts requests straight onto an SQS queue. To ask for one, give the queue
name instead of the API type.

### What you get

Your gateway's internal address follows the service name:

```text
https://bee-health-api.api.<environment>.cdp-int.defra.cloud
```

This address resolves only inside the Defra network. Public callers use your vanity URL.

The gateway passes **every path and method** straight through to your backend (a "greedy proxy"). It doesn't check or
change requests or responses, so your backend decides which endpoints exist and who can use them.

| Setting | Default | Change it by |
| --- | --- | --- |
| Authentication | Cognito, `client_credentials` flow | Pull request to `cdp-tenant-config`. See [Turn off authentication](#turn-off-authentication) |
| Rate limit (requests per second) | 25 in `dev` and `test`; 100 in `perf-test`, `ext-test`, `prod` | Asking the CDP team |
| Burst limit | 25 in `dev` and `test`; 200 in `perf-test`, `ext-test`, `prod` | Asking the CDP team |
| Compression | Responses over 1 MB | Asking the CDP team, up to 10 MB |
| Documentation | `/documentation/` is public and maps to `/documentation` on your service | Pull request to `cdp-tenant-config` |

Callers that go over the limits get `429 Too Many Requests`. Each gateway's definition, in OpenAPI YAML, is in
[`cdp-tenant-config`](https://github.com/DEFRA/cdp-tenant-config/tree/main/environments/dev/apis) under
`environments/<env>/apis`.

One gateway can route different paths to different backends. If you might do that later, choose a vanity URL that
names the whole API, not one service. The gateway stays tied to the service it was created for, so that service can't
be removed while the gateway is in use.

## Give callers credentials

Gateways use machine-to-machine authentication: each calling system is a Cognito **app client** with an ID and a
secret. There are no user sign-ins. A caller:

1. sends its client ID and secret to your Cognito token URL, and gets an access token
2. calls your API with the token in the `Authorization: Bearer` header

The token URL can't be changed to your own address. Cognito only supports custom sign-in addresses in AWS's US
regions, and CDP runs in London. For people signing in, use [Defra ID or Entra ID](sign-in-users.md) instead.

```mermaid
sequenceDiagram
    box rgb(255,248,225)
    participant C as icon:internet Client
    end
    box rgb(236,239,241)
    participant CG as icon:cognito Cognito
    participant GW as icon:api-gateway API Gateway
    end
    box rgb(227,242,253)
    participant BE as icon:ecs-service Backend
    end
    Note over C,BE: 🔒 TLS on every call
    C->>CG: Client ID + secret
    CG-->>C: Access token
    Note over C: Cache the token
    C->>GW: Request + token
    GW->>BE: If valid
```

### Token URLs

Each environment's token URL ends in the same five-character code as its bucket names:

| Environment | Token URL for `bee-health-api` |
| --- | --- |
| `dev` | `https://bee-health-api-c63f2.auth.eu-west-2.amazoncognito.com/oauth2/token` |
| `test` | `https://bee-health-api-6bf3a.auth.eu-west-2.amazoncognito.com/oauth2/token` |
| `perf-test` | `https://bee-health-api-05244.auth.eu-west-2.amazoncognito.com/oauth2/token` |
| `ext-test` | `https://bee-health-api-8ec5c.auth.eu-west-2.amazoncognito.com/oauth2/token` |
| `prod` | `https://bee-health-api-75ee2.auth.eu-west-2.amazoncognito.com/oauth2/token` |

The token's scope is `bee-health-api-resource-srv/access`. Token URLs can't be given a custom address.

> [!TIP]
> **Tell callers to cache their token** and reuse it until shortly before `expires_in` runs out. AWS charges for every
> token request, there's a shared limit on how fast tokens can be requested, and a new token for every call makes
> every call slower.

### Create and manage app clients

Your service creates, rotates, and deletes its own app clients through the CDP credentials API, or the CDP team can
manage them for you. A client's secret is shown only once, and a user pool holds at most 1,000 clients. See
[Manage API credentials](manage-api-credentials.md).

## Publish your documentation

Your gateway serves `/documentation/` without authentication, from `/documentation` on your service. What you put
there, and how you generate it, is up to you. You can point it elsewhere, or remove it, with a pull request to the
gateway's definition.

To list your API in the **CDP API Hub**, where other Defra teams can browse it:

1. In [`cdp-tenant-config`](https://github.com/DEFRA/cdp-tenant-config), add this to `tenants/<service>.json`:

   ```json
   "api_docs": {
     "url": "/openapi/v1.json",
     "doc_type": "openapi",
     "internal": true
   }
   ```

   `url` is the path on your service to an OpenAPI or Swagger document. For documentation hosted elsewhere, such as
   GitHub, set `doc_type` to `hosted` and `url` to the full address.

2. Open a pull request, and post it in #cdp-support.

The API Hub shows the documentation of the version running in each environment, at
`https://cdp-api-hub.<environment>.cdp-int.defra.cloud/hub/internal`. It's only reachable on the Defra network.

## Monitor it

| What | Where |
| --- | --- |
| Access logs | OpenSearch, index `cdp-api-gw*`. Filter by `api_gw_name` (`<service>-private` or `<service>-public`) or `domain` |
| Execution logs | Not in OpenSearch, because they can contain sensitive data. Ask the CDP team |
| Token requests | Grafana: **`<service> (cognito clients)`**, created automatically for gateways using Cognito |
| Gateway metrics | A Grafana dashboard, on request: give the CDP team the API name, service, and environment |

The Cognito dashboard shows token requests, which happen before a call reaches your gateway. A caller using an old
secret shows up there, but never in your access logs. Its data is 15 to 20 minutes behind.

## Turn off authentication

Whether your API needs authentication is your team's decision, based on your service's security needs. To remove
Cognito, open a pull request to `cdp-tenant-config` for each environment:

1. In `apis/auth/<service>.json`, set `"identities": []`.
2. In `apis/<service>.json`, remove the `security` section from `paths./{proxy+}.x-amazon-apigateway-any-method`, and
   remove `components.securitySchemes`.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| A private API isn't reachable | The caller isn't on the Defra network, the AWS VPN, or Zscaler | Give the CDP team the caller's source IP addresses. Firewall changes outside CDP may also be needed |
| `401` or `403` from the gateway | The token is missing, expired, or for another API | Check the caller gets a token from your token URL and sends it as a bearer token |
| Token requests fail, but nothing is in your access logs | The caller is using an old or wrong secret | Check the **Failed requests** panel on the Cognito dashboard, then send the caller the current secret |
| `429 Too Many Requests` | The caller is over the rate or burst limit | Ask the callers to slow down, or ask the CDP team to raise the limits |
| `403` from the credentials API | The request isn't signed correctly, or your role isn't allowed | Sign with service `execute-api` in `eu-west-2`. If the signing is right, ask the CDP team |
| A created client is missing from the response | It already existed | Use **list** to see it. Its secret can only be replaced by **rotate** |
| **Docs unavailable** in the API Hub | The service isn't running, or the docs path is wrong or needs sign-in | Check the service is deployed, and the path is relative and unauthenticated |

## Related

- [Call other CDP services](call-other-cdp-services.md): calls inside CDP, with no gateway
- [Put your service on the internet](../release/put-your-service-on-the-internet.md): vanity URLs and WAF rules

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Develop | 8 of 16 | [Call other CDP services](call-other-cdp-services.md) | **[Manage API credentials](manage-api-credentials.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

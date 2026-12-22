<!-- cspell:ignore amzn amazoncognito -->

# 🔑 Manage API credentials

Create, rotate, and delete the Cognito app clients that let other systems call your API, and check how those clients
use them.

**How to get it:** 🔵 Self-service, through the CDP credentials API, for any service with an authenticated
[API gateway](publish-an-api.md). 🟡 On request, if you'd rather the CDP team manage clients for you.

🧩 **Design pattern:** [Machine clients with Cognito](../../architects/patterns/machine-clients-cognito.md): how the
pieces fit together, and what to decide first.

## How API credentials work

Each service with an authenticated API gateway has its own **Cognito user pool**, named after the service. Each system
that calls your API is an **app client** in that pool, with:

- a **client ID** and **client secret**, which the caller exchanges for an access token
- the scope `<service>-resource-srv/access`
- the `client_credentials` flow only: these are machine-to-machine credentials, not user sign-ins

The caller sends its ID and secret to your Cognito token URL, gets an access token, and calls your API with it. Token
URLs and the full flow are on [Publish an API](publish-an-api.md#give-callers-credentials).

There are two ways to manage app clients:

| | Self-service, with the credentials API | Managed by the CDP team |
| --- | --- | --- |
| Who creates clients | Your service, when it needs to | The CDP team, from a list in `cdp-tenant-config` |
| Who gets the secret | Your service, in the API's response | You, from the CDP team |
| Rotation | When you choose | When the CDP team schedules it. They tell you the new ID and secret, and old ones keep working for 7 to 14 days |
| Use it when | You onboard callers often, or want to control rotation | You have a few fixed callers |

The rest of this page covers the credentials API.

## Before you start

- Your service has an API gateway that uses Cognito. See [Publish an API](publish-an-api.md).
- Your service calls the API with its own AWS identity. A service can always manage its own user pool. To manage
  another service's pool, such as from a central [admin service](../operate/inspect-data.md#build-an-admin-service-for-routine-work),
  ask in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6).

## Call the credentials API

The API's address is in your service's `CDP_API_BASE_URL` environment variable, such as
`https://cdp-mono-lambda.api.dev.cdp-int.defra.cloud`.

There's no API key or token. You **sign each request** with your service's AWS credentials, using AWS Signature
Version 4:

| Setting | Value |
| --- | --- |
| Service name | `execute-api` |
| Region | `eu-west-2` |
| Credentials | Your service's own, from the AWS SDK's default provider. Never hard-code keys |
| `Content-Type` | `application/json` on every `POST` |
| Timeout | Allow up to 120 seconds |
| Rate | 25 requests a second, with bursts of 200 |

The signature covers the method, path, headers, and body, so sign the request last, and send it straight away.

```javascript
import { SignatureV4 } from '@aws-sdk/signature-v4'
import { defaultProvider } from '@aws-sdk/credential-provider-node'
import { HttpRequest } from '@smithy/protocol-http'
import { Sha256 } from '@aws-crypto/sha256-js'

const signer = new SignatureV4({
  credentials: defaultProvider(),
  region: 'eu-west-2',
  service: 'execute-api',
  sha256: Sha256
})

export async function callCredentialsApi(method, path, payload) {
  const { hostname } = new URL(process.env.CDP_API_BASE_URL)
  const body = payload ? JSON.stringify(payload) : undefined
  const headers = { host: hostname }
  if (body) {
    headers['Content-Type'] = 'application/json'
    headers['Content-Length'] = Buffer.byteLength(body).toString()
  }

  const signed = await signer.sign(new HttpRequest({ method, protocol: 'https:', hostname, path, headers, body }))
  const response = await fetch(`https://${hostname}${path}`, {
    method: signed.method,
    headers: signed.headers,
    body: signed.body
  })

  const result = await response.json()
  if (!response.ok) {
    // x-amzn-RequestId identifies the request in CDP's logs. Quote it if you ask for help.
    throw new Error(`Credentials API ${response.status}, request ${response.headers.get('x-amzn-RequestId')}`)
  }
  return result
}
```

**Check it worked:** list your clients. A new pool returns an empty `client_details` list:

```javascript
await callCredentialsApi('GET', '/tenants/services/bee-health-api/user-pool/fetch-details')
```

### Try it from CDP Terminal

Outside `prod`, you can call the API from [CDP Terminal](../operate/use-cdp-terminal.md), which has your
service's permissions:

```bash
eval "$(aws configure export-credentials --format env)"
curl --aws-sigv4 "aws:amz:eu-west-2:execute-api" \
  --user "${AWS_ACCESS_KEY_ID}:${AWS_SECRET_ACCESS_KEY}" \
  --header "x-amz-security-token: ${AWS_SESSION_TOKEN}" \
  "https://cdp-mono-lambda.api.${ENVIRONMENT}.cdp-int.defra.cloud/tenants/services/${SERVICE}/user-pool/fetch-details"
```

Using Terminal in `prod` needs [break-glass access](../operate/inspect-data.md#get-emergency-access-to-production), so
manage production clients from your service.

## What you can do

Every path starts `/tenants/services/<service>/user-pool/`, where `<service>` is the service that owns the pool.

| Task | Method and path | Body |
| --- | --- | --- |
| [Create clients](#create-clients) | `POST create-clients` | `{"client_names": ["port-bristol"]}` |
| [List clients](#list-and-look-up-clients) | `GET fetch-details` | None. Optional `page_size` (up to 60) and `next_token` query parameters |
| [Look up one client](#list-and-look-up-clients) | `GET clients/<client-id>/fetch-details` | None |
| [Rotate secrets](#rotate-a-secret-without-downtime) | `POST rotate-client-credentials` | `{"client_names": ["port-bristol"]}` |
| [Remove old secrets](#rotate-a-secret-without-downtime) | `POST purge-old-client-credentials` | `{"client_names": ["port-bristol"]}`, optionally with `creation_cutoff` |
| [Delete clients](#delete-clients) | `POST delete-clients` | `{"client_names": ["port-bristol"]}` |

Every change is **safe to repeat**. Creating a client that exists, or rotating or deleting one that doesn't, does
nothing and succeeds. Fields not listed are ignored, so a misspelt field name makes a call silently do nothing.

Create, rotate, purge, and delete all return the same shape:

```json
{
  "cognito_user_pool_id": "eu-west-2_EXAMPLE01",
  "request_id": "7ac6090a4a02401d9ed283f651e2074c",
  "tenant_service_name": "bee-health-api",
  "client_details": [
    { "client_name": "port-bristol", "client_id": "1a2b3c4d5e6f7g8h9i0j1k2l3m", "client_secret": "…" }
  ]
}
```

`client_secret` is only filled in by create and rotate. It's `null` everywhere else.

### Create clients

Name each client after the system that will use it, such as `port-bristol`, so you can tell them apart on your
dashboard.

```javascript
const { client_details: created } = await callCredentialsApi(
  'POST',
  '/tenants/services/bee-health-api/user-pool/create-clients',
  { client_names: ['port-bristol', 'port-liverpool'] }
)
```

The response lists only the clients it **created**, each with its secret. A client that already existed isn't
listed, so an empty list means every client already existed.

> [!WARNING]
> **A secret is returned once, and can't be read back.** Pass it to the caller securely, or store it as a secret
> straight away. Never log the response, or paste it into a ticket. If a secret is lost, rotate it.

### List and look up clients

`fetch-details` lists the clients in your pool, up to 60 at a time. Keep requesting with the `next_token` from each
response until it's `null`. If you get `429`, use a smaller `page_size`.

`clients/<client-id>/fetch-details` returns one client's settings: its OAuth flows and scopes, token lifetimes, and
when it was created and last changed. It returns `404` if the client isn't in your pool.

Both show each client's **secrets** as an ID and creation date. Neither returns the secrets themselves.

### Rotate a secret without downtime

Rotating issues a new secret and keeps the old one working, so the caller can switch without an outage:

1. Call `rotate-client-credentials`, and send the new secret to the caller.
2. Wait for the caller to switch to the new secret.
3. Check it's working. Look up the client to see its secrets and their dates, and check the
   [dashboard](#monitor-how-clients-use-their-credentials) for failed token requests.
4. Call `purge-old-client-credentials` to remove the old secret.

A client holds **two secrets at most**. If you rotate a client that already has two, the oldest is removed without
warning, and any caller still using it starts to fail. So always finish a rotation with a purge.

Purge never removes a client's newest secret. To remove only secrets created before a certain time, add
`creation_cutoff`, such as `"2026-12-21T09:00:00Z"`.

### Delete clients

`delete-clients` always returns an **empty** `client_details` list, however many clients it deleted. Check with
`fetch-details`.

A user pool holds at most **1,000** app clients. Once it's full, you can't create any more until you delete some. The
dashboard's **Clients going idle** panel suggests which.

## Monitor how clients use their credentials

Every service with an API gateway has a Grafana dashboard called **`<service> (cognito clients)`**. It shows the
first step of each call, when a client asks Cognito for a token. Calls to your API itself are on your API gateway
dashboard.

| Panel | Use it to |
| --- | --- |
| **Token requests per client**, **Top 10 clients by requests** | Find clients asking for tokens too often |
| **Clients in time range** | See each client's requests, failures, tokens an hour, and when it was last used |
| **Failed requests**, **Failed token requests by status** | Spot clients using an old or wrong secret, such as after a rotation. These failures never reach your API, so they aren't in your API logs |
| **Clients going idle** | Find clients used in the last 30 days but not the last 7, to delete |
| **App clients in user pool**, **App clients vs quota** | See how full your pool is. Yellow at 50%, red at 80% |
| **Peak RPS for the user pool domain vs quota** | See how close you are to Cognito's request rate limit |

Things to know:

- Token data is 15 to 20 minutes behind, and counted in 5-minute windows.
- The number of app clients is counted once a day, at about 06:00 UTC. For the current list, call `fetch-details`.
- Only clients that have asked for a token appear. A client's name can show as `unknown` for a while.

### Make callers cache their tokens

AWS charges for every token request, and every caller shares Cognito's request rate limit. A caller should get a
token, keep it, and reuse it until shortly before it expires: the token response's `expires_in` gives its lifetime in
seconds. A high **tokens per hour** figure usually means a caller isn't doing this.

### Get alerts

| Alert | How to get it |
| --- | --- |
| A client makes too many token requests in an hour | Ask in #cdp-support, with your service and environments. It fires for each client over the threshold (1,000 requests an hour by default, for 5 minutes), and counts failed requests too |
| Your pool has more than a set number of clients | Build it yourself, as an [advanced custom alert](../operate/metrics-and-alerts.md#build-an-alert), using the settings below |

For a client count alert, use these settings:

| Setting | Value |
| --- | --- |
| Data source | **CDP Prometheus** |
| Query | `last_over_time(cognito_user_pool_app_clients{user_pool_name="<service>"}[26h])` |
| Condition | **Is above** your threshold, such as `500` |
| Pending period | `0s` |
| No data | **Normal** |

The query must use `last_over_time` over 26 hours, because the count is only taken once a day.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| `403` | The request isn't signed, the signature is wrong, your clock is out, or your service isn't allowed to manage this pool | Sign with `execute-api` and `eu-west-2`, sign last, and send straight away. If it still fails, ask the CDP team to check your access |
| `400` | The body doesn't match, `creation_cutoff` isn't a valid date, or the service has no user pool | Check the body. Check your API gateway uses Cognito |
| `400` or `500` with the right body | The service name in the path is misspelt | Check the path. It isn't checked separately |
| `404` | The client ID isn't in your pool (looking up one client only) | Check the ID with `fetch-details` |
| `415` | `Content-Type` isn't `application/json` | Set it on every `POST` |
| `429` | Over 25 requests a second | Wait and try again, or use a smaller `page_size` |
| `500` | Something went wrong in the API | Ask in #cdp-support, quoting the `x-amzn-RequestId` header |
| `create-clients` returns an empty list | Every client already existed | Look them up with `fetch-details`. Rotate if you need new secrets |
| A call succeeds but changes nothing | A field name is misspelt, so it was ignored | Check the field names |
| A caller suddenly can't get a token | Its secret was removed: you purged, or rotated a client that already had two secrets | Rotate again, and send the caller the new secret |
| You can't create clients | The pool has 1,000 clients | Delete idle clients |

## Related

- [Publish an API](publish-an-api.md): request a gateway, and how callers get tokens
- [Use metrics and alerts](../operate/metrics-and-alerts.md): build and promote alerts
- [Limits](../reference/limits.md#rate-limits): every rate limit in one place

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Build | 9 of 16 | [Publish an API](publish-an-api.md) | **[Call services outside CDP](call-services-outside-cdp.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

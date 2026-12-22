# 🔗 Call other CDP services

Call another service on CDP directly by its internal address, and, on the receiving side, check which service is
calling before you trust the request.

**How to get it:** 🟢 Automatic. Every service has an internal address, and every service can get a token that proves
its identity. You don't need an API gateway to call between CDP services.

🧩 **Design patterns:**
[Service-to-service authentication](../../architects/patterns/service-to-service-authentication.md) and
[Frontend, backend, and database](../../architects/patterns/frontend-backend-mongo.md): how the pieces fit together, and
what to decide first.

## Call a service by its address

Every service has an address in each environment, in this form:

```text
https://<service-name>.<environment>.cdp-int.defra.cloud
```

For example, `bee-health-api` in `dev` is at `https://bee-health-api.dev.cdp-int.defra.cloud`. Frontends call backends
this way, and backends call each other the same way.

1. Put the address of each service you call in your
   [configuration](configure-your-service.md#set-configuration), once per environment:

   ```dotenv
   # services/bee-health-frontend/dev/bee-health-frontend.env
   BEE_HEALTH_API_URL=https://bee-health-api.dev.cdp-int.defra.cloud
   ```

2. Call it with your HTTP client as normal:

   ```javascript
   const response = await fetch(`${config.get('beeHealthApiUrl')}/hives/123`)
   ```

You don't need to change anything for the proxy. Calls to internal addresses go direct, and if a call does reach the
proxy, the proxy sends it straight on to the right service.

> [!NOTE]
> Backends are locked down: their addresses work only for other services inside CDP. To let callers outside CDP use
> your backend, see [Publish an API](publish-an-api.md). To call one yourself while debugging, use a
> [Developer API key](#call-your-service-from-your-own-machine).

## Check who's calling your backend

By default, **any service in the same environment can call your backend**. If your backend holds sensitive data or
makes changes, accept only the services you trust.

There are two ways to do it:

| Approach | How it works | Use it when |
| --- | --- | --- |
| ✅ **AWS web identity tokens** (recommended) | The caller gets a short-lived token, signed by AWS, that names the calling service. The backend checks the signature and the name | Almost always. There are no credentials to issue or keep in step |
| Basic authentication | Both services hold the same password, set as a [secret](configure-your-service.md#add-a-secret) | A quick start with one caller. It proves the caller knows the password, not who it is |

Web identity tokens use the AWS credentials every service already has, so there's nothing to request from CDP.

```mermaid
sequenceDiagram
    box rgb(224,242,241)
    participant FE as bee-health-frontend
    end
    box rgb(236,239,241)
    participant STS as AWS STS
    end
    box rgb(227,242,253)
    participant BE as bee-health-api
    end
    FE->>STS: GetWebIdentityToken (audience: bee-health-api)
    STS-->>FE: Signed token naming bee-health-frontend
    FE->>BE: Request with Authorization: Bearer <token>
    BE->>BE: Check signature, issuer, audience, and caller
    BE-->>FE: Response, or 401 if the check fails
```

### Send a token from the calling service

1. Install the AWS STS client:

   ```bash
   npm install @aws-sdk/client-sts
   ```

2. Create one STS client when your service starts. A Hapi plugin lets you close it cleanly on shutdown and mock it in
   tests:

   ```javascript
   import { STSClient } from '@aws-sdk/client-sts'

   export const awsClients = {
     plugin: {
       name: 'aws-clients',
       register(server) {
         const sts = new STSClient()
         server.decorate('server', 'sts', sts)
         server.decorate('request', 'sts', () => sts, { apply: true })
         server.events.on('stop', () => sts.destroy())
       }
     }
   }
   ```

3. Get a token, naming the service you're calling as the audience:

   ```javascript
   import { GetWebIdentityTokenCommand } from '@aws-sdk/client-sts'

   export async function getToken(sts, audience) {
     const { WebIdentityToken } = await sts.send(
       new GetWebIdentityTokenCommand({
         Audience: [audience], // the service you're calling, e.g. 'bee-health-api'
         SigningAlgorithm: 'RS256', // or 'ES384'
         DurationSeconds: 300 // 15 minutes (900) at most
       })
     )
     return WebIdentityToken
   }
   ```

4. Send it as a bearer token:

   ```javascript
   const token = await getToken(request.sts, 'bee-health-api')
   const response = await fetch(`${apiUrl}/hives/123`, {
     headers: { Authorization: `Bearer ${token}` }
   })
   ```

If you call the backend often, cache the token and reuse it until it's close to expiring, for example with Hapi's
server cache.

### Check the token in the receiving service

The receiving service checks four things: the token's signature, its issuer, its audience (your service), and its
subject (the caller). CDP sets the values you need in every service's environment:

| Variable | Contains |
| --- | --- |
| `CDP_JWT_ISSUER` | The issuer to check tokens against |
| `CDP_JWT_JWKS_URI` | Where to get the public keys that check signatures |
| `CDP_JWT_OIDC_URL` | The OpenID configuration, if your library prefers it to the two above |
| `AWS_ACCOUNT` | The environment's AWS account, which is part of each caller's identity |

Each caller's identity, in the token's `sub` field, has this form:

```text
arn:aws:iam::<AWS_ACCOUNT>:role/<calling-service-name>
```

The example below is a Hapi authentication scheme using [`jose`](https://github.com/panva/jose). It accepts only
`bee-health-frontend`:

```javascript
import Boom from '@hapi/boom'
import { jwtVerify, createRemoteJWKSet } from 'jose'

const allowedCallers = ['bee-health-frontend']

export const jwtAuth = {
  plugin: {
    name: 'jwt-auth',
    register(server) {
      // Fetching keys goes outside CDP, so it must use the proxy (see the note below)
      const jwks = createRemoteJWKSet(new URL(config.get('auth.jwksUri')))
      const account = config.get('awsAccount')

      server.auth.scheme('cdp-service', () => ({
        authenticate: async (request, h) => {
          const header = request.headers.authorization
          if (!header?.startsWith('Bearer ')) throw Boom.unauthorized(null, 'Bearer')

          try {
            const { payload } = await jwtVerify(header.slice(7), jwks, {
              issuer: config.get('auth.issuer'), // CDP_JWT_ISSUER
              audience: 'bee-health-api', // this service
              algorithms: ['RS256']
            })
            const caller = payload.sub.split('/').pop()
            if (payload.sub !== `arn:aws:iam::${account}:role/${caller}` || !allowedCallers.includes(caller)) {
              throw new Error(`Caller not allowed: ${payload.sub}`)
            }
            return h.authenticated({ credentials: { caller } })
          } catch {
            throw Boom.unauthorized('Invalid token', 'Bearer')
          }
        }
      }))
      server.auth.strategy('cdp-service', 'cdp-service')
    }
  }
}
```

Then protect a route with `options: { auth: 'cdp-service' }`, or make it the default strategy for every route.

> [!IMPORTANT]
> The public keys are hosted by AWS outside CDP, so the request for them **must go through the proxy**. With Node.js's
> built-in proxy support (`NODE_USE_ENV_PROXY=1`, the default in current templates), `fetch` uses it automatically.
> Older services using `global-agent` or Wreck may need extra setup. See
> [Call services outside CDP](call-services-outside-cdp.md#make-your-http-client-use-the-proxy).

The token also contains the caller's service name in a friendlier form, under
`https://sts.amazonaws.com/` → `principal_tags` → `ServiceName`, if you'd rather check that.

### Run it locally

Local AWS emulators such as Floci and LocalStack don't support `GetWebIdentityToken`. Add a configuration setting that
turns the token check off, or swaps it for a fixed test token, so you can run both services on your machine.

## Call your service from your own machine

To call a backend in a CDP environment yourself, for example from `curl` or Postman while you debug, use a personal
**Developer API key**.

1. In the [CDP Portal](https://portal.cdp-int.defra.cloud/user-profile#developer-api-key), open your user profile and
   go to **Generate API key**.
2. Choose the environment, generate the key, and store it somewhere safe, such as a local `.env` file that isn't
   committed.
3. Call the service through the ephemeral protected endpoint, with the key in the `x-api-key` header:

   ```bash
   curl -H "x-api-key: $CDP_API_KEY" \
     https://ephemeral-protected.api.dev.cdp-int.defra.cloud/bee-health-api/health
   ```

| Environment | Key lasts |
| --- | --- |
| `dev`, `test`, `perf-test`, `ext-test` | 24 hours |
| `prod` | 2 hours, and only through [break-glass access](../operate/inspect-data.md) |

> [!WARNING]
> The key is tied to you, and every use is monitored. Don't use it in a deployed service or automated tests, or as a
> way round building authentication or admin features. In production it's for emergencies only.

Responses over about 4.5 MB aren't supported: they return `413 Payload Too Large`, or `502 Bad Gateway` if they're
much larger.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| `no identity-based policy allows the sts:GetWebIdentityToken action` | `DurationSeconds` is over 900, or you set `Tags` | Use 900 seconds or less, and don't set tags |
| Every request gets `401` | The audience doesn't match, or the caller isn't on your list | Check the caller's `Audience` matches the name the receiver expects. Log the token's `sub` |
| Token checks hang or time out | The request for public keys isn't using the proxy | Make your HTTP client [use the proxy](call-services-outside-cdp.md#make-your-http-client-use-the-proxy) |
| A call works in `dev` but fails in `test` | The address is hard-coded, or set only for `dev` | Set the address in each environment's configuration |
| Token requests fail locally | Local AWS emulators don't support web identity tokens | Turn the check off locally through configuration |
| `413` or `502` using a Developer API key | The response is over about 4.5 MB | Test large responses another way, such as from CDP Terminal |

## Related

- [Publish an API](publish-an-api.md): letting callers outside CDP use your backend
- [Call services outside CDP](call-services-outside-cdp.md): the proxy and allow lists
- [Sign in users](sign-in-users.md): federated credentials, which use the same AWS tokens to call Microsoft APIs

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Build | 7 of 16 | [Use S3 buckets](use-s3-buckets.md) | **[Publish an API](publish-an-api.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

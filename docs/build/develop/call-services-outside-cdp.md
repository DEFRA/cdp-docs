<!-- cspell:ignore microsoftonline cpdev dcidmtest dcidmpreprod dcidm clogin -->

# 🌐 Call services outside CDP

Call an API, website, SFTP server, or Azure resource outside CDP. Every outbound call goes through CDP's proxy, and
reaches only the domains on your service's **allow list**.

**How to get it:** 🟢 Automatic, plus a pull request for each new domain. Every service and test suite has the proxy
from the day it's created.

To call something outside CDP:

1. [Check whether it's already allowed](#already-allowed). If it is, skip to step 3.
2. [Add its domain to your allow list](#add-a-domain-to-your-allow-list) in each environment that needs it.
3. [Make sure your HTTP client uses the proxy](#make-your-http-client-use-the-proxy). Current templates already do.
4. [Test the connection](#test-a-connection-from-cdp-terminal) from CDP Terminal.

🧩 **Design patterns:** [Outbound calls through the proxy](../../architecture/patterns/outbound-calls-via-proxy.md) and
[Dynamics and Dataverse](../../architecture/patterns/dynamics-dataverse.md): how the pieces fit together, and what to
decide first.

## How outbound calls work

Services on CDP can't reach the internet directly. The proxy checks each outbound call against your service's allow
list for that environment, and blocks anything that isn't on it. This stops a compromised or misconfigured service
sending data anywhere it likes.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    S["icon:container Your service"] --> SC["icon:container Proxy sidecar"]
    SC -->|"🔒"| P["icon:ecs-service Squid proxy"]
    P -->|"🔒 listed"| E["icon:internet api.os.uk"]
    P -.->|"not listed"| X["❌ Blocked"]
    SC -->|"🔒 direct"| I["icon:ecs-service CDP services"]
    SC -->|"🔒 direct"| AWS["icon:s3 icon:sqs icon:bedrock AWS services"]

    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class S,I be
    class SC,P,AWS platform
    class E,X ext
```

Calls to other CDP services, and to AWS services inside CDP's network, never go through Squid. Your service's own proxy
sidecar recognises those addresses and sends the calls directly, so they don't need to be on your allow list. See [Call other CDP services](call-other-cdp-services.md).

### Already allowed

Every service can reach these without asking:

| Domain | For | Environments |
| --- | --- | --- |
| `www.gov.uk` | GOV.UK content | All |
| `api.notifications.service.gov.uk` | GOV.UK Notify | All |
| `.account.gov.uk` | GOV.UK One Login | All |
| `login.microsoftonline.com` | Microsoft Entra ID app registrations | All |
| `.amazonaws.com` | AWS services outside CDP's network | All |
| `.auth.eu-west-2.amazoncognito.com` | Cognito sign-in and token addresses | All |
| `.browserstack.com` | BrowserStack, for tests | `dev`, `test`, `perf-test`, `ext-test` |
| `www.googletagmanager.com` | Loading Google Tag Manager in browser tests | `dev`, `test`, `perf-test`, `ext-test` |

Defra ID is allowed too, at the addresses that match each environment's Defra ID:

| Environments | Defra ID addresses |
| --- | --- |
| `dev`, `test` | `your-account.cpdev.cui.defra.gov.uk`, `dcidmtest.b2clogin.com` |
| `perf-test`, `ext-test` | `your-account.pre.cui.defra.gov.uk`, `dcidmpreprod.b2clogin.com` |
| `prod` | `your-account.defra.gov.uk`, `dcidm.b2clogin.com` |

A domain starting with `.` includes every subdomain, at any depth.

## Add a domain to your allow list

Each service and test suite has an allow list for each environment, in
[`cdp-tenant-config`](https://github.com/DEFRA/cdp-tenant-config/tree/main/environments), at
`environments/<env>/squid/<service>.json`.

1. Fork `cdp-tenant-config`.
2. Add the domain to your service's file, in each environment that needs it:

   ```json
   {
     "allowed_domains": [
       "api.os.uk",
       "uk-air.defra.gov.uk",
       ".azure.defra.cloud"
     ]
   }
   ```

   You can add IP addresses as well as domains. Start a domain with `.` to allow all its subdomains, such as
   `dev-api-gateway.azure.defra.cloud` from `.azure.defra.cloud`.

3. Open a pull request from your fork, and post its link in
   [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6).

The CDP team reviews your pull request. If it's approved, it's closed and copied to a new pull request in the main
repository, with a link to it. When that one's tests pass and it's merged, the change is deployed to every environment
automatically. You don't need to redeploy your service.

> [!CAUTION]
> **Your team is responsible for what's on your allow list.** Add only the domains your service needs, in only the
> environments that need them. A wide wildcard, such as `.com`, defeats the point of the proxy.

**Check it worked:** in the CDP Portal, open your service and select the **Proxy** tab. It shows the allow list in
each environment. Then [test the connection](#test-a-connection-from-cdp-terminal).

### Ports other than 80 and 443

To call a service on another port, add it to `allowed_ports`. Ports are numbers, not strings:

```json
{
  "allowed_ports": [5671],
  "allowed_domains": ["messaging.example.com"]
}
```

## Make your HTTP client use the proxy

When your service is deployed, CDP sets the proxy's address in `HTTP_PROXY`. Services created from current templates
also set `NODE_USE_ENV_PROXY=1`, `HTTPS_PROXY`, and `NO_PROXY`, which turn on Node.js's built-in proxy support. With
those set, most clients use the proxy with no code changes.

| Client | What to do |
| --- | --- |
| `fetch`, `undici` | Nothing |
| Microsoft Graph client | Nothing, because it uses `fetch`. To set the proxy explicitly instead, see [Microsoft Graph](#microsoft-graph) |
| Wreck | Point it at Node.js's global agents. See [Wreck and `@hapi/jwt`](#wreck-and-hapijwt) |
| Axios | Set `axiosClient.defaults.proxy = false`, so Axios uses the global proxy instead of its own. This works around an [Axios issue](https://github.com/axios/axios/issues/7299) |
| AWS SDK Cognito client | Wrap it. See [Cognito](#cognito) |

Your dependencies may use a different HTTP client from your own code. If a call from a library times out on CDP but
works locally, check which client the library uses.

### Cognito

Other AWS services are reached inside CDP's network, but Cognito calls must go through the proxy. Wrap the client with
[`aws-sdk-v3-proxy`](https://www.npmjs.com/package/aws-sdk-v3-proxy):

```javascript
import { CognitoIdentityClient } from '@aws-sdk/client-cognito-identity'
import { addProxyToClient } from 'aws-sdk-v3-proxy'

const client = addProxyToClient(new CognitoIdentityClient(), {
  throwOnNoProxy: false // run without a proxy locally
})
```

It uses the proxy only when one is set, so the same code works locally and on CDP.

### Microsoft Graph

The Graph client follows `NODE_USE_ENV_PROXY=1`. If you'd rather not rely on environment variables, pass proxy
options to the Azure credential that authenticates it:

```javascript
import { ClientAssertionCredential } from '@azure/identity'
import { Client } from '@microsoft/microsoft-graph-client'
import { TokenCredentialAuthenticationProvider } from '@microsoft/microsoft-graph-client/authProviders/azureTokenCredentials/index.js'

function proxyOptions(proxyUrl) {
  const url = new URL(proxyUrl)
  return {
    proxyOptions: {
      host: url.href,
      port: Number(url.port),
      username: url.username,
      password: url.password
    }
  }
}

const proxyUrl = process.env.HTTP_PROXY
const credential = new ClientAssertionCredential(
  tenantId,
  clientId,
  getFederatedToken, // see Sign in users: call Microsoft APIs without a secret
  proxyUrl ? proxyOptions(proxyUrl) : {}
)

const graph = Client.initWithMiddleware({
  authProvider: new TokenCredentialAuthenticationProvider(credential, {
    scopes: ['https://graph.microsoft.com/.default']
  })
})
```

See [Call Microsoft APIs without a secret](sign-in-users.md#call-microsoft-apis-without-a-secret) for the federated
token.

### Wreck and `@hapi/jwt`

Wreck ignores the proxy settings unless you give it Node.js's global agents. `@hapi/jwt` uses Wreck to fetch signing
keys, so it needs this too:

```javascript
import http from 'node:http'
import https from 'node:https'
import Wreck from '@hapi/wreck'

Wreck.agents.https = https.globalAgent
Wreck.agents.http = http.globalAgent
```

For new code, consider [`jose`](https://www.npmjs.com/package/jose) instead of `@hapi/jwt`. CDP has moved to it, and
[cdp-user-service-backend](https://github.com/DEFRA/cdp-user-service-backend/blob/main/src/helpers/azure-oidc.js) has
an example.

### Update an older service

Older services use `global-agent` or `https-proxy-agent`. Built-in proxy support is simpler and avoids their
problems. To move to it:

1. In [`cdp-app-config`](configure-your-service.md#set-configuration), add these to your service's `defaults.env`,
   or to one environment's file to try it there first:

   ```dotenv
   NODE_USE_ENV_PROXY=1
   HTTPS_PROXY=http://localhost:3128
   NO_PROXY=.cdp-int.defra.cloud,.s3.eu-west-2.amazonaws.com,sqs.eu-west-2.amazonaws.com,sns.eu-west-2.amazonaws.com,dynamodb.eu-west-2.amazonaws.com
   ```

   `NO_PROXY` sends calls to other CDP services and to AWS directly. CDP doesn't set it for you, because each language
   reads it differently.

2. Remove `global-agent` and `https-proxy-agent`. If you use `undici` or `node-fetch` directly, replace them with
   Node.js's own `fetch`.
3. Redeploy, and [test a call](#test-a-connection-from-cdp-terminal).

`NO_PROXY` replaces `GLOBAL_AGENT_NO_PROXY`, which CDP sets for `global-agent` but which built-in support ignores.
Some older services read `CDP_HTTPS_PROXY`. It still works, but use `HTTPS_PROXY` in new changes.

> [!NOTE]
> If a library needs the proxy's details directly, they're `http://localhost:3128`: scheme `http`, host `localhost`,
> port `3128`. Read them from `HTTP_PROXY` where you can, so CDP can change the proxy without breaking your service.

### Run it locally

Node.js reads proxy settings when it starts, so setting them in a `.env` file that your app loads is too late. Set
them on the command line, or in a `package.json` script:

```bash
HTTP_PROXY=http://localhost:3128 HTTPS_PROXY=http://localhost:3128 NODE_USE_ENV_PROXY=1 npm run dev
```

Instead of `NODE_USE_ENV_PROXY=1`, you can start Node.js with `--use-env-proxy`.

## Call outside services from a test suite

Test suites run in the Portal use the proxy too, for example to reach BrowserStack. Each suite has **its own** allow
list in `cdp-tenant-config`, separate from the services it tests. Add domains to it in the same way.

Suites made from the CDP journey test template already send the browser's traffic through the proxy. If you built
your own, set the proxy in `capabilities` in `wdio.conf.js`:

```javascript
capabilities: [
  {
    browserName: 'chrome',
    proxy: {
      proxyType: 'manual',
      httpProxy: 'localhost:3128',
      sslProxy: 'localhost:3128'
    }
  }
]
```

See [Write journey tests](../test/journey-tests.md).

## Connect to an SFTP server

SFTP runs over SSH on port 22, which the proxy blocks unless you allow it.

1. Add the server to your allow list, with port `22`, the only SFTP port supported:

   ```json
   {
     "allowed_ports": [22],
     "allowed_domains": ["sftp.example.com"]
   }
   ```

2. Make your SFTP client tunnel through the proxy. SFTP isn't HTTP, so `HTTP_PROXY` and `NODE_USE_ENV_PROXY` don't
   apply. The client must open a tunnel with an HTTP `CONNECT` request to `localhost:3128`, then run SSH through it.
   From the command line:

   ```bash
   sftp -o ProxyCommand="nc -X connect -x localhost:3128 %h %p" user@sftp.example.com
   ```

   In code, use an SFTP library that can connect through a proxy, or over a socket you've already opened.

**Check it worked:** from [CDP Terminal](#test-a-connection-from-cdp-terminal), run
`nc -x 127.0.0.1:3128 -X connect -vz sftp.example.com 22`.

> [!WARNING]
> Port 22 allows SSH to **every** domain on your allow list, not just the SFTP server. Keep the list short, and only
> include domains you trust.

## Give your IP addresses to a third party

Some services on the internet only accept calls from known IP addresses. Give them CDP's outbound addresses:

```text
13.42.241.70
3.8.248.103
18.134.197.145
```

## Reach Azure resources privately

CDP is part of Defra's hub-and-spoke network, so it can reach Azure resources through **Azure Private Link**: their
addresses resolve to private `10.x` IP addresses, and the traffic stays inside Defra's network instead of crossing the
internet.

These domains resolve to private addresses automatically:

| Domain | Example |
| --- | --- |
| `blob.core.windows.net` | `dev123.blob.core.windows.net` |
| `search.windows.net` | `dev123.search.windows.net` |
| `openai.azure.com` | `dev123.openai.azure.com` |

Only one level of subdomain works: `dev123.blob.core.windows.net` resolves privately, but
`test.dev123.blob.core.windows.net` doesn't. To add another domain, or a deeper subdomain, ask the CDP team.

Before this works:

1. **The Azure tenant must publish its Private Link addresses to Defra's DNS.** The addresses must be registered in
   four regional Azure nameservers linked to Infoblox. Ask the Azure CCoE team if you're not sure this is done.
2. **The firewall may need opening, in either direction.** Calls from CDP to Azure, or from Azure to CDP, can pass
   through Defra's Fortinet firewalls. Give the firewall team your environment's address range:

   | Environment | Address range |
   | --- | --- |
   | `dev` | `10.249.32.0/19` |
   | `test` | `10.249.64.0/19` |
   | `perf-test` | `10.249.96.0/19` |
   | `ext-test` | `10.249.160.0/19` |
   | `prod` | `10.249.128.0/19` |

   Your service can have any address in its range, and it changes as instances start and stop. CDP can't offer
   smaller ranges.

## Test a connection from CDP Terminal

[CDP Terminal](../operate/use-cdp-terminal.md) uses the proxy and allow list of the service you open it
on, so it shows exactly what your service can reach. In a non-production environment, open Terminal on your service
and run:

```bash
nc -x 127.0.0.1:3128 -X connect -vz api.os.uk 443
```

| Result | Meaning |
| --- | --- |
| `Connection to api.os.uk 443 port [tcp/https] succeeded!` | The domain is on your allow list, and it answered |
| `nc: Proxy error: "HTTP/1.1 307 Temporary Redirect"` | The proxy blocked it: the domain isn't on your allow list |

You can also run `curl -v https://api.os.uk`, which uses the proxy automatically.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| `307 Temporary Redirect` from the proxy | The domain isn't on your allow list in that environment | [Add it](#add-a-domain-to-your-allow-list). Check the **Proxy** tab |
| Still blocked just after your pull request merged | The change is still deploying | Wait a few minutes, then test again |
| Works locally, times out on CDP | Your HTTP client, or a library's, isn't using the proxy | [Set up the client](#make-your-http-client-use-the-proxy) |
| Proxy settings in `.env` have no effect locally | Node.js reads them before your app loads `.env` | Set them on the command line |
| Cognito calls time out | The Cognito client doesn't use the proxy by default | [Wrap it](#cognito) with `addProxyToClient` |
| `@hapi/jwt` can't fetch signing keys | Wreck isn't using the proxy | [Give Wreck the global agents](#wreck-and-hapijwt) |
| A test suite is blocked, but the service it tests isn't | The suite has its own allow list | [Add the domain](#call-outside-services-from-a-test-suite) to the suite's file |
| A call to a non-standard port is blocked | The port isn't in `allowed_ports`, or is written as a string | Add it as a number |
| An Azure Private Link address resolves to a public IP | The tenant's DNS isn't linked to Infoblox, or the subdomain is too deep | Ask the Azure CCoE team, or the CDP team for new subdomains |
| An Azure resource resolves privately but times out | A firewall is blocking it | Give the firewall team your environment's address range |

## Related

- [Call other CDP services](call-other-cdp-services.md): calls inside CDP
- [Platform requirements](../platform-requirements.md#12-outbound-traffic-through-the-proxy): why all outbound
  traffic uses the proxy
- [Write journey tests](../test/journey-tests.md): BrowserStack and test suites

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Develop | 10 of 16 | [Manage API credentials](manage-api-credentials.md) | **[Send and receive messages](send-and-receive-messages.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

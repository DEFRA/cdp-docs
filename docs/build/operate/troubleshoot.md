# 🔧 Troubleshoot

Find out why your service won't start, returns `502`, `404`, or `400` errors, or can't be reached, and what to do if a
secret leaks.

**How to get it:** 🔵 Self-service. Start with your service's logs in OpenSearch. If you're stuck, ask in
[#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6).

## Start here

Begin with your service's **Diagnostics** tab in the CDP Portal. It draws the path a request takes through the
platform to your service, with a link to the logs at each stage, so you can see where it stops.

| What you see | Go to |
| --- | --- |
| A deployment fails, or instances keep restarting | [Your service won't start](#your-service-wont-start) |
| `502 Bad Gateway` | [502 errors](#502-errors) |
| `404 Not Found` on every page, including `/` | [404 errors](#404-errors) |
| `400 Bad Request` for some users, often after signing in | [400 errors from cookies](#400-errors-from-cookies) |
| The service stops answering for a while, then restarts | [Your service stops responding](#your-service-stops-responding) |
| You can't open the CDP Portal or internal addresses | [You can't reach CDP](#you-cant-reach-cdp) |
| You can't sign in to the Portal, but can view it | [Your Portal account is disabled](#your-portal-account-is-disabled) |
| A secret was committed or shared | [A secret has leaked](#a-secret-has-leaked) |

## How requests reach your service

Two Nginx proxies sit between a caller and your service. Knowing which one reports an error tells you where the
problem is.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    C["icon:client Caller"] -->|"🔒"| N["icon:nginx Shared proxy"]
    N -->|"🔒"| S["icon:nginx TLS sidecar"]
    S --> A["icon:container Your service"]

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    class C user
    class N,S platform
    class A be
```

## Your service won't start

CDP replaces any instance that doesn't pass its health check. If new instances never pass, the deployment fails. Look
at your service's logs in OpenSearch for the time of the deployment, then check:

| Check | Why it matters |
| --- | --- |
| Your service listens on the port in `PORT`, `8085` | CDP sends traffic and health checks there |
| `/health` returns `200`, quickly | Otherwise CDP stops the instance |
| The image is Linux on x86, with `curl` and a shell | The health check runs `curl` in your container |
| Startup doesn't run long, blocking work | The first health check can't get through. See [Run scheduled jobs](../develop/run-scheduled-jobs.md#dont-block-your-service) |
| Every configuration value and secret your code needs exists in this environment | A missing value often stops a service at startup. See [Configure your service](../develop/configure-your-service.md) |
| Calls to the internet go through the proxy, to allowed domains | A call that hangs at startup can stop the service starting. See [Call services outside CDP](../develop/call-services-outside-cdp.md) |
| The service has enough memory | An instance that runs out of memory is stopped |

All the rules are on [Platform requirements](../platform-requirements.md).

## Your service stops responding

In Node.js, one heavy task, such as parsing a large file, blocks every other request, including health checks. After a
few missed health checks, CDP replaces the instance, and the task is lost. If the caller retries, the next instance
can fail the same way.

To check, request `/health` while the task runs locally. If it hangs, the thread is blocked. Move the work to a worker
thread, or split it into messages. See
[Don't block your service](../develop/run-scheduled-jobs.md#dont-block-your-service).

## 502 errors

`502 Bad Gateway` means a proxy reached your service, or tried to, but didn't get a valid response. Common causes:

- your service isn't running, or isn't listening
- your service crashed, or closed the connection before it finished responding, such as during shutdown
- the response wasn't valid HTTP
- the **response headers are too large**, often because of big cookies, tokens, or tracing headers

Find which proxy returned the `502`:

1. In OpenSearch for the environment, open your service's dashboard.
2. If the **SSL Sidecar Logs** show the `502`, the problem is between the sidecar and your service. In **Discover**,
   open the saved search `<service>-ssl-sidecar-errors` for the time of the error. The Nginx error says what went
   wrong, such as `upstream sent too big header while reading response header from upstream`.
3. If only the **Nginx Logs** show it, the problem is between the shared proxy and the sidecar. In **Discover**, choose
   the `cdp-nginx-proxy*` index pattern and search `source:"stderr"` for the time of the error.

## 404 errors

If every address of your service returns `404 Not Found`, **no instances are running**. The address still exists, but
the proxy has nothing to send requests to. This happens when:

- the service has been created but never deployed to this environment
- it was scaled to zero instances, on purpose or by mistake
- every instance failed. See [Your service won't start](#your-service-wont-start)

A frontend shows a "not found" page. A backend returns JSON:

```json
{ "status": 404, "message": "Not Found", "path": "/", "request_id": "210238f4d799b67f0e8e36b9d78730eb" }
```

To fix it, [deploy](../release/deploy.md) the service with at least one instance. This isn't shuttering: a
[shuttered service](../release/put-your-service-on-the-internet.md#take-your-service-offline) returns `503`.

## 400 errors from cookies

Some users get `400 Bad Request` because their browser has a cookie in a format Hapi rejects. Microsoft sign-in is a
known cause: it sets cookies with spaces in their values.

In a Node.js frontend:

1. In `src/server/index.js`, where you create the Hapi server, accept cookies that aren't strictly formatted:

   ```javascript
   const server = hapi.server({
     // …your other options
     state: {
       strictHeader: false
     }
   })
   ```

2. In your session cookie options, add `clearInvalid: true`, so a bad session cookie is replaced, rather than failing
   every request.

Current templates already do both.

## You can't reach CDP

The CDP Portal and internal addresses only work from Defra's network or the **AWS** OpenVPN.

| Problem | Fix |
| --- | --- |
| You're on the Azure OpenVPN | Switch to the AWS OpenVPN. The Azure one can find the Portal, but blocks traffic to it |
| You don't have an AWS OpenVPN account | Request one as part of [onboarding](../../onboarding/onboard-your-team.md) |
| On a Defra device, `DNS_PROBE_FINISHED_NXDOMAIN` or no connection | Check Zscaler is connected and signed in. If it is, raise a MyIT ticket with the address and the error |
| On an Azure Virtual Desktop | Ask the Azure WebOps team, through MyIT, to allow port `443` and check the Zscaler setup |

CDP accepts traffic from Azure on port `443` from `10.200.0.0/13` (UK South and UK West) and `10.176.0.0/12` (North
Europe and West Europe).

## Your Portal account is disabled

The Portal disables accounts that haven't signed in for **20 days**. You can still view the Portal, but you can't sign
in, so you can't deploy, create services or resources, or change anything your team owns. Signing in shows a warning.

Ask in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6) for your account to be re-enabled.
Include the email address you sign in with.

## A secret has leaked

If you commit a secret to GitHub, or share it anywhere it shouldn't be, treat it as exposed, even if you delete it
straight away.

1. Follow Defra's
   [credential exposure guidance](https://defra.github.io/software-development-standards/processes/credential_exposure/)
   straight away.
2. Email Defra's security team at `security.team@defra.gov.uk`. If you'd rather not put details in an email, ask them
   to contact you on Teams.
3. Replace the secret at its source, such as the third party that issued it, then
   [update it in CDP](../develop/configure-your-service.md#update-or-remove-a-secret) and redeploy.

## Related

- [Use logs](logs.md): search your service's logs
- [Use metrics and alerts](metrics-and-alerts.md): spot problems before users do

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Operate | 1 of 7 | [Put your service on the internet](../release/put-your-service-on-the-internet.md) | **[Use logs](logs.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

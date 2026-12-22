# 📜 Use logs

Find your service's logs in OpenSearch, search them, and find logs that seem to be missing. Keep personal data out of
them, and know what to do if it gets in.

**How to get it:** 🟢 Automatic. Everything your service writes to stdout is collected. Each service gets a log
dashboard when it's created.

## How logs reach OpenSearch

Your service writes one JSON object per line to stdout, in
[Elastic Common Schema](https://www.elastic.co/guide/en/ecs/current/index.html) (ECS). The templates do this for you.
CDP then:

1. adds your service's name and version, and drops successful `/health` checks
2. renames common fields to standard ones, and hides personal data in fields with well-known names
3. keeps only the [fields OpenSearch allows](../reference/log-fields.md), about 50 out of ECS's 1,500, and stores
   the line in the `cdp-logs` index

Every log line is also stored, unchanged, in S3. Fields that OpenSearch drops aren't lost, but you can't search them.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    A["icon:container Your service"] --> F["icon:fluent-bit Log sidecar"]
    F -->|"🔒"| P["icon:opensearch Ingestion"]
    P -->|"🔒"| O[("icon:opensearch cdp-logs")]
    P -.->|"🔒 can't be indexed"| B[("icon:opensearch cdp-broken-logs")]
    F -->|"🔒"| S3[("icon:s3 S3")]

    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class A be
    class F,P,O,B,S3 platform
```

To see what will reach OpenSearch before you deploy, [check your logs locally](../test/test-locally.md#check-your-logs-before-you-deploy).

## Find your logs

Each environment has its own OpenSearch, on Defra's network:

| Environment | OpenSearch |
| --- | --- |
| `dev` | <https://logs.dev.cdp-int.defra.cloud/_dashboards> |
| `test` | <https://logs.test.cdp-int.defra.cloud/_dashboards> |
| `perf-test` | <https://logs.perf-test.cdp-int.defra.cloud/_dashboards> |
| `ext-test` | <https://logs.ext-test.cdp-int.defra.cloud/_dashboards> |
| `prod` | <https://logs.prod.cdp-int.defra.cloud/_dashboards> |

Your service's **dashboard** is the quickest place to start. Open it from your service's page in the CDP Portal, or go
to `https://logs.<env>.cdp-int.defra.cloud/_dashboards/app/dashboards#/view/<service>`. Each section has a
**View Full Search** link:

| Section | Shows | Index |
| --- | --- | --- |
| Application logs | What your service logs, including errors | `cdp-logs` |
| MongoDB logs | Queries, timings, and connections, if your service uses MongoDB | |
| Nginx logs | Every request to your service, with status and timing | `cdp-nginx-proxy` |
| SSL sidecar logs | Requests between the sidecar and your service | `cdp-ssl-sidecar` |
| Forwarder proxy logs | Your service's outbound requests | `cdp-forwarder-proxy` |
| Squid proxy logs | Outbound requests to the internet, and whether the allow list let them through | `cdp-squid-proxy` |
| API gateway logs | Requests to your API gateway, if you have one | `cdp-api-gw` |

Journey and performance test runs log to `cdp-test-suite-logs`.

## Search your logs

1. In OpenSearch Dashboards, select **Discover**.
2. Choose an index pattern, such as `cdp-logs*`.
3. Set the time range, then filter, either by selecting fields from **Available fields**, or by typing a query in
   [Dashboards Query Language](https://opensearch.org/docs/latest/dashboards/dql/) (DQL).

Searching for a plain word, such as `bee-health-api`, finds it in any field. Searching a field is faster and more
precise:

```text
service.name:bee-health-api AND log.level:error
```

```text
ecs_task_definition:bee-health-api:44 AND http.response.status_code:404
```

`ecs_task_definition` includes the deployment's revision, so you can search one deployment of your service.

## Find "missing" logs

If a log line isn't in `cdp-logs`, check these, in order:

| Cause | Where to look |
| --- | --- |
| A field you logged isn't on the [allowed list](../reference/log-fields.md) | It was dropped. Use an allowed field, such as `event.reason` or `tenant.message`, or ask the CDP team to allow yours |
| Your service crashed before its logger started | Search `cdp-logs` for `console.log` and your `container_name`: plain text output appears in `message` |
| A field had the wrong type, such as an object where text was expected | The whole line goes to `cdp-broken-logs`. Search it for `failedData.document.container_name:<service>`. `failedData.message` says why |
| You logged a nested field as a flat key, or the other way round | `{"event": {"reason": "x"}}` and `{"event.reason": "x"}` are different. Use the form on the [field list](../reference/log-fields.md) |

> [!WARNING]
> The `cdp-broken-logs` index (older pages call it `broken_logs`) is only for finding problems. It has no retention
> guarantee. Never use it for debug logging.

### Field types are fixed

The first time OpenSearch sees a field, it fixes the field's type. If one service logs `"port": "1024"` and another
logs `"port": 1024`, the second is rejected. Log each allowed field with the type on the
[field list](../reference/log-fields.md), every time.

### Show your service's version

Services created after 6 November 2024 already include their version in each log line. For older services, apply the
change from your template:
[Node.js backend](https://github.com/DEFRA/cdp-node-backend-template/commit/84fa5325d3f39589a8dbdfda3ddf8d81b5af0ae3),
[Node.js frontend](https://github.com/DEFRA/cdp-node-frontend-template/commit/b484fa9b0b175c271f0685a6223ea89ccffc1616),
[.NET backend](https://github.com/DEFRA/cdp-dotnet-backend-template/commit/a6428aa3cd52ce2adb70f62a9a4e041cccb3afe2).

## How long logs are kept

| Logs | In OpenSearch | In S3 |
| --- | --- | --- |
| Application and Nginx | 6 weeks | Indefinitely |
| TLS sidecar | 6 weeks | Indefinitely |
| Load balancer | 6 weeks | Indefinitely |
| Web application firewall | Not in OpenSearch | Indefinitely |
| CloudWatch, for API gateways and platform services | 14 days outside `prod`, 90 days in `prod` | |

Logs in S3 aren't available to you directly. To get older logs, ask the CDP team. Firewall logs also need security
approval.

## Keep personal data out of your logs

Logs are for running your service, not for recording what users did. Don't log names, email addresses, or other
personal data, or the content of requests. The pipeline hides personal data in some well-known fields, but don't rely
on it. To record who did what, use [audit events](audit-events.md).

### If personal data reaches your logs

1. In [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6), mention `@cdpteam` and say you have
   a personal data leak in logs to discuss. **Don't say what leaked, or link to it, yet.**
2. The CDP team creates a private channel. Share the details and an OpenSearch search that shows the leak there.
3. Fix your code so it stops logging the data, and deploy the fix.
4. The CDP team deletes the log entries. Check, with your search, that they've gone.
5. Email Defra's security team at `security.team@defra.gov.uk` to report it. If you'd rather not put details in an
   email, ask them to contact you on Teams.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| No logs at all | Your service writes plain text, or crashed early | Search for `console.log` and `cdp-broken-logs`. Check `LOG_FORMAT` isn't set to `pino-pretty` when deployed |
| A custom field doesn't appear | It isn't on the allowed list | Use an allowed field, or ask the CDP team |
| Some lines are missing | A field had the wrong type | Search `cdp-broken-logs`, and fix the type |
| You can't open OpenSearch | You're not on Defra's network or the AWS VPN | See [You can't reach CDP](troubleshoot.md#you-cant-reach-cdp) |
| Logs older than 6 weeks are gone | Retention in OpenSearch | Ask the CDP team to retrieve them from S3 |

## Related

- [Log fields](../reference/log-fields.md): every field you can search, and its type
- [Use metrics and alerts](metrics-and-alerts.md): alerts on errors and broken logs
- [Troubleshoot](troubleshoot.md): using Nginx logs to find `502` errors

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Operate | 2 of 7 | [Troubleshoot](troubleshoot.md) | **[Use metrics and alerts](metrics-and-alerts.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

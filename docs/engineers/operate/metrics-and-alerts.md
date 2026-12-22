# 📊 Use metrics and alerts

See how your service is doing in Grafana, add your own metrics, follow a request across services, and get alerts in
Slack, or on call out of hours.

**How to get it:** 🟢 Automatic dashboards. 🔵 Self-service custom metrics, dashboards, and alerts. 🟡 On request:
Slack routing, default alerts, and PagerDuty.

## Find your dashboards

Each environment has its own Grafana, on Defra's network:

| Environment | Grafana |
| --- | --- |
| `dev` | <https://metrics.dev.cdp-int.defra.cloud/> |
| `test` | <https://metrics.test.cdp-int.defra.cloud/> |
| `perf-test` | <https://metrics.perf-test.cdp-int.defra.cloud/> |
| `ext-test` | <https://metrics.ext-test.cdp-int.defra.cloud/> |
| `prod` | <https://metrics.prod.cdp-int.defra.cloud/> |

Every service gets a dashboard in each environment, with its CPU, memory, and network use. Services with data
stores or messaging get dashboards for those too, such as `<service> (SQS)`. You can't edit these dashboards.

Your service's dashboard marks every **successful deployment** on its graphs, so you can see whether a release changed
how it behaves. Hover over the triangle at the bottom of a marker to see the version. Turn the `deployments` switch off
to hide the markers. A **Current Version** panel shows the version running now. Failed deployments aren't marked.

A dashboard in `dev` only shows data if your service gets traffic there. Run your tests, or send it requests, to
fill it.

## Add your own metrics

Count or time things that matter to your service, such as sign-ins, or how long a lookup takes. In a Node.js service,
use [`cdp-metrics`](https://github.com/DEFRA/cdp-libraries/tree/main/packages/cdp-metrics). It adds `metrics` to Hapi's
`request` and `server`:

```javascript
request.metrics.counter('inspectionsSubmitted', 1, { route: '/inspections' })

const hive = await request.metrics.timer('hiveLookupTime', () => findHive(id))
```

- The first argument is the metric's name, the second its value, and the third optional **dimensions** to group by.
  Never use a dimension with many values, such as a user or request ID: each value creates a new series.
- You don't need to wait for a metric to be sent.
- Metrics are stored under your service's name, such as `bee-health-api.inspectionsSubmitted`. You need no
  credentials or setup.
- Set `AWS_EMF_ENVIRONMENT=Local` in your `package.json` test and development scripts, so metrics aren't sent from your
  machine. The templates already do this for tests.

**Check it worked:** in Grafana, add a CloudWatch panel, and type your service's name in **Namespace**. The list only
shows some namespaces until you type.

## Build dashboards and alerts

You build dashboards and alerts in `dev`, then **promote** them to every other environment. Dashboards and alerts in
other environments can't be edited directly.

```mermaid
flowchart LR
    B["Build in dev<br/>Playground/&lt;service&gt;-monitoring"] --> P["Promote<br/>from the CDP Portal"]
    P --> E["Every environment<br/>read-only"]

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class B fe
    class P,E platform
```

### Build a dashboard

1. In [Grafana for `dev`](https://metrics.dev.cdp-int.defra.cloud/), go to **Dashboards**, open the folder
   `Playground/<service>-monitoring`, and select **New**, then **New dashboard**.
2. Add a visualisation. Choose **CloudWatch** for AWS and custom metrics, or **OpenSearch** for metrics from logs.
3. Save it with a name like `<service> (custom)` or `<service> (latency)`: 255 characters at most, with only letters,
   numbers, spaces, hyphens, and brackets. Dashboards with other characters can't be promoted.

To change a dashboard that's been promoted, export it as JSON, create a new dashboard in your playground folder, paste
the JSON into **Settings**, then **JSON Model**, and remove the top-level `id` and `uid`. Make your changes, save, and
promote it again.

### Build an alert

1. In Grafana for `dev`, go to **Alerting**, then **New alert rule**.
2. Choose the data source, and set the condition and threshold. For a query from OpenSearch, switch the query
   language to **Lucene**: Grafana doesn't understand DQL.
3. Save it in the folder `Playground/<service>-monitoring`, and the evaluation group `<service>-advanced-alerts`.
   You must use that group. It's checked every 5 minutes.

Each alert has three timing settings:

| Setting | What it does |
| --- | --- |
| Evaluation interval | How often the condition is checked. Set by the group |
| Pending period | How long the condition must last before the alert fires. Stops brief spikes alerting |
| Keep firing for | How long the alert keeps firing after the condition clears. Stops an alert that keeps flickering on and off from notifying again and again |

You also choose what happens when the query returns no data, or fails: alert, stay normal, or keep the last state.

> [!WARNING]
> Don't delete or rename the `<service>-advanced-alerts` group or the paused `platform_managed_do_not_delete` alert.
> Without them, your playground folder can be removed.

### Promote to other environments

1. In the CDP Portal, open your service, select **Diagnostics**, then **Development**.
2. In the **Playground** section, select **Promote** next to the dashboard or alert.

Promotion takes a few minutes. If **Promote** isn't available, the latest version is already live.

> [!CAUTION]
> Don't rename an alert and promote it. That creates a duplicate, which only the CDP team can remove.

## Use the default alerts

The CDP team can turn on ready-made alerts for your service. Ask in
[#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6).

| Set | Alerts |
| --- | --- |
| **Default** | Fewer instances running than requested, for 5 minutes. CPU or memory above 80% for 5 minutes. Average response time above 1,000 ms. More than 10 responses with the same error status in 25 minutes. Logs that can't be stored |
| **Advanced HTTP** | The share of `4xx` and `5xx` responses, sudden rises in them, slow response times at a percentile, and the share of slow requests |
| **SQS and SNS** | Messages on a [dead-letter queue](../build/send-and-receive-messages.md#handle-failed-messages) for 5 minutes. Needs the default alerts |
| **PostgreSQL** | Set up for every service with a database |
| **Cognito tokens** | An API client asking for too many tokens in an hour. See [Manage API credentials](../build/manage-api-credentials.md#get-alerts) |

You can ask to change the thresholds for response times, error statuses, the dead-letter queue, and PostgreSQL. The
others are fixed. Turning off the default alerts removes all of them, and their changes.

When the **log ingestion** alert fires, search `cdp-broken-logs` for `failedData.document.service.name:<service>`. See
[Use logs](logs.md#find-missing-logs).

## Send alerts to Slack

1. Create two public Slack channels: `<team>-alerts-non-prod` and `<team>-alerts-prod`. Use one short word for
   `<team>`, such as `bees`.
2. Ask in #cdp-support for alerts to be sent there.

The CDP team can also send alerts to an email address.

## Follow a request across services

CDP adds an `x-cdp-request-id` header to every request it receives. If each service logs it and passes it on, you can
find every log line for one request, across all your services, by searching its `trace.id` in OpenSearch.

New services do this already. For older Node.js services:

1. Install [`@defra/hapi-tracing`](https://www.npmjs.com/package/@defra/hapi-tracing), and register it:

   ```javascript
   import { tracing } from '@defra/hapi-tracing'

   await server.register({ plugin: tracing.plugin, options: { tracingHeader: 'x-cdp-request-id' } })
   ```

2. Add the ID to every log line, in your Pino options. `getTraceId` also comes from `@defra/hapi-tracing`:

   ```javascript
   nesting: true,
   mixin() {
     const traceId = getTraceId()
     return traceId ? { trace: { id: traceId } } : {}
   }
   ```

3. Pass it on when you call other services:

   ```javascript
   import { withTraceId } from '@defra/hapi-tracing'

   await fetch(url, { headers: withTraceId('x-cdp-request-id', { 'Content-Type': 'application/json' }) })
   ```

For .NET, add the `Serilog.Enrichers.ClientInfo` package, and `.Enrich.WithCorrelationId("x-cdp-request-id")` to
your Serilog setup. Then use `Microsoft.AspNetCore.HeaderPropagation` to pass the header on, with
`AddHeaderPropagation()` on each HTTP client. For other languages, log the header as `trace.id`.

## Get paged out of hours

For **Tier 1 and Tier 2** services in `prod`, the CDP team can send your production alerts to PagerDuty, so they wake
your on-call engineer. It needs an agreement with CDP, a yearly fee, and your own engineers on call. See
[Be on call out of hours](be-on-call.md).

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| A dashboard in `dev` is empty | Your service gets no traffic there | Run tests, or send it requests |
| Your metrics namespace isn't listed | The list only shows some namespaces | Type your service's name. If it's still missing, ask in #cdp-support |
| You can't edit a dashboard or alert | It's been promoted, or it's a platform dashboard | Copy it into your playground folder, change it, and promote it |
| A dashboard won't promote | Its name has characters other than letters, numbers, spaces, hyphens, and brackets | Rename it |
| An alert from OpenSearch never fires | The query is in DQL | Rewrite it in Lucene |
| You now have two copies of an alert | It was renamed, then promoted | Ask the CDP team to remove the duplicate |
| No alerts in Slack | Routing isn't set up, or the channels are private | Make the channels public, and ask the CDP team |
| Logs from one request don't share a `trace.id` | A service isn't logging or passing on `x-cdp-request-id` | Add tracing to that service |

## Related

- [Use logs](logs.md): search what your service logged
- [Run performance tests](../test/performance-tests.md): watch your dashboards under load

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Operate | 3 of 7 | [Use logs](logs.md) | **[Be on call out of hours](be-on-call.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

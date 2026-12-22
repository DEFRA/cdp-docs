# 📏 Limits

The sizes, rates, and time limits that apply to services on CDP, in one place. Each row links to the page that
explains it.

## CPU and memory

You choose each instance's CPU and memory, and the number of instances, when you
[deploy](../release/deploy.md#size-your-service). The combinations are set by AWS Fargate, not CDP, and only Linux is
supported:

| CPU (vCPU) | Memory |
| --- | --- |
| 0.25 | 0.5, 1, or 2 GB |
| 0.5 | 1 to 4 GB, in 1 GB steps |
| 1 | 2 to 8 GB, in 1 GB steps |
| 2 | 4 to 16 GB, in 1 GB steps |
| 4 | 8 to 30 GB, in 1 GB steps |
| 8 | 16 to 60 GB, in 4 GB steps |
| 16 | 32 to 120 GB, in 8 GB steps |

You pay for the CPU and memory of every instance, so choose a size from
[performance tests](../test/performance-tests.md#size-your-service-from-the-results). AWS's
[task size table](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_definition_parameters.html#task_size)
is the authority.

## Rate limits

| What | Limit | Can it change? |
| --- | --- | --- |
| Public frontend, per host | 1,000 requests a second (the **Medium** zone) | Yes: ask for **Low** (250) or **High** (5,000) in #cdp-support |
| API gateway, `dev` and `test` | 25 requests a second, bursts of 25 | Yes, ask the CDP team. See [Publish an API](../develop/publish-an-api.md) |
| API gateway, `perf-test`, `ext-test`, and `prod` | 100 requests a second, bursts of 200 | Yes, ask the CDP team |
| All API gateways in one environment, together | 10,000 requests a second, bursts of 5,000 | No |
| CDP credentials API, for app clients | 25 requests a second, bursts of 200. See [Manage API credentials](../develop/manage-api-credentials.md) | No |
| Cognito app clients in one user pool | 1,000. See [Manage API credentials](../develop/manage-api-credentials.md#delete-clients) | No |

The per-host limit applies to frontends in the public zone. It's set well above normal use, to protect CDP from
attacks.

## Sizes

| What | Limit | Details |
| --- | --- | --- |
| SQS or SNS message | 1 MiB | [Send and receive messages](../develop/send-and-receive-messages.md#queue-settings) |
| Upload request, all files together | 2,304 MB | [Accept file uploads](../develop/accept-file-uploads.md#limits) |
| Uploaded file, unless you set `maxFileSize` | 100 MB | [Accept file uploads](../develop/accept-file-uploads.md#limits) |
| Response through a Developer API key | About 4.5 MB | [Call other CDP services](../develop/call-other-cdp-services.md#call-your-service-from-your-own-machine) |
| API gateway compression | Responses over 1 MB, configurable up to 10 MB | [Publish an API](../develop/publish-an-api.md) |
| Vanity URL | 63 characters, including dots | [Put your service on the internet](../release/put-your-service-on-the-internet.md) |
| CDP Terminal disk | 20 GB, deleted when the session ends | [Use CDP Terminal](../operate/use-cdp-terminal.md) |
| Audit file | A new file every 64 MB or 90 seconds | [Record audit events](../operate/audit-events.md#check-your-events) |

## Time limits

| What | Limit | Details |
| --- | --- | --- |
| Test suite run | 2 hours | [Write journey tests](../test/journey-tests.md#run-tests-in-a-cdp-environment) |
| CDP Terminal session | 2 hours, or until you close the tab | [Use CDP Terminal](../operate/use-cdp-terminal.md) |
| Break-glass access to `prod` | 2 hours | [Inspect and fix data](../operate/inspect-data.md#get-emergency-access-to-production) |
| Developer API key | 24 hours outside `prod`, 2 hours in `prod` | [Call other CDP services](../develop/call-other-cdp-services.md#call-your-service-from-your-own-machine) |
| Web identity token | 15 minutes at most | [Call other CDP services](../develop/call-other-cdp-services.md#send-a-token-from-the-calling-service) |
| SQS visibility timeout | 60 seconds by default, up to 12 hours | [Send and receive messages](../develop/send-and-receive-messages.md#queue-settings) |
| FIFO deduplication window | 5 minutes | [Send and receive messages](../develop/send-and-receive-messages.md#send-to-a-fifo-queue) |

## Retention

| What | Kept for | Details |
| --- | --- | --- |
| Logs in OpenSearch | 6 weeks | [Use logs](../operate/logs.md#how-long-logs-are-kept) |
| Logs in S3 | Indefinitely, on request | [Use logs](../operate/logs.md#how-long-logs-are-kept) |
| CloudWatch logs | 14 days, or 90 days in `prod` | [Use logs](../operate/logs.md#how-long-logs-are-kept) |
| SQS messages | 14 days, 10 days on a dead-letter queue | [Send and receive messages](../develop/send-and-receive-messages.md#queue-settings) |
| MongoDB backups | Hourly for 30 days, daily for 90 days | [Use MongoDB](../develop/use-mongodb.md#backups-and-restores) |
| PostgreSQL backups | Any point in 30 days, daily for 90 days | [Use PostgreSQL](../develop/use-postgresql.md#backups) |
| Audit events | Indefinitely | [Record audit events](../operate/audit-events.md) |

## Related

- [Platform requirements](../platform-requirements.md): the rules every service follows
- [Environment variables](environment-variables.md): what CDP sets in your container

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Reference | 2 of 6 | [Environment variables](environment-variables.md) | **[Database red lines](database-red-lines.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

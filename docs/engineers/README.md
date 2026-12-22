# 💻 CDP for Engineers

CDP gives you a working service from a template, then lets you build, test, release, and run it yourself
through the CDP Portal. This section covers everything a developer, tester, or other engineer needs, from your first service to
fixing one in production.

There are two ways to use it:

| If you're... | Use |
| --- | --- |
| 🎓 **New to CDP** | The [Engineers path](#new-to-cdp-start-here): five pages, read in order, ending with a service running in `dev` |
| 🛠️ **Doing a task** | The [engineering guides](#engineering-guides): find the task, follow the page |

## New to CDP? Start here

| Step | Page | You'll come away knowing |
| --- | --- | --- |
| 1️⃣ | [What is CDP?](../shared/what-is-cdp.md) | What the platform does and doesn't do |
| 2️⃣ | [How CDP works](../shared/how-cdp-works.md) | Environments, zones, sidecars, and how a release reaches production |
| 3️⃣ | [Design rules](../architects/design-rules.md) | The constraints your code works within, and why |
| 4️⃣ | [Platform requirements](platform-requirements.md) | The contract every container must meet to start |
| 5️⃣ | [Your first service](first-service.md) | How to create, run, release, deploy, and check a service |

## Engineering guides

Before you build anything, check [Building blocks](../architects/building-blocks.md). It lists every capability and
how to get it: 🟢 automatic, 🔵 self-service, 🟡 on request, or 🔴 approval needed.

### Build

| Task | Covers |
| --- | --- |
| [Configure your service](build/configure-your-service.md) | Environment variables and secrets, per environment |
| [Store data](build/store-data.md) | Choosing a store, and the rules every store follows |
| ↳ [Use MongoDB](build/use-mongodb.md) | Your backend's database: indexes, locks, restores |
| ↳ [Use PostgreSQL](build/use-postgresql.md) | Requesting it, IAM connections, Liquibase migrations |
| ↳ [Use Redis](build/use-redis.md) | Session state in frontends |
| ↳ [Use S3 buckets](build/use-s3-buckets.md) | Requesting buckets, naming, versioning, sharing |
| [Call other CDP services](build/call-other-cdp-services.md) | Internal addresses, checking who's calling, Developer API keys |
| [Publish an API](build/publish-an-api.md) | API gateways, Cognito app clients, the API Hub |
| ↳ [Manage API credentials](build/manage-api-credentials.md) | Cognito app clients: create, rotate, and delete secrets, and monitor their use |
| [Call services outside CDP](build/call-services-outside-cdp.md) | The outbound proxy and allow lists |
| [Send and receive messages](build/send-and-receive-messages.md) | SNS topics, SQS queues, dead-letter queues |
| [Sign in users](build/sign-in-users.md) | Defra ID, Entra ID, federated credentials |
| [Accept file uploads](build/accept-file-uploads.md) | CDP Uploader and virus scanning |
| [Run scheduled jobs](build/run-scheduled-jobs.md) | Schedules, locking, and long-running work |
| [Use AI models](build/use-ai-models.md) | Amazon Bedrock and guardrails |
| [Build a prototype](build/build-a-prototype.md) | The GOV.UK Prototype Kit on CDP, passwords, testing outside Defra |

### Test

| Task | Covers |
| --- | --- |
| [Test locally](test/test-locally.md) | Local dependencies, and checking your logs before you deploy |
| [Write journey tests](test/journey-tests.md) | Browser tests in GitHub and CDP environments, BrowserStack |
| [Run performance tests](test/performance-tests.md) | JMeter in `perf-test`, and sizing your service |
| [Scan your code](test/scan-your-code.md) | SonarCloud on pull requests, and Dependency Explorer |

### Release

| Task | Covers |
| --- | --- |
| [Deploy your service](release/deploy.md) | Manual and automatic deployment, hotfixes, removing a service |
| [Put your service on the internet](release/put-your-service-on-the-internet.md) | Vanity URLs, WAF rules, shuttering |

### Operate

| Task | Covers |
| --- | --- |
| [Troubleshoot](operate/troubleshoot.md) | Won't start, 502 and 404 errors, leaked secrets |
| [Use logs](operate/logs.md) | Log format, OpenSearch, personal data |
| [Use metrics and alerts](operate/metrics-and-alerts.md) | Dashboards, custom metrics, tracing, alerts |
| [Be on call out of hours](operate/be-on-call.md) | Tier 1 and Tier 2 cover, PagerDuty, rotas, what CDP's on-call covers |
| [Use CDP Terminal](operate/use-cdp-terminal.md) | Run commands as your service: databases, buckets, proxy tests, files |
| [Inspect and fix data](operate/inspect-data.md) | Web tools for your data, admin services, emergency access, backups |
| [Record audit events](operate/audit-events.md) | The audit library |

### Reference

| Page | Look up |
| --- | --- |
| [Platform requirements](platform-requirements.md) | The container contract: port, health check, logging, config |
| [Environment variables](reference/environment-variables.md) | Every variable CDP sets in your container |
| [Limits](reference/limits.md) | CPU and memory sizes, rate limits |
| [Database red lines](reference/database-red-lines.md) | Database rules that don't bend, and what to do instead |
| [Log fields](reference/log-fields.md) | Indexed log fields and their types |
| [Templates and libraries](reference/templates.md) | Service templates, test templates, naming rules |
| [Common questions](reference/common-questions.md) | The questions teams ask most, each linked to its answer |

## When you've finished

You've finished the Engineers path: you know how CDP works, the rules your code follows, and the whole release
workflow. Next:

- Find your next task in the [engineering guides](#engineering-guides). Most teams start with configuration and data.
- Read [Shared responsibility](../shared/shared-responsibility.md), so you know what your team handles in
  production.
- Join [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6) for help and platform news.

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

💻 ▶️ **Start the Engineers path:** [What is CDP?](../shared/what-is-cdp.md) · 🏠 [Start here](../README.md)

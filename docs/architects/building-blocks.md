# 🧱 Building blocks

These are the capabilities you design with on CDP. Each one is provisioned and run by the platform, so your design
only needs to say **which** blocks a service uses and **how** they connect.

## How you get each one

| How | Meaning | Lead time |
| --- | --- | --- |
| 🟢 **Automatic** | Created with the service, or always available | None |
| 🔵 **Self-service** | Requested in the Portal, then checked and merged by the CDP team | Short |
| 🟡 **On request** | Ask the CDP team in #cdp-support | Days |
| 🔴 **Approval needed** | A restricted capability: discuss your use case with the CDP team first | Allow weeks |

> [!WARNING]
> Put 🔴 capabilities into your design early, and start the conversation with the CDP team before you commit to them.
> Approval isn't guaranteed.

## Catalogue

### Services

💻 **How to use these:** [Your first service](../engineers/first-service.md) · [Templates and libraries](../engineers/reference/templates.md)

| Building block | Use it for | How to get it |
| --- | --- | --- |
| Node.js frontend | Web pages, using Hapi and the GOV.UK Design System | 🟢 Template |
| Node.js backend | APIs, with or without MongoDB | 🟢 Template |
| .NET backend | APIs with MongoDB | 🟢 Template |
| Python backend | APIs | 🔴 Restricted template |
| Java backend | APIs | 🔴 Restricted template |
| GOV.UK Prototype Kit | Prototypes, usually in `ext-test` | 🟢 Template |
| Journey and performance test suites | Automated browser tests and JMeter load tests | 🟢 Template |

Every service starts from a [template](../engineers/reference/templates.md) with
logging, metrics, health checks, and proxy setup already wired in.

### Data

💻 **How to use these:** [Store data](../engineers/build/store-data.md): [MongoDB](../engineers/build/use-mongodb.md) · [PostgreSQL](../engineers/build/use-postgresql.md) · [Redis](../engineers/build/use-redis.md) · [S3](../engineers/build/use-s3-buckets.md)

| Building block | Use it for | Owned by | How to get it |
| --- | --- | --- | --- |
| MongoDB | Document data for a backend | One backend | 🟢 Automatic |
| PostgreSQL (Aurora Serverless v2) | Relational or geospatial data. PostGIS is installed | One backend | 🔴 Approval needed |
| Redis | Short-lived session and journey state | One frontend | 🟢 Automatic |
| S3 bucket | Files and binary data | One service | 🔵 Self-service |

> [!NOTE]
> MongoDB is the default. Choose PostgreSQL when the data is genuinely relational or geospatial, and expect to justify
> it. PostgreSQL schema changes are made with Liquibase migrations, applied through the Portal.

### Messaging

💻 **How to use these:** [Send and receive messages](../engineers/build/send-and-receive-messages.md)

| Building block | Use it for | How to get it |
| --- | --- | --- |
| SNS topic | Publishing events to one or more subscribers | 🔵 Self-service |
| SQS queue | Consuming events or work items, with a dead-letter queue created automatically | 🔵 Self-service |
| Subscription to another team's topic | Reacting to another service's events | 🟡 On request, with the owning team's permission |

Topics and queues come in **standard** (at-least-once, unordered) or **FIFO** (ordered, exactly-once) types. A topic
and its queues must be the same type.

### APIs

💻 **How to use these:** [Call other CDP services](../engineers/build/call-other-cdp-services.md) · [Publish an API](../engineers/build/publish-an-api.md) · [Manage API credentials](../engineers/build/manage-api-credentials.md)

| Building block | Use it for | How to get it |
| --- | --- | --- |
| Internal service address | Calls between services inside CDP | 🟢 Automatic |
| Private API gateway | Exposing a backend to the Defra network, in all environments | 🟡 On request |
| Public API gateway | Exposing a backend to the internet, in `ext-test` and `prod` | 🟡 On request |
| API Hub | Publishing OpenAPI documentation for other teams | 🟢 Opt in |

API gateways include WAF protection, vanity URL support, and optional authentication using
[Cognito client credentials](../engineers/build/manage-api-credentials.md). You **don't** need an
API gateway for calls between services inside CDP.

### Identity and access

💻 **How to use these:** [Sign in users](../engineers/build/sign-in-users.md) · [Configure your service](../engineers/build/configure-your-service.md) · [Call other CDP services](../engineers/build/call-other-cdp-services.md)

| Building block | Use it for | How to get it |
| --- | --- | --- |
| Microsoft Entra ID (AAD) sign-in | Internal users: Defra staff | 🟡 App registration through CCoE |
| Defra ID | External users: the public and businesses | 🟡 Onboard with the Defra ID team |
| Service-to-service tokens | Proving which CDP service is calling | 🟢 Automatic: AWS web identity tokens |
| Federated credentials | Calling Microsoft APIs (Graph, Dataverse) without stored secrets | 🟡 App registration change through CCoE |
| Secrets | Passwords and API keys, per service and environment | 🟢 Self-service in the Portal |

### Integration and other services

💻 **How to use these:** [Call services outside CDP](../engineers/build/call-services-outside-cdp.md) · [Accept file uploads](../engineers/build/accept-file-uploads.md) · [Record audit events](../engineers/operate/audit-events.md) · [Use AI models](../engineers/build/use-ai-models.md) · [Put your service on the internet](../engineers/release/put-your-service-on-the-internet.md)

| Building block | Use it for | How to get it |
| --- | --- | --- |
| Outbound proxy | Calling anything outside CDP | 🟢 Automatic. Add domains to the allow list by pull request |
| CDP Uploader | Virus-scanned file uploads into an S3 bucket | 🟡 On request |
| Audit logging | Recording sensitive events, separate from operational logs | 🟢 Library |
| Bedrock AI | Calling AI models hosted in the AWS London region | 🔴 Approval needed |
| Private Azure resources | Reaching Azure services over the Defra network (Private Link) | 🟡 Firewall changes |
| Vanity URL | A friendly address, such as `my-service.defra.gov.uk` | 🟡 On request, plus DNS delegation |
| Shuttering | Showing a maintenance page instead of your service | 🟢 Self-service in the Portal |

### Operations

💻 **How to use these:** [Use logs](../engineers/operate/logs.md) · [Use metrics and alerts](../engineers/operate/metrics-and-alerts.md) · [Inspect and fix data](../engineers/operate/inspect-data.md) · [Run scheduled jobs](../engineers/build/run-scheduled-jobs.md)

| Building block | Use it for | How to get it |
| --- | --- | --- |
| Logs in OpenSearch | Searching service logs | 🟢 Automatic |
| Metrics and dashboards in Grafana | Standard and custom metrics, dashboards promoted across environments | 🟢 Automatic |
| Alerts to Slack | Default and custom alerts | 🟢 Automatic |
| PagerDuty alerts | Out-of-hours paging for Tier 1 and Tier 2 services | 🟡 On request, with a fee |
| CDP Terminal and database web UIs | Inspecting data in non-production environments | 🟢 Self-service in the Portal |
| Scheduled work | Jobs that run on a timetable | 🟢 Built into your service, using a scheduling library |

## Not available

| Not available | Use instead |
| --- | --- |
| Lambdas and serverless functions | A backend service, with a queue if the work is event-driven |
| Separately scheduled jobs or batch containers | A scheduler library inside a service, with locking if several instances run |
| Off-the-shelf (COTS) products | CDP only hosts software your team builds |
| Windows or ARM containers | Linux x86 images |
| Direct access to AWS or the AWS console | The Portal, GitHub, and CDP Terminal |

## If you've read older CDP pages

Some older pages, especially the onboarding considerations, describe these capabilities as "not supported", "to be
provided", or "tbc". They are now available:

| Older pages say | Today |
| --- | --- |
| MongoDB is the only database | PostgreSQL is available, with approval |
| An API gateway will come later | Private and public API gateways are available |
| Secrets are set up by the platform team | Secrets are self-service in the Portal |
| Queues, topics, and buckets are set up by the platform team | Self-service in the Portal |
| Only Node.js and .NET are supported | Python and Java templates are available, with approval |
| Repositories are public, with private coming later | Private repositories are allowed where there's a justified need |
| Alerts only go to Slack | PagerDuty is available for out-of-hours paging |
| Dashboards need the platform team to roll out | Teams promote dashboards themselves |
| A way to query non-production databases is tbc | Database web UIs are in the Portal |
| Audit data is collect-only | Audit logs are readable in non-production environments |

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Your next page:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🏛️ [Architects](README.md) | [Principles and trade-offs](../shared/principles.md) | **[Design rules](design-rules.md)** |

🏠 [Start here](../README.md)

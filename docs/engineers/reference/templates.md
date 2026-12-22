<!-- cspell:ignore catbox dynamodb -->

# 📦 Templates and libraries

The templates you can create a service or test suite from, the libraries CDP publishes, and the rules for naming
things, including how CDP names the AWS resources it creates for you.

## Templates

You choose a template when you **Create** a service or test suite in the CDP Portal. Each one gives you a repository
that already meets the [platform requirements](../platform-requirements.md), with a build workflow, a `Dockerfile`,
local Docker Compose, logging, tracing, and tests.

| Template | Repository | Gives you |
| --- | --- | --- |
| Node.js frontend | [cdp-node-frontend-template](https://github.com/DEFRA/cdp-node-frontend-template) | A Hapi and GOV.UK Frontend service, in the public zone, with [Redis](../build/use-redis.md) for sessions |
| Node.js backend | [cdp-node-backend-template](https://github.com/DEFRA/cdp-node-backend-template) | A Hapi API, in the protected zone, with [MongoDB](../build/use-mongodb.md) |
| Node.js backend, minimal | [cdp-node-backend-no-db-template](https://github.com/DEFRA/cdp-node-backend-no-db-template) | A Hapi API, in the protected zone, with no database |
| .NET backend | [cdp-dotnet-backend-template](https://github.com/DEFRA/cdp-dotnet-backend-template) | An ASP.NET API, in the protected zone, with MongoDB |
| GOV.UK Prototype Kit | [cdp-node-prototype-template](https://github.com/DEFRA/cdp-node-prototype-template) | A prototype, in the public zone |
| Python backend | [cdp-python-backend-template](https://github.com/DEFRA/cdp-python-backend-template) | A Python API. Needs permission: ask the CDP team |
| Java backend | [cdp-java-backend-template](https://github.com/DEFRA/cdp-java-backend-template) | A Java API. Needs permission: ask the CDP team |
| Journey test suite | [cdp-node-journey-test-suite-template](https://github.com/DEFRA/cdp-node-journey-test-suite-template) | WebdriverIO browser tests. See [Write journey tests](../test/journey-tests.md) |
| Performance test suite | [cdp-perf-test-suite-template](https://github.com/DEFRA/cdp-perf-test-suite-template) | JMeter load tests. See [Run performance tests](../test/performance-tests.md) |

The Node.js templates use Vitest for unit tests. Each template's README explains how to run it.

To pick up improvements in an older service, compare it with its template's recent commits.

## Libraries

CDP's Node.js libraries are in [cdp-libraries](https://github.com/DEFRA/cdp-libraries), and published to npm:

| Package | Use it to | Guide |
| --- | --- | --- |
| [`@defra/hapi-tracing`](https://www.npmjs.com/package/@defra/hapi-tracing) | Pass the `x-cdp-request-id` header between services | [Use metrics and alerts](../operate/metrics-and-alerts.md#follow-a-request-across-services) |
| [`@defra/cdp-metrics`](https://www.npmjs.com/package/@defra/cdp-metrics) | Record custom metrics | [Use metrics and alerts](../operate/metrics-and-alerts.md#add-your-own-metrics) |
| [`@defra/cdp-auditing`](https://www.npmjs.com/package/@defra/cdp-auditing) | Record audit events | [Record audit events](../operate/audit-events.md) |
| [`@defra/cdp-log-pipeline`](https://www.npmjs.com/package/@defra/cdp-log-pipeline) | Check what your logs will look like in OpenSearch | [Test locally](../test/test-locally.md#check-your-logs-before-you-deploy) |
| [`@defra/hapi-auth-oidc`](https://www.npmjs.com/package/@defra/hapi-auth-oidc) | Sign in with OpenID Connect, using federated credentials | [Sign in users](../build/sign-in-users.md) |
| [`@defra/hapi-secure-context`](https://www.npmjs.com/package/@defra/hapi-secure-context) | Load CDP's extra certificate authorities | [Environment variables](environment-variables.md#data-stores) |
| [`@defra/catbox-dynamodb`](https://www.npmjs.com/package/@defra/catbox-dynamodb) | Use DynamoDB as a Hapi cache | |
| [`@defra/hapi-connect`](https://www.npmjs.com/package/@defra/hapi-connect) | Mount `connect`-style middleware on a Hapi route | |
| [`@defra/cdp-validation-kit`](https://www.npmjs.com/package/@defra/cdp-validation-kit) | Validate CDP data | |

## Naming rules

A name is fixed for the life of a service, test suite, or repository. It's the key every part of CDP uses: the
repository, addresses, certificates, IAM, builds, proxies, queues, dashboards, and more. To rename, you would have
to delete everything and create it again, so neither the Portal nor the CDP team can rename anything. To change the
address users see, add a [vanity URL](../release/put-your-service-on-the-internet.md).

Names are **lowercase words separated by hyphens, 32 characters at most**.

| Do | Avoid |
| --- | --- |
| A clear name, optionally with a type: `bee-health-frontend`, `bee-health-api`, `bee-health-journey-tests` | Temporary words: `new`, `next` |
| The same stem for a family of services | Versions: `v1`, `v2` |
| Types such as `-frontend`, `-backend`, `-api`, `-prototype`, `-journey-tests`, `-performance-tests` | Git terms: `main`, `develop`, `repo` |
| | Project phases: `alpha`, `beta`, `discovery` |
| | Product or framework names: `react`, `htmx` |
| | Acronyms nobody will understand, such as `bh-frontend` |

## AWS resource names

CDP names every AWS resource it creates by a fixed rule, so you can work out any resource's name or ARN in any
environment. Each environment is a separate AWS account, in `eu-west-2`:

| Resource | Name | Example ARN in `test` |
| --- | --- | --- |
| Your service's IAM role | `<service>` | `arn:aws:iam::756547862786:role/bee-health-api` |
| An external identity's IAM role | `<service>-<identity>-oidc` | `arn:aws:iam::756547862786:role/bee-health-api-gio-oidc` |
| SQS queue | `<queue>` | `arn:aws:sqs:eu-west-2:756547862786:bee_reports` |
| Its dead-letter queue | `<queue>-deadletter` | `arn:aws:sqs:eu-west-2:756547862786:bee_reports-deadletter` |
| SNS topic | `<topic>` | `arn:aws:sns:eu-west-2:756547862786:hive_inspected` |
| S3 bucket | `<env>-<bucket>-<suffix>` | `arn:aws:s3:::test-bee-uploads-6bf3a` |

FIFO queues and topics end in `.fifo`, and a FIFO dead-letter queue is `<queue>-deadletter.fifo`.

Bucket names must be unique across all of AWS, so they include the environment and a suffix:

| Environment | AWS account | Bucket suffix |
| --- | --- | --- |
| `dev` | `332499610595` | `c63f2` |
| `test` | `756547862786` | `6bf3a` |
| `perf-test` | `120185944470` | `05244` |
| `ext-test` | `711387132227` | `8ec5c` |
| `prod` | `409408189387` | `75ee2` |

A few older buckets have a random 12-character suffix instead. If yours doesn't match, ask in
[#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6).

Don't write account IDs or suffixes into your code. Put names and ARNs in your
[configuration](../build/configure-your-service.md) for each environment, so the same image works everywhere.

## Related

- [Your first service](../first-service.md): create a service from a template
- [Environment variables](environment-variables.md): what CDP sets in your container

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Reference | 5 of 6 | [Log fields](log-fields.md) | **[Common questions](common-questions.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

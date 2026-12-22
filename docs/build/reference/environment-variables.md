<!-- cspell:ignore truststore TRUSTSTORE Serilog ASPNETCORE -->

# 🔣 Environment variables

The environment variables CDP sets in your service's container, and the ones the templates read. Values here are for
`dev` unless they're the same everywhere.

**Where they come from:** most are in [`cdp-app-config`](https://github.com/DEFRA/cdp-app-config), in
`global/global_protected_fixed.env` and `environments/<env>/defaults.env`. You can override environment defaults in
your own service's configuration, but not the global fixed values. See
[Which value wins](../develop/configure-your-service.md#which-value-wins).

## Set in every service

### Port and runtime

| Variable | Value | Notes |
| --- | --- | --- |
| `PORT` | `8085` | Fixed. Listen on this port. See [Platform requirements](../platform-requirements.md#6-and-7-start-with-no-arguments-on-port-8085) |
| `ASPNETCORE_URLS` | `http://+:8085` | Fixed. For .NET services |
| `ASPNETCORE_ENVIRONMENT` | `Production` | Fixed, in every environment. Use `ENVIRONMENT` to tell environments apart |
| `ENVIRONMENT` | `dev`, `test`, `perf-test`, `ext-test`, or `prod` | The environment the service is running in |
| `SERVICE_VERSION` | Such as `1.4.2` | The version deployed. The templates add it to every log line |

### Outbound proxy

| Variable | Value | Notes |
| --- | --- | --- |
| `HTTP_PROXY` | `http://localhost:3128` | The proxy for calls outside CDP. See [Call services outside CDP](../develop/call-services-outside-cdp.md) |
| `GLOBAL_AGENT_NO_PROXY` | `.cdp-int.defra.cloud`, and the S3, SQS, SNS, and DynamoDB endpoints | Addresses that skip the proxy, for services using `global-agent` |
| `CDP_HTTP_PROXY` | `http://proxy.<env>.cdp-int.defra.cloud:80` | Older. Use `HTTP_PROXY` |
| `CDP_HTTPS_PROXY` | `https://proxy.<env>.cdp-int.defra.cloud:443` | Older, still supported. Use `HTTPS_PROXY` for new changes |

Services from current Node.js templates also have `NODE_USE_ENV_PROXY=1`, `HTTPS_PROXY`, and `NO_PROXY`, so Node.js
uses the proxy by itself. To add them to an older service, see
[Update an older service](../develop/call-services-outside-cdp.md#update-an-older-service).

### AWS

| Variable | Value | Notes |
| --- | --- | --- |
| `AWS_REGION` | `eu-west-2` | Every environment |
| `AWS_ACCOUNT` | `332499610595` in `dev` | The environment's AWS account. See [the table below](#aws-accounts) |
| `S3_ENDPOINT` | `https://s3.eu-west-2.amazonaws.com` | Point it at a local emulator when you run locally |
| `SQS_ENDPOINT` | `https://sqs.eu-west-2.amazonaws.com` | As above |
| `SNS_ENDPOINT` | `https://sns.eu-west-2.amazonaws.com` | As above |
| `DYNAMODB_ENDPOINT` | `https://dynamodb.eu-west-2.amazonaws.com` | As above |

You never need AWS keys: the AWS SDKs get credentials from your service's IAM role.

### Calling other services and APIs

| Variable | Value | Notes |
| --- | --- | --- |
| `CDP_JWT_ISSUER` | `https://a19dfab3-….tokens.sts.global.api.aws` in `dev` | The issuer of your service's identity tokens. See [Call other CDP services](../develop/call-other-cdp-services.md#check-the-token-in-the-receiving-service) and [Sign in users](../develop/sign-in-users.md#set-up-a-federated-credential) |
| `CDP_JWT_JWKS_URI` | The issuer, with `/.well-known/jwks.json` | Public keys for checking those tokens |
| `CDP_JWT_OIDC_URL` | The issuer, with `/.well-known/openid-configuration` | The issuer's OpenID configuration |
| `CDP_API_BASE_URL` | `https://cdp-mono-lambda.api.<env>.cdp-int.defra.cloud` | The CDP credentials API, for managing [API app clients](../develop/manage-api-credentials.md) |
| `TRACING_HEADER` | `x-cdp-request-id` | The header that [traces a request](../operate/metrics-and-alerts.md#follow-a-request-across-services) across services. `TraceHeader` holds the same value for .NET |

### Data stores

| Variable | Value | Notes |
| --- | --- | --- |
| `MONGO_URI` | The environment's MongoDB cluster, with AWS authentication and TLS | Backends. Your database is named after your service. See [Use MongoDB](../develop/use-mongodb.md). `Mongo__DatabaseUri` holds the same value for .NET |
| `REDIS_HOST` | The environment's Redis cluster | Frontends. See [Use Redis](../develop/use-redis.md) |
| `TRUSTSTORE_CDP_ROOT_CA` | A base64 certificate | CDP's root certificate authority, for TLS inside CDP |
| `TRUSTSTORE_RDS_ROOT_CA` | A base64 certificate | Amazon RDS's root certificate authority, for TLS to PostgreSQL |

### Logging and auditing

| Variable | Value | Notes |
| --- | --- | --- |
| `LOG_LEVEL` | `info` in `prod` | The Node.js templates' log level |
| `Serilog__MinimumLevel__Default` | `Information` in `prod` | The same for .NET. `Serilog__MinimumLevel__Override__Microsoft` and `__System` are also `Information` |
| `CDP_AUDIT_STREAM` | `cdp-<env>-firehose-audit` | Where [audit events](../operate/audit-events.md) are stored |

## Read by the Node.js templates

The templates read these. Most have sensible defaults, so set them only to change behaviour, in your own
[configuration](../develop/configure-your-service.md):

| Variable | Template | What it does |
| --- | --- | --- |
| `HOST` | Both | The address the server listens on |
| `LOG_ENABLED`, `LOG_FORMAT` | Both | Turn logging on, and choose `ecs` (deployed) or `pino-pretty` (local) |
| `LOG_REDACT` | Frontend | Hide sensitive fields in logs. On by default when deployed |
| `MONGO_DATABASE` | Backend | The database name. Defaults to your service's name |
| `MONGO_READ_PREFERENCE`, `MONGO_RETRY_WRITES` | Backend | MongoDB client options |
| `SESSION_CACHE_ENGINE` | Frontend | `redis` when deployed, `memory` locally |
| `SESSION_CACHE_NAME`, `SESSION_CACHE_TTL` | Frontend | The session cache's name, and how long sessions last |
| `SESSION_COOKIE_PASSWORD` | Frontend | Encrypts the session cookie. **A secret** |
| `SESSION_COOKIE_SECURE`, `SESSION_COOKIE_TTL` | Frontend | Session cookie options |
| `REDIS_USERNAME`, `REDIS_PASSWORD` | Frontend | Redis credentials. **Secrets**, set by CDP when your frontend is created |
| `REDIS_KEY_PREFIX`, `REDIS_TLS`, `USE_SINGLE_INSTANCE_CACHE` | Frontend | Redis client options |
| `ASSET_PATH`, `STATIC_CACHE_TIMEOUT` | Frontend | Where static files are served from, and how long browsers cache them |
| `ENABLE_SECURE_CONTEXT` | Frontend | Load the `TRUSTSTORE_*` certificates for TLS. On by default when deployed |
| `GOOGLE_TAG_MANAGER_KEY` | Frontend | Google Tag Manager, if you use it |
| `AWS_EMF_ENVIRONMENT` | Both | Set to `Local` in tests, so [custom metrics](../operate/metrics-and-alerts.md#add-your-own-metrics) aren't sent |

## Set in CDP Terminal and test suites

| Variable | Where | What it is |
| --- | --- | --- |
| `SERVICE` | CDP Terminal | The service the terminal was opened for |
| `MONGO_CLUSTER_HOSTS` | CDP Terminal | The MongoDB cluster's hosts |
| `PROFILE` | Test suites | The [profile](../test/journey-tests.md#run-a-different-set-of-tests) chosen for the run |

## AWS accounts

| Environment | `AWS_ACCOUNT` |
| --- | --- |
| `dev` | `332499610595` |
| `test` | `756547862786` |
| `perf-test` | `120185944470` |
| `ext-test` | `711387132227` |
| `prod` | `409408189387` |

## Related

- [Configure your service](../develop/configure-your-service.md): set your own variables and secrets
- [Platform requirements](../platform-requirements.md): read configuration from environment variables

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Reference | 1 of 6 | [Record audit events](../operate/audit-events.md) | **[Limits](limits.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

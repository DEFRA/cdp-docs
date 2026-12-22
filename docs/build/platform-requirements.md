# 🎯 Platform requirements

Every service on CDP must meet these requirements. If it doesn't, it is likely to fail to start, fail its health
check, or lose its logs. Services created from a CDP template already meet all of them, so this page matters most when
you change your Dockerfile, logging, or startup.

> [!IMPORTANT]
> Keep your service close to its template. Changing one of the things below can stop your service starting on CDP.

## The requirements

| | Requirement | Value |
| --- | --- | --- |
| 1 | Create the service through the CDP Portal | **Create** → **Microservice** |
| 2 | Build one Docker container | One image per service |
| 3 | Use Linux on x86 | No ARM images, no Windows containers |
| 4 | Include `curl` and a shell | Needed by the health check |
| 5 | Build and publish with the CDP build action | Images come only from CDP's private registry |
| 6 | Start from an `ENTRYPOINT` with no arguments | CDP can't pass startup arguments |
| 7 | Listen on the port in `PORT` | `8085` |
| 8 | Log to stdout as JSON in Elastic Common Schema | Never to a file |
| 9 | Read configuration from environment variables | From `cdp-app-config` |
| 10 | Read secrets from environment variables | Set in the Portal; never shared between services |
| 11 | Use the data store for your service type | See [Data stores](#11-data-stores) |
| 12 | Send outbound traffic through the proxy | From `HTTP_PROXY`, port 443 only |

## Details

### 1. Create the service through the Portal

The **Create** flow sets up everything the service needs to run: its GitHub repository from a template, build and
deploy workflows, DNS and TLS certificates, AWS roles and permissions, a container registry, secrets storage, proxy
credentials, networking, and a database for backends. A repository you create any other way can't be deployed.

### 2 and 3. One Linux x86 container

CDP runs every service on AWS ECS Fargate from a standard task definition. There are no virtual machines and no
other hosting. You can use any base image, as long as it's Linux on x86.

### 4. `curl` and a shell, for the health check

ECS checks each instance is alive by running this inside the container:

```text
CMD-SHELL curl -f http://localhost:8085/health || exit 1
```

| Setting | Value |
| --- | --- |
| Interval | Every 30 seconds |
| Timeout | 5 seconds |
| Failures before replacement | 3 in a row |
| Longest time before restart | 95 seconds |

The check needs a shell because it uses `|| exit 1`. Every service uses the same check, which makes failures easier
to diagnose.

> [!NOTE]
> This checks that the container is alive, not that your service works. A `/health` endpoint that returns `200`
> passes even if your database is unreachable. Add your own alerts for whether the service is actually working.

### 5. Use the CDP build action

The `publish` workflow in your repository uses the CDP build action to build your image and push it to CDP's private
registry. Only your repository's workflows can publish to it. You can add steps to the workflow, but keep the build
action: CDP updates the build process through it.

### 6 and 7. Start with no arguments, on port 8085

CDP launches every container the same way, without arguments, and routes traffic to the port in the `PORT`
environment variable, which is always `8085`.

### 8. Log to stdout in Elastic Common Schema

A sidecar container reads your stdout and sends it to OpenSearch. CDP only indexes a set of supported fields, and
wildcard keys such as `req.header.<name>` aren't supported.

- Lines logged with `log.level: error` appear automatically on your default dashboard.
- Logs written to a file, or in the wrong format, are lost or arrive with missing fields.

See [Log fields](reference/log-fields.md), and [Test locally](test/test-locally.md) to check your logs before you
deploy.

### 9 and 10. Configuration and secrets in environment variables

- **Configuration** lives in the `cdp-app-config` repository, per service and per environment.
- **Secrets** are set in the CDP Portal, stored in AWS Secrets Manager, and injected when the service starts. Each
  service has its own secrets: if two services need the same value, set it on both.

Both take effect when you next deploy. See [Configure your service](develop/configure-your-service.md).

### 11. Data stores

The data store a service can use depends on its type:

| Service type | Can use | Can't use |
| --- | --- | --- |
| Frontend | Redis, for short-lived session state | MongoDB, PostgreSQL |
| Backend | Its own MongoDB database, or PostgreSQL with approval | Redis |

Every backend gets its own database on CDP's shared MongoDB, authenticated with AWS IAM. See
[Store data](develop/store-data.md).

### 12. Outbound traffic through the proxy

Each service gets proxy credentials automatically, in `HTTP_PROXY`. Apart from connections to its data stores, a
service can only send traffic to the proxy, on port 443. The proxy blocks any domain that isn't on the service's
allow list. See [Call services outside CDP](develop/call-services-outside-cdp.md).

## Related

- [Design rules](../architecture/design-rules.md): why these rules exist, and what they mean for your design
- [How CDP works](../onboarding/how-cdp-works.md): sidecars, deployment, and health checks in context

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Your next page:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 💻 [Build](README.md) | [Design rules](../architecture/design-rules.md) | **[Your first service](first-service.md)** |

🏠 [Start here](../README.md)

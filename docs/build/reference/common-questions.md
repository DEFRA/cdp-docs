# ❓ Common questions

The questions teams ask the CDP team most often. Each one links to the part of this guide that answers it.

## The platform

- [What is CDP, and what doesn't it do?](../../onboarding/what-is-cdp.md#what-cdp-doesnt-do)
- [Can I use Kubernetes, Lambda, or a serverless design?](../../architecture/when-the-answer-is-no.md#infrastructure)
- [Can I run an off-the-shelf (COTS) product or a vendor's container?](../../architecture/when-the-answer-is-no.md#technology)
- [What must my container do to start on CDP?](../platform-requirements.md#the-requirements)
- [Can I rename my service?](templates.md#naming-rules)
- [What is `ext-test` for?](../../onboarding/how-cdp-works.md#environments)
- [What CPU and memory sizes can I choose?](limits.md#cpu-and-memory)
- [What are the AWS account IDs for each environment?](environment-variables.md#aws-accounts)
- [How are my queues, topics, buckets, and IAM roles named?](templates.md#aws-resource-names)
- [What will CDP cost us?](../../onboarding/costs.md#what-you-pay-for)

## Access

- [I can't open the CDP Portal, even on the VPN](../operate/troubleshoot.md#you-cant-reach-cdp)
- [I get `DNS_PROBE_FINISHED_NXDOMAIN`, or I'm on Azure Virtual Desktop](../operate/troubleshoot.md#you-cant-reach-cdp)
- [Why has my Portal account been disabled?](../operate/troubleshoot.md#your-portal-account-is-disabled)
- [Can I get access to production?](../operate/inspect-data.md#get-emergency-access-to-production)
- [How do I look at, or fix, data in an environment?](../operate/inspect-data.md#choose-a-tool)

## Configuration and secrets

- [Should this value be configuration or a secret?](../develop/configure-your-service.md#decide-where-each-value-goes)
- [Why isn't my new secret or configuration value showing up?](../develop/configure-your-service.md#apply-your-changes)
- [Can I see the value of a secret?](../operate/use-cdp-terminal.md#read-your-secrets)
- [Can two services share a secret?](../develop/configure-your-service.md#rules-for-secrets)

## Calling other services

- [Do I need an API gateway to call another CDP service?](../develop/call-other-cdp-services.md)
- [How do I stop other services calling my backend?](../develop/call-other-cdp-services.md#check-whos-calling-your-backend)
- [How do I call an API outside CDP?](../develop/call-services-outside-cdp.md#add-a-domain-to-your-allow-list)
- [Can I use a port other than 443?](../develop/call-services-outside-cdp.md#ports-other-than-80-and-443)
- [Can I connect to an SFTP server?](../develop/call-services-outside-cdp.md#connect-to-an-sftp-server)
- [Which IP addresses do I give a third party to allow?](../develop/call-services-outside-cdp.md#give-your-ip-addresses-to-a-third-party)
- [How do I call Microsoft Graph or Azure without a secret?](../develop/sign-in-users.md#call-microsoft-apis-without-a-secret)

## APIs

- [Should my API be private or public?](../develop/publish-an-api.md#choose-private-or-public)
- [Can my API have a public vanity URL?](../release/put-your-service-on-the-internet.md#get-a-vanity-url)
- [How do callers get credentials for my API?](../develop/publish-an-api.md#give-callers-credentials)
- [How do I rotate an app client's secret without downtime?](../develop/manage-api-credentials.md#rotate-a-secret-without-downtime)
- [What are the rate limits?](limits.md#rate-limits)

## Messaging

- [How do I get a queue or topic?](../develop/send-and-receive-messages.md#request-queues-and-topics)
- [How do I subscribe to another team's topic?](../develop/send-and-receive-messages.md#subscribe-to-another-teams-topic)
- [Can a subscription filter the messages it gets?](../develop/send-and-receive-messages.md#queue-settings)
- [Should I use a standard or FIFO queue?](../develop/send-and-receive-messages.md#standard-or-fifo)
- [How do I re-drive messages from a dead-letter queue?](../develop/send-and-receive-messages.md#handle-failed-messages)
- [Can a service in Azure use my queue?](../develop/send-and-receive-messages.md#let-a-service-in-azure-use-a-queue)

## Data and files

- [Which database should I use?](../develop/store-data.md#choose-a-store)
- [Can I have a PostgreSQL database?](../develop/use-postgresql.md#request-a-database)
- [Can my backend use Redis?](../platform-requirements.md#11-data-stores)
- [Why is `KEYS` blocked in Redis?](../develop/use-redis.md#look-at-keys-in-an-environment)
- [Will MongoDB recycling affect my service?](../develop/use-mongodb.md#recycling)
- [Can you restore my data, or roll back a bad release with a restore?](../operate/inspect-data.md#get-data-back-after-a-loss)
- [How do I get an S3 bucket?](../develop/use-s3-buckets.md#request-a-bucket)
- [Can objects in my bucket be deleted automatically?](../develop/use-s3-buckets.md#automatic-deletion)
- [Can another service, or a service in Azure, use my bucket?](../develop/use-s3-buckets.md#share-a-bucket)
- [What's the largest file a user can upload?](../develop/accept-file-uploads.md#limits)
- [Why do I get a `302` from `/upload-and-scan`?](../../architecture/patterns/file-upload.md#things-to-know)

## Errors

- [My service won't start](../operate/troubleshoot.md#your-service-wont-start)
- [Why am I getting `502 Bad Gateway`?](../operate/troubleshoot.md#502-errors)
- [Why am I getting `404 Not Found` for my whole service?](../operate/troubleshoot.md#404-errors)
- [Why am I getting `400` errors about cookies?](../operate/troubleshoot.md#400-errors-from-cookies)

## Logs, metrics, and alerts

- [Where are my logs?](../operate/logs.md#find-your-logs)
- [Why can't I find my log fields in OpenSearch?](../operate/logs.md#find-missing-logs)
- [How long are logs kept?](../operate/logs.md#how-long-logs-are-kept)
- [My dashboard in `dev` shows no data](../operate/metrics-and-alerts.md#if-it-doesnt-work)
- [How do I get my dashboard into other environments?](../operate/metrics-and-alerts.md#promote-to-other-environments)
- [Can alerts go to Slack, or page us out of hours?](../operate/metrics-and-alerts.md#send-alerts-to-slack)
- [How do I send audit events to the Security Operations Centre?](../operate/audit-events.md#how-audit-events-work)

## Testing and releasing

- [How do I run performance tests, and why is there a time limit?](../test/performance-tests.md#how-performance-tests-work)
- [Who does penetration testing, and when?](../../onboarding/going-live.md#penetration-testing)
- [Jest fails on an ESM-only package, or with `@shelf/jest-mongodb`](../test/test-locally.md#run-your-unit-tests)
- [My scheduled job runs more than once](../develop/run-scheduled-jobs.md#run-each-job-on-one-instance-only)
- [Does a service that only runs scheduled jobs need an HTTP server?](../develop/run-scheduled-jobs.md#choose-a-scheduler-library)
- [What is the ServiceNow change request on my production deployment?](../release/deploy.md#release-to-production)
- [How do I roll back a release?](../release/deploy.md#roll-back)
- [When does CDP patch things, and do I need to redeploy?](../../security/security-posture.md#patching-and-maintenance)
- [Can I use Amazon Bedrock?](../develop/use-ai-models.md#get-access)

## Related

- [Troubleshoot](../operate/troubleshoot.md): when something is broken
- [When the answer is no](../../architecture/when-the-answer-is-no.md): requests CDP can't support, and what to do
  instead
- [Building blocks](../../architecture/building-blocks.md): every capability, and how to get it

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Reference | 6 of 6 | [Templates and libraries](templates.md) | 🏁 **[Back to the guides](../README.md#build-guides)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

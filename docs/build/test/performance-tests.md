<!-- cspell:ignore Dhttp Dhttps -->

# 📈 Run performance tests

Find out how your service behaves at its expected peak load, and use the results to choose its size for production.

**How to get it:** 🔵 Self-service. Create a performance test suite in the CDP Portal, and run it in `perf-test`.

## How performance tests work

A performance test suite is its own repository, built from a [JMeter](https://jmeter.apache.org/) template. JMeter is
Defra's approved performance testing tool. Your team writes and runs its own tests.

Performance tests run only in the **`perf-test`** environment. Deploy your service there at the size you'd use in
`prod`, so the results tell you how it will behave in production.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    T["icon:jmeter Test suite"] -->|"🔒 load"| S["icon:ecs-service Your service"]
    S -->|"🔒"| D[("icon:mongodb Data stores")]
    T -->|"🔒 report"| P["icon:ecs-service CDP Portal"]

    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class T,S be
    class D data
    class P platform
```

## Create a test suite

1. In the [CDP Portal](https://portal.cdp-int.defra.cloud/), select **Create**, then **Performance Test Suite**.
2. Name it, choose your team, and create it.
3. In `entrypoint.sh`, replace `service-name` in `SERVICE_ENDPOINT` with your service's name. The suite tests
   `https://<service>.perf-test.cdp-int.defra.cloud` by default.
4. Write your test plan in `scenarios/test.jmx`, using the JMeter desktop app. Use the `domain`, `port`, and
   `protocol` properties the script passes in, rather than a fixed address.

Every push to `main` builds a new version. The Portal always runs the latest build.

> [!CAUTION]
> Test suite repositories are public. Never put credentials or secrets in them.

## Run it

1. In the CDP Portal, go to [Test suites](https://portal.cdp-int.defra.cloud/test-suites) and select your suite.
2. Choose `perf-test`, a runner size, and optionally a [profile](journey-tests.md#run-a-different-set-of-tests), such
   as the number of users.
3. Select **Run**.

When it finishes, the Portal shows the result and a link to the JMeter report. To run on a regular schedule, use the
suite's **Automations** tab, as for [journey tests](journey-tests.md#run-tests-on-a-schedule).

> [!WARNING]
> A test run stops after **2 hours**. Long soak tests rarely find useful problems for the cost. Run focused load,
> stress, and spike tests at realistic peaks instead, and repeat them as you fix what they find.

### Try it on your machine

The suite's `compose.yml` runs your service, Redis, an AWS emulator, and the tests. Change
`defradigital/service-name` to your service's image, then:

```bash
docker compose up --build
```

The tests start when everything is healthy. Reports are written to `./reports`.

## Size your service from the results

You choose your service's number of instances, CPU, and memory each time you
[deploy](../release/deploy.md#size-your-service), and you pay for all of them. Use performance tests to find the
smallest size that handles your peak:

1. Work out your expected peak: requests per second, and the number of users at once.
2. Deploy to `perf-test` at the size you think you need.
3. Run a test at that peak. Watch response times, errors, and CPU and memory on your service's
   [dashboards](../operate/metrics-and-alerts.md).
4. If it struggles, add instances or a larger size. If it's barely busy, reduce them. Run the test again.
5. Deploy to `prod` with the size that handled your peak, with some room to spare.

The CPU and memory combinations you can choose are set by AWS Fargate. See [Limits](../reference/limits.md).

### Limits your test can hit

Your test can hit CDP's rate limits before your service is under real strain. Check them when you plan your load:

| Path | Limit |
| --- | --- |
| A public frontend, per host | 1,000 requests a second by default. See [Limits](../reference/limits.md#rate-limits) |
| An API gateway | Its own rate and burst limits. See [Publish an API](../develop/publish-an-api.md) |

## Call something outside CDP

> [!WARNING]
> Don't call external services in a performance test. Many have rate limits, firewalls, and bot protection, and are
> likely to block an automated test. Use a stub instead.

If you must, JMeter doesn't use the proxy environment variable by itself. Add the proxy to the `jmeter` command in
`entrypoint.sh`:

```bash
-Dhttp.proxyHost=localhost -Dhttp.proxyPort=3128 \
-Dhttps.proxyHost=localhost -Dhttps.proxyPort=3128
```

The domain must also be on the suite's [allow list](../develop/call-services-outside-cdp.md#add-a-domain-to-your-allow-list).

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| The test hits the wrong address | `SERVICE_ENDPOINT` still says `service-name` | Set it to your service's name in `entrypoint.sh` |
| You can't choose an environment other than `perf-test` | Performance tests only run there | Use `perf-test` |
| The run stopped at 2 hours | The platform time limit | Run shorter, focused tests |
| Errors start at a steady rate, while your service looks idle | You've hit a rate limit | Check [Limits](../reference/limits.md#rate-limits), and ask the CDP team if you need a higher one |
| Calls outside CDP fail | JMeter isn't using the proxy, or the domain isn't allowed | Add the proxy settings, and request the domain |
| The Portal runs old tests | The latest build hadn't finished | Wait for the **Actions** build, then run again |

## Related

- [Deploy your service](../release/deploy.md): set the size you chose
- [Use metrics and alerts](../operate/metrics-and-alerts.md): watch your service during a test

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Test | 3 of 4 | [Write journey tests](journey-tests.md) | **[Scan your code](scan-your-code.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

# 🧭 Write journey tests

Test your service the way users do, in a real browser, on your machine, in a GitHub workflow, and against your
deployed service in a CDP environment.

**How to get it:** 🔵 Self-service. Create a test suite in the CDP Portal.

## How journey tests work

A journey test suite is its own repository, built from a WebdriverIO template. It opens your frontend in a browser,
clicks through it, and checks what happens. You can run it in three places:

| Where | Runs against | Use it to | Command or button |
| --- | --- | --- | --- |
| Your machine | Services on `localhost` | Write and fix tests, with the browser visible | `npm run test:local` |
| A GitHub workflow | Services in Docker Compose on the runner | Test a pull request before it merges | `npm run test:github` |
| CDP | Your deployed services in `dev`, `test`, or `perf-test` | Test what's really deployed | **Run** in the Portal |

GitHub runners can't reach CDP environments, so tests in GitHub always run against services in Docker Compose.

## Create a test suite

1. In the [CDP Portal](https://portal.cdp-int.defra.cloud/), select **Create**, then **Journey Test Suite**.
2. Name it, choose your team, and create it, as for a [service](../first-service.md).
3. Read the new repository's README. It explains how to write tests.

Every push to `main` builds a new version of the suite. The Portal always runs the latest build, so check the
**Actions** tab in GitHub has finished before you run it.

> [!CAUTION]
> Test suite repositories are public. Never put credentials or secrets in them.

## Run tests on your machine

1. Start your services, for example with [Docker Compose](test-locally.md).
2. In `wdio.local.conf.js`, set `baseUrl` to your frontend's local address.
3. Run:

   ```bash
   npm run test:local
   ```

The browser opens so you can watch, and the Allure report opens at the end.

## Run tests in a GitHub workflow

The suite's `compose.yml` runs a Selenium browser, MongoDB, Redis, and an AWS emulator, with commented-out examples of
a frontend and backend. Add the services you're testing. Images of public CDP services are on
[Defra's Docker Hub](https://hub.docker.com/u/defradigital). Services in private or internal repositories are only
there if their build sets `push-dockerhub: true`.

Inside Compose, services reach each other by name, such as `mongodb://mongodb:27017/`. Only expose port `4444`, for
Selenium: the browser runs inside Compose and reaches everything else.

To try it on your machine:

```bash
docker compose pull
docker compose up -d
npm run test:github
```

Then run the suite in GitHub in any of these ways:

- **By hand:** in the suite's repository, go to **Actions**, select **Journey Tests**, then **Run workflow**.
- **On a service's pull request:** build the pull request's image, then call the suite's `run-journey-tests` action
  with that image. In the service's workflow:

  ```yaml
  test:
    name: Run journey tests
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t defradigital/bee-health-frontend:${{ github.sha }} .
      - uses: DEFRA/bee-health-journey-tests/run-journey-tests@main
        with:
          bee-health-frontend: ${{ github.sha }}
  ```

  The input name must match one in the suite's `run-journey-tests/action.yml`. It sets the image version Compose uses
  for that service, so the tests run your pull request's code alongside the latest version of everything else.
  Suites created before March 2025 don't have this action: see
  [the template change](https://github.com/DEFRA/cdp-node-journey-test-suite-template/commit/21d47a6bf9fedef534ab00a0d7bf941dff42ecde).

- **After a service is published:** in the service's repository, add `.github/workflows/journey-tests.yml`:

  ```yaml
  name: Journey Tests
  on:
    workflow_dispatch:
    workflow_run:
      workflows: ['Publish']
      types: [completed]
  jobs:
    test:
      uses: DEFRA/bee-health-journey-tests/.github/workflows/journey-tests.yml@main
  ```

## Run tests in a CDP environment

1. In the CDP Portal, go to [Test suites](https://portal.cdp-int.defra.cloud/test-suites) and select your suite.
2. Choose the environment: `dev`, `test`, or `perf-test`.
3. Optionally, choose a **profile**. See [Run a different set of tests](#run-a-different-set-of-tests).
4. Choose the runner size, then select **Run**.

The run takes a few minutes. The Portal shows whether it passed, with a link to the report.

> [!WARNING]
> A test run stops after **2 hours**, without finishing cleanly. This stops a stuck suite running forever.

Test suites in CDP use the [outbound proxy](../build/call-services-outside-cdp.md), like services. The browser in
`wdio.conf.js` already uses it, at `localhost:3128`. Request any other domains your tests call for the suite, as you
would for a service.

### Run a different set of tests

A **profile** is a value you choose when you start a run. The suite gets it in the `PROFILE` environment variable.
Use it to change what the suite does without changing its code, such as running only smoke tests. How the suite uses
it is up to you: for example, load a different configuration file, or pass it to WebdriverIO as a filter.

### Run tests on a schedule

1. On your suite's page in the Portal, select **Automations**.
2. Under **Schedule Test Run**, set the time (24-hour clock), the days, the environment, and optionally a profile and
   runner size.
3. Select **Add**.

To run in more than one environment, add one schedule for each. Deleting a schedule doesn't stop a run that has
started. You can only schedule suites your team owns. Scheduled runs appear with your other runs.

### Get Slack messages about results

1. In Slack's `defra-digital-team` workspace, open the channel's details, select **Integrations**, and add
   **CDP Bot**. Without it, messages don't arrive.
2. On your suite's page in the Portal, select **Notifications**.
3. Choose the event, `testpassed` or `testfailed`, the environments, and the channel name, without `#`.
4. Select **Add**. Add a second rule to be told about the other event.

The Portal doesn't check the channel name, so check it yourself. Only the `defra-digital-team` workspace works, not
`defra-digital`.

### Use a different test report

The suite publishes an [Allure](https://allurereport.org/) report to the Portal using `bin/publish-tests.sh`. To use
another reporter, set it up in `wdio.conf.js`, change `DIRECTORY` in `bin/publish-tests.sh` to its output folder, and
make sure the folder has an `index.html`. The CDP team can't help with custom reports.

## Test on other browsers with BrowserStack

The template has BrowserStack configuration ready:

| Run from | Configuration | Command |
| --- | --- | --- |
| The CDP Portal | `wdio.browserstack.conf.js`, which connects through the proxy | `npm run test:browserstack` |
| A GitHub workflow | `wdio.github.browserstack.conf.js` | `npm run test:github:browserstack` |

1. Get a BrowserStack **service account**. Defra issues them centrally: ask in
   [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6) who to contact. Don't use a personal
   login for automated tests: personal logins are for exploratory testing only.
2. Store its username and key:
   - **for the Portal:** on your suite's **Secrets** tab, as `BROWSERSTACK_USER` and `BROWSERSTACK_KEY`
   - **for GitHub:** as repository secrets with the same names, passed to the test step with
     `env: BROWSERSTACK_USER: ${{ secrets.BROWSERSTACK_USER }}`, and the same for the key
3. Check the variable names your configuration file reads match the names of your secrets.
4. Make the suite run the BrowserStack command. For Portal runs, change `npm test` in `entrypoint.sh` to
   `npm run test:browserstack`.
5. Set the browsers and operating systems you need under `capabilities`. See
   [BrowserStack's WebdriverIO guide](https://www.browserstack.com/docs/automate/selenium/getting-started/nodejs/webdriverio).

BrowserStack Local connects BrowserStack's browsers to services they couldn't otherwise reach, on the GitHub runner or
in CDP.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| The Portal runs old tests | The latest build hadn't finished | Wait for the **Actions** build, then run again |
| Tests in GitHub can't reach your service | GitHub can't reach CDP environments | Run the service in the suite's Docker Compose |
| Compose runs an old version of a service | Compose uses images it already has | Run `docker compose pull`. In workflows, pass the version you want |
| A service's image isn't on Docker Hub | Its repository is private or internal | Set `push-dockerhub: true` in its build |
| Tests in CDP can't reach an outside site | The domain isn't on the suite's allow list | [Request the domain](../build/call-services-outside-cdp.md#add-a-domain-to-your-allow-list) for the suite |
| The run stopped at 2 hours | The platform time limit | Split the suite, or use profiles to run parts of it |
| No Slack messages | CDP Bot isn't in the channel, or the name is wrong | Add CDP Bot, and check the channel name |
| BrowserStack fails to sign in | The variable names in the configuration don't match your secrets | Make them match |

## Related

- [Run performance tests](performance-tests.md): load testing in `perf-test`
- [Test locally](test-locally.md): run your services on your machine

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Test | 2 of 4 | [Test locally](test-locally.md) | **[Run performance tests](performance-tests.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

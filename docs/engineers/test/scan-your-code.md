<!-- cspell:ignore sonarqube -->

# 🔬 Scan your code

Find bugs, security weaknesses, and untested code on every pull request with SonarCloud, and find which services use
a risky or outdated library with Dependency Explorer.

**How to get it:**

- 🔵 **SonarCloud:** self-service, in Defra's SonarCloud organisation. Your template already has the workflow steps,
  commented out.
- 🟢 **Dependency Explorer:** automatic, for every service CDP builds.

## Choose a tool

| Question | Tool |
| --- | --- |
| Does this change add bugs, vulnerabilities, or untested code? | [SonarCloud](#set-up-sonarcloud) |
| Should this pull request be blocked on quality? | SonarCloud's [quality gate](#set-a-quality-gate) |
| Which of our services use a library with a newly announced vulnerability? | [Dependency Explorer](#find-which-services-use-a-dependency) |
| Which libraries, at which versions, does this release contain? | Dependency Explorer |

## Set up SonarCloud

> [!IMPORTANT]
> **CDP doesn't own or run SonarCloud.** Defra's SonarCloud organisation is run by its owners in
> [#sonar-support](https://defra-digital.slack.com/archives/C07UBPLNC3B), in the `defra-digital` Slack workspace.
> For access, creating a project, or anything not covered here, ask there.

### Get access and create the project

Follow Defra's guide,
[Analysing a repository with SonarQube Cloud](https://defra.github.io/software-development-standards/processes/github_access/#analysing-a-repository-with-sonarqube-cloud).
Your project joins Defra's organisation, at
[sonarcloud.io/organizations/defra/projects](https://sonarcloud.io/organizations/defra/projects).

### Choose GitHub Actions

In your SonarCloud project, open **Administration**, then **Analysis Method**. Turn off **Automatic Analysis**, and
choose **With GitHub Actions**.

> [!IMPORTANT]
> Use GitHub Actions, not Automatic Analysis, so the scan runs with your tests' coverage. The
> [Defra CI standard](https://defra.github.io/software-development-standards/standards/continuous_integration/#maintainability-and-test-coverage)
> requires coverage in SonarCloud.

Defra's organisation uses **secretless analysis**: the workflow signs in to SonarCloud with GitHub's own short-lived
identity token, so there's no `SONAR_TOKEN` secret to create or renew. SonarCloud's **With GitHub Actions** page shows
the steps.

### Turn on the workflow steps

Every CDP template has SonarCloud steps in its workflows, commented out. Uncomment them in `check-pull-request.yml` and
`publish.yml` (and `publish-hotfix.yml` if you want hotfix builds scanned), including the `permissions` block on the
pull request job. If they don't match the steps SonarCloud shows you, follow SonarCloud's.

For a Node.js service, check the filters in `sonar-project.properties` match where your code and tests are.

**Check it worked:** open a pull request. The **SonarCloud Auth** and **SonarCloud Scan** steps pass, and SonarCloud
comments on the pull request. After you merge, your project in SonarCloud shows analysis of `main`.

### Set a quality gate

A quality gate is the bar new code must meet, such as no new bugs and enough test coverage. Use Defra's default gate,
or define your own in SonarCloud. Decide whether a failed gate should block pull requests, and fail builds of `main`.

### Get feedback sooner

- Install [SonarLint](https://www.sonarsource.com/products/sonarlint/) in your editor, to see issues as you type.
- Add your project's status badges to your README. The Markdown is on your project's **Information** page.

## Find which services use a dependency

Whenever CDP builds a service, it records a **software bill of materials** (SBOM): every library in each stage of
the Docker image. Dependency Explorer, in the CDP Portal, searches them. Use it to:

- check whether your services are exposed when a library is found to be vulnerable, or is hit by a supply-chain attack
- find services using libraries that are out of date
- find libraries that aren't on Defra's tech radar

**Search for a dependency:**

1. Open [Dependency Explorer](https://portal.cdp-int.defra.cloud/dependency-explorer) in the CDP Portal.
2. Enter the library's name.
3. Filter the services it lists, for example by version, by your team, or to what's running in `prod`.

**See one service's dependencies:** select a service and version, from your search results or the explorer, to list
everything in that release. Filter the list as you need.

> [!IMPORTANT]
> **Acting on what you find is your team's job.** CDP records the dependencies and provides the search, but doesn't
> check your services, update libraries, or redeploy for you. When a vulnerability is announced in a library you use,
> update it and redeploy.

Dependency Explorer is new, and the CDP team wants feedback. Post it in
[#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6).

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| **SonarCloud Auth** fails | The job is missing `id-token: write`, or the repository has no SonarCloud project | Uncomment the `permissions` block, and check the project exists in SonarCloud |
| You can't find your repository when creating a project | You aren't in the Defra organisation, or the project creators group | Ask in #sonar-support |
| SonarCloud shows 0% coverage | Tests didn't run before the scan, or the test filters are wrong | Run `npm test` before the scan, and check `sonar.tests` and `sonar.test.inclusions` |

## Related

- [Templates](../reference/templates.md): the workflows every service starts with
- [Write journey tests](journey-tests.md): test your service as a user would

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Test | 4 of 4 | [Run performance tests](performance-tests.md) | **[Deploy your service](../release/deploy.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

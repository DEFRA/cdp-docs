<!-- cspell:ignore deploymentsuccess deploymentfailed -->

# 🚢 Deploy your service

Deploy any published version of your service to any environment from the CDP Portal, roll back by deploying an earlier
version, and patch an old release when `main` isn't ready to ship.

**How to get it:** 🟢 Self-service. Your team deploys to every environment, including production, whenever it's
ready. CDP doesn't approve releases.

## How a release works

Building and deploying are separate steps. Every merge to `main` **publishes** a new version, and you choose when to
**deploy** that version to each environment.

```mermaid
flowchart LR
    L["icon:client Build and test locally"] --> A["icon:github Merge to main"]
    A --> B["icon:github-actions Publish version"]
    B ==> E["icon:ecs-service prod"]
    B -. "when you need one" .-> C["icon:ecs-service Not production"]

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class L,A,C,E fe
    class B platform
```

The environments aren't a sequence. Each one runs the version you chose for it, so you can try a version in `test` while
`prod` stays on the last one you released. Use a non-production environment for what you can't check
[on your own machine](../test/test-locally.md). See [Environments](../../onboarding/how-cdp-works.md#environments).

Every build is stored as a Docker image in CDP. Images from public repositories are also copied to GitHub and
[Defra's Docker Hub](https://hub.docker.com/u/defradigital). Images from private or internal repositories are only
copied to GitHub, unless the build sets `push-dockerhub: true`. If CDP's image store were lost, running services
wouldn't be affected, but you couldn't deploy until images were rebuilt. A second copy makes that recovery faster.

### Version numbers

The `publish` workflow increases the minor version on every merge, for example `0.3.0` to `0.4.0`. To change another
part, include a tag in the commit message:

| In the commit message | Example |
| --- | --- |
| Nothing | `0.3.0` → `0.4.0` |
| `#patch` | `0.3.0` → `0.3.1` |
| `#major` | `0.3.0` → `1.0.0` |

Each version is also a Git tag in your repository, so you can always find the code that's running.

### Change how your service is built

Two workflows come with every service:

| Workflow | Runs when | Does |
| --- | --- | --- |
| `.github/workflows/check-pull-request.yml` | A pull request is opened or updated | Language checks, such as linting and tests. Change it as you need |
| `.github/workflows/publish.yml` | A change is merged to `main` | Builds a versioned Docker image with the CDP build action, and publishes it |

To add build steps, add them to `publish.yml`, or to your `Dockerfile`. Keep the CDP build action step: CDP changes
the build process through it.

If your Docker build needs credentials, for example to read a private NuGet or npm feed, pass them with the build
action's `build-secrets` input. They're mounted as BuildKit secrets for the build only, and aren't stored in the
image. Never use `ARG` or `ENV` for credentials, because they stay in the image's history. The
[build action's inputs](https://github.com/DEFRA/cdp-build-action/tree/main/build#inputs) show the syntax, and how to
mount a secret in your `Dockerfile`.

## Deploy a version

1. In the [CDP Portal](https://portal.cdp-int.defra.cloud/), sign in and select **Deploy Service**.
2. Choose your service, the version, and the environment.
3. Choose the deployment options:

   | Option | What it sets | How to choose |
   | --- | --- | --- |
   | Instances | How many copies of your service run | More than one, so the service survives an instance failing. Set it from performance tests |
   | CPU | vCPU for each instance | From performance tests in `perf-test` |
   | Memory | Memory for each instance | Only combinations AWS Fargate allows are offered |

4. Check the summary, then select **Deploy**.

CDP deploys your image with the environment's latest [configuration and secrets](../develop/configure-your-service.md),
and replaces your running instances in a rolling update. Each new instance must pass the
[health check](../platform-requirements.md#4-curl-and-a-shell-for-the-health-check).

**Check it worked:** your service's page in the Portal shows the new version running in that environment.

> [!TIP]
> To apply a configuration or secret change without releasing new code, deploy the version that's already running.

### Size your service

You pay for every instance's CPU and memory, so size from evidence. Run
[performance tests](../test/performance-tests.md) in `perf-test`, then deploy to `prod` with the instance count and
size that handled your expected peak. The CPU and memory combinations are set by AWS, not CDP. See
[Limits](../reference/limits.md).

## Release to production

Deploying to `prod` uses the same steps. Two things happen differently:

- **A change record is created for you.** CDP raises a ServiceNow change request for every production deployment,
  and closes it automatically. It's a record, not an approval, so it doesn't hold up your release. Follow your
  business area's change process as usual.
- **There's no out-of-hours support for releases.** If you release outside working hours, arrange cover with the CDP
  team first. See [Going live](../../onboarding/going-live.md).

The **Change Record** column on the production deployments list shows each change request's state. If it shows
**Failed**, select **Retry**. CDP has already tried three times, and retrying never creates a duplicate.

## Roll back

To undo a release, deploy the previous version. Find it in the version list, or in the "previous version" of your
deployment notification.

> [!WARNING]
> Rolling back changes your code, not your data. If the release changed data or a database schema, the previous
> version must still work with it. A restore from backup isn't a rollback.

## Deploy automatically

You can have each new version deployed automatically to `dev`, `test`, or `perf-test` as soon as it's published.
Production deployments are always manual.

1. Open your service in the Portal and select the **Automations** tab.
2. Select the environments to deploy to automatically, then **Save**.

Automatic deployments use the instance count, CPU, and memory of the last deployment to that environment. For an
environment with no previous deployment, they use the current defaults.

## Get notified

To post deployment results to a Slack channel:

1. In Slack, open the channel's details, select **Integrations**, and add **CDP Bot**.
2. In the Portal, open your service and select the **Notifications** tab.
3. Choose the event, such as `deploymentsuccess` or `deploymentfailed`, the environments, and the channel name,
   without `#`. Then select **Add**.
4. Select **Test** to check a message arrives.

Add one rule for each event. The channel must be in the `defra-digital-team.slack.com` workspace.

Each message shows the version, the previous version with a link to compare them on GitHub, who deployed it, and
whether it succeeded.

## Patch an old release

Sometimes production needs a fix, but `main` has changes that aren't ready for production. A **hotfix** builds a patch
from the version that's running, without releasing anything else.

For example, `prod` runs `0.35.0` and `main` is at `0.49.0`:

1. Create a branch from the release tag:

   ```bash
   git fetch
   git checkout -b fix-login tags/0.35.0
   ```

2. Make the fix, commit it, and push the branch. Don't open a pull request.

   ```bash
   git push origin fix-login
   ```

3. In GitHub, open your repository's **Actions** tab, select **Publish Hotfix**, then **Run workflow** on the
   `fix-login` branch. This publishes `0.35.1-fix-login.0`.
4. Deploy `0.35.1-fix-login.0` from the Portal, like any other version.
5. Make the same fix in `main`, so the next normal release includes it.

New services have the `publish-hotfix.yml` workflow already. If yours doesn't, copy it from the
[Node.js frontend template](https://github.com/DEFRA/cdp-node-frontend-template/blob/main/.github/workflows/publish-hotfix.yml)
into `.github/workflows/`, on `main` **and** on the hotfix branch.

> [!WARNING]
> After the first hotfix build, only add commits to the branch. Rebasing, amending, or force-pushing it causes a
> `422 Reference already exists` error on the next build.

Hotfixes are for emergencies. For a change you'd rather keep out of production for a while, a feature flag is often
better.

## Build from other branches

The standard `publish.yml` builds a plain release, such as `1.4.0`, from every merge to `main`. If your team also
wants deployable builds from other branches, such as `develop` or release branches in git-flow, add your own
workflow that calls the CDP build action with prerelease settings. CDP doesn't provide one: your team chooses which
branches publish and how they're named.

The Portal accepts any full [SemVer 2](https://semver.org/) version:

| Form | Looks like |
| --- | --- |
| `major.minor.patch` | `1.4.0` |
| `major.minor.patch-prerelease` | `1.5.0-develop.3` |
| `major.minor.patch+build` | `1.4.0+20261221` |
| `major.minor.patch-prerelease+build` | `1.5.0-rc.1+20261221` |

1. Create a workflow in `.github/workflows/` that runs on pushes to the branches you choose.
2. Call `DEFRA/cdp-build-action/build@main`, as `publish.yml` does, and set its `prerelease` and `prerelease-suffix`
   inputs. The [build action's prerelease guide](https://github.com/DEFRA/cdp-build-action/tree/main/build#prerelease-builds)
   has the exact inputs and examples.
3. Push to one of those branches.

**Check it worked:** the prerelease version appears in the Portal's **Deploy Service** list.

> [!WARNING]
> Prerelease builds find their previous tag in the branch's history. As with hotfixes, rebasing, amending, or
> force-pushing a branch after a prerelease tag exists causes a `422 Reference already exists` error on its next build.

## Remove a service from an environment

**Undeploy** stops every instance of your service in one environment. Your code, configuration, and other
environments aren't affected, and you can deploy again at any time.

1. Open your service in the Portal and select the **Maintenance** tab.
2. Select **Undeploy** next to the environment, then confirm.

Undeploying doesn't delete data stores, such as databases and buckets. Cleaning them up is your team's job: ask in
[#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6) if you need help. If your service has a
vanity URL or API gateway, [shutter it](put-your-service-on-the-internet.md) so users see a maintenance page.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your version isn't in the list | The `publish` workflow failed, or hasn't finished | Check your repository's **Actions** tab |
| The deployment fails | New instances don't pass the health check | See [Troubleshoot](../operate/troubleshoot.md) and your service's logs |
| The new version has old configuration | Configuration is read when instances start | Check the pull request was merged before you deployed |
| `prod` isn't offered on the **Automations** tab | Production deployments are always manual | Deploy to `prod` from **Deploy Service** |
| No Slack notification arrives | CDP Bot isn't in the channel, or the name is wrong | Add CDP Bot, check the name has no `#`, then select **Test** |
| There's no **Undeploy** option | You don't have permission | Check you're signed in, as a member of the team that owns the service |
| `Publish Hotfix` fails with `422 Reference already exists` | The hotfix branch was rebased or force-pushed | Delete the stale tag with `git push origin --delete <tag>` and `git tag -d <tag>`, then run it again |
| The **Change Record** column shows **Failed** | ServiceNow didn't respond after three attempts | Select **Retry** |

## Related

- [Your first service](../first-service.md): your first deployment, step by step
- [Configure your service](../develop/configure-your-service.md): configuration and secrets, applied on deploy
- [Going live](../../onboarding/going-live.md): what to do before the first production release

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Release | 1 of 2 | [Scan your code](../test/scan-your-code.md) | **[Put your service on the internet](put-your-service-on-the-internet.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

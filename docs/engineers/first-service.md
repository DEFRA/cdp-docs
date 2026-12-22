# 🎓 Your first service

In this tutorial you'll create a Node.js frontend on CDP, run it on your machine, release a change, deploy it to
`dev`, and find its logs. By the end, you'll have used every part of the CDP workflow you'll rely on day to day.

The examples use a service called `bee-health-frontend`. Use your own name instead.

```mermaid
flowchart LR
    A["1 Name it"] --> B["2 Create it<br/>in the Portal"]
    B --> C["3 Run it<br/>locally"]
    C --> D["4 Release<br/>a change"]
    D --> E["5 Deploy<br/>to dev"]
    E --> F["6 Check it<br/>and its logs"]
    F --> G["7 Change its<br/>config"]

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    class A,B,C,D,E,F,G fe
```

## Before you start

You need:

- a Defra device, or an AWS OpenVPN account, to reach the CDP Portal. See
  [Get VPN access](#get-vpn-access)
- your team onboarded to CDP, with you in its GitHub team in the Defra organisation
- Git, Node.js, and Docker installed on your machine

### Get VPN access

Without a Defra laptop, you need an AWS OpenVPN account to use the Portal and CDP's tools. You need a
`@defra.gov.uk` or supplier email address.

1. Post this in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6):

   ```text
   Hello CDP Support 👋
   Please can I request an AWS OpenVPN account for the following:

   - Full name:
   - Email:
   ```

2. The CDP team links your request to a Jira ticket.
3. When the ticket is done, you get an email explaining how to connect. Connect, and change the temporary
   credentials it gives you.

**Check it worked:** with the VPN connected, the [CDP Portal](https://portal.cdp-int.defra.cloud/) opens.

If you're not sure your team is onboarded, ask your delivery lead or post in
[#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6).

## 1. Choose a name

The name becomes your service's identity everywhere on CDP: its GitHub repository, its URL in every environment, its
dashboards, and its logs.

> [!CAUTION]
> **You can't rename a service later.** Choose carefully.

The rules:

- lowercase words separated by hyphens
- 32 characters at most

Describe what the service does, and optionally end with its role:

| ✅ Good | ❌ Avoid | Why |
| --- | --- | --- |
| `bee-health-frontend` | `bee-health-new` | "New" stops being true |
| `bee-health-backend` | `bee-health-v1` | Versions belong to builds, not names |
| `bee-health-api` | `bee-health-alpha` | Project phases change |
| `bee-health-journey-tests` | `bh-react-frontend` | Acronyms and framework names age badly |

## 2. Create the service in the Portal

1. Open the [CDP Portal](https://portal.cdp-int.defra.cloud/) and sign in.
2. Select **Create**, then **Microservice**.
3. Enter the name, choose the **Node.js frontend** template, and choose your team as the owner.
4. Check the summary, then select **Create**.

CDP now creates everything your service needs, which takes about 10 minutes. It creates:

- a GitHub repository in the Defra organisation, copied from the template
- build workflows in that repository
- the service's configuration, DNS, TLS certificates, and network routing
- proxy credentials and a Redis namespace
- Grafana and OpenSearch dashboards, and a set of default alerts

**Check it worked:** the Portal shows your service's page, and the repository appears at
`https://github.com/DEFRA/bee-health-frontend`.

## 3. Run it on your machine

1. Clone the repository:

   ```bash
   git clone https://github.com/DEFRA/bee-health-frontend.git
   cd bee-health-frontend
   ```

2. Follow the repository's `README.md` to install dependencies and start the service. For Node.js templates, that's:

   ```bash
   npm install
   npm run dev
   ```

**Check it worked:** the README gives the local address. Open it and you'll see the template's home page.

> [!TIP]
> The template is a working example of CDP's patterns: logging, health checks, proxy setup, and session handling are
> already wired in. Read through it before you change anything: removing something the template provides can stop your
> service running on CDP. [Platform requirements](platform-requirements.md) lists what must stay.

## 4. Release a change

Every merge to `main` builds and publishes a new version of your service.

1. Create a branch, make a small visible change (for example, the home page heading), and push it.
2. Open a pull request. The `check-pull-request` workflow runs the template's checks.
3. Merge the pull request into `main`.

The `publish` workflow now builds a Docker image, gives it a version number, and pushes it to CDP's private registry.
Each merge increases the minor version, for example `0.1.0` to `0.2.0`. To increase the major or patch version
instead, include `#major` or `#patch` in the commit message.

**Check it worked:** in your repository's **Actions** tab, the `publish` run finishes successfully. The new version
appears on your service's page in the Portal.

## 5. Deploy to `dev`

1. In the Portal, sign in and select **Deploy Service**.
2. Choose your service's image, the version you just published, and the `dev` environment.
3. Choose the number of instances, CPU, and memory. The defaults are fine for now.
4. Check the summary, then select **Deploy**.

CDP deploys your image with the latest configuration for `dev`, and replaces running instances in a rolling update.
Each new instance must pass the [health check](platform-requirements.md#4-curl-and-a-shell-for-the-health-check).

**Check it worked:** your service's page in the Portal shows the new version running in `dev`.

## 6. Check your service and its logs

1. Open your service in `dev`:

   ```text
   https://bee-health-frontend.dev.cdp-int.defra.cloud
   ```

   You'll see your changed heading. This address works only on the Defra network.

2. Open [OpenSearch for `dev`](https://logs.dev.cdp-int.defra.cloud/) and search for your service name. You'll see a
   log line for each request you just made.

3. Open [Grafana for `dev`](https://metrics.dev.cdp-int.defra.cloud/) and find your service's dashboard. CDP created
   it in step 2, along with a log dashboard in OpenSearch.

## 7. Change its configuration

Configuration isn't stored in your repository. It's in the shared
[`cdp-app-config`](https://github.com/DEFRA/cdp-app-config) repository, with a file per service and environment.

1. In `cdp-app-config`, edit `services/bee-health-frontend/dev/bee-health-frontend.env` and add a line in
   `KEY=VALUE` format.
2. Open a pull request, get it approved, and merge it.
3. In the Portal, **deploy the same version again** to `dev`.

> [!IMPORTANT]
> Configuration and secret changes only take effect when you deploy. Merging the change alone does nothing.

**Check it worked:** your service now reads the new value from its environment variables.

## What you've learned

You've used the whole CDP workflow:

| You did | You'll do it again when |
| --- | --- |
| Created a service from a template | You add a service to your system |
| Merged to `main` to publish a version | You release any change |
| Deployed a version from the Portal | You promote a change through `test`, `perf-test`, and `prod` |
| Found logs and metrics | Something goes wrong |
| Changed configuration and redeployed | Settings differ between environments |

## Next steps

- [Configure your service](build/configure-your-service.md): add secrets alongside configuration.
- [Deploy your service](release/deploy.md): turn on automatic deployment to `dev` after each merge.
- [Engineering guides](README.md#engineering-guides): everything else, organised by task.

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Your next page:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 💻 [Engineers](README.md) | [Platform requirements](platform-requirements.md) | 🏁 **[Finished: what's next](README.md#when-youve-finished)** |

🏠 [Start here](../README.md)

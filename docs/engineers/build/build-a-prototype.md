# 🎨 Build a prototype

Put a clickable GOV.UK prototype in front of users, stakeholders, and your team, without building the real service.
CDP's prototype template is the [GOV.UK Prototype Kit](https://prototype-kit.service.gov.uk/docs/) and
[GOV.UK Frontend](https://design-system.service.gov.uk/), ready to deploy.

**How to get it:** 🔵 Self-service, from the **Prototype** template in the CDP Portal.

> [!WARNING]
> **A prototype is for testing ideas, never for live use.** It isn't built to be secure, resilient, or fast, and it
> mustn't hold real users' data. When the idea works, build the service from a
> [service template](../reference/templates.md).

## How a prototype differs from a service

| | Prototype | Service |
| --- | --- | --- |
| Built on | GOV.UK Prototype Kit, with Express | CDP's Hapi templates |
| Environments | `dev`, and `ext-test` to test with people outside Defra | All five |
| Instances | 1 is enough | As many as it needs |
| Sign-in | A shared password | Defra ID or Entra ID |
| Production | ❌ Never | ✅ Yes |

## Create and deploy it

1. In the [CDP Portal](https://portal.cdp-int.defra.cloud/), sign in and select **Create**, then **Prototype**.
2. Complete the form. The status page shows progress. Wait for every resource to finish, which takes about
   10 minutes, before you deploy.
3. Clone the new GitHub repository, make your changes, and push them to `main`. GitHub Actions builds and publishes a
   new version.
4. Set a password. See [Protect it with a password](#protect-it-with-a-password). Without one, the prototype won't
   let anyone in.
5. In the Portal, open your prototype and select **Deploy**. Choose the version you published and the environment.
6. Keep the suggested size: **1** instance, **0.5 CPU**, and **1 GB** memory. Larger sizes cost your team more.
7. Check the summary, and select **Deploy**.

**Check it worked:** when the deployment finishes, open the address on your prototype's page in the Portal, and sign
in with your password.

If your prototype is slow and its [Grafana dashboard](../operate/metrics-and-alerts.md#find-your-dashboards) shows
it's using most of its CPU or memory, deploy it again with a larger size.

## Protect it with a password

The Prototype Kit asks for a password in every CDP environment.

1. In the Portal, open your prototype's **Secrets** tab.
2. Add a secret named `PASSWORD` in each environment you deploy to.
3. Deploy the prototype again. It only reads secrets when it starts.

To give different groups different passwords, use the kit's `PASSWORD_KEYS` setting. See
[Publishing on the web](https://prototype-kit.service.gov.uk/docs/publishing) in the Prototype Kit guide.

To turn the password off, set `USE_AUTH` to `false` in [cdp-app-config](configure-your-service.md#set-configuration).
Only do this if the prototype shows nothing sensitive.

> [!CAUTION]
> Your repository is public. Keep passwords in the Portal's **Secrets** tab, never in code. The `.env` file is for your
> own machine only, and `.gitignore` already excludes it.

## Configure it

| Value | On your machine | In CDP |
| --- | --- | --- |
| Secrets, such as passwords | `.env`, copied from `.env.template` | The prototype's **Secrets** tab |
| Everything else | `.env` | [cdp-app-config](configure-your-service.md#set-configuration), by pull request |

The refreshed GOV.UK brand is on by default. To use the previous brand, set `"rebrand"` to `false` in
`app/config.json`:

```json
{
  "plugins": {
    "govuk-frontend": {
      "rebrand": false
    }
  }
}
```

## Test it with people outside Defra

Prototypes in `dev` are only reachable on Defra's network. To show one to research participants or partners outside
Defra, ask in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6) for it to be made public in
`ext-test`, at `<prototype>.ext-test.cdp.defra.gov.uk`. See
[Put your service on the internet](../release/put-your-service-on-the-internet.md#in-ext-test).

## See what it's doing

From your prototype's page in the Portal:

- **Logs** shows anything it writes with `console.log` or `console.error`.
- **Metrics** shows its CPU and memory use.
- The **Deployments** page, filtered to your prototype, shows failed deployments, with links to their logs.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| Deploy has no version to choose | The GitHub build hasn't finished, or failed | Check **Actions** in your repository |
| The deployment fails | Often a syntax error, or a package missing from `package.json` | Open the failed deployment, and read its logs |
| It won't accept any password | `PASSWORD` isn't set in that environment, or you haven't redeployed | Add the secret, and deploy again |
| People outside Defra can't reach it | It's in `dev`, or not yet public in `ext-test` | Ask for it to be made public in `ext-test` |

## Related

- [Templates](../reference/templates.md): every CDP template, including the prototype
- [Configure your service](configure-your-service.md): cdp-app-config and secrets

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Build | 16 of 16 | [Use AI models](use-ai-models.md) | **[Test locally](../test/test-locally.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

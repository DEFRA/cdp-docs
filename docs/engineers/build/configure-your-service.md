# ⚙️ Configure your service

Set the values your service needs in each environment: ordinary settings in the `cdp-app-config` repository, and
passwords and keys as secrets in the CDP Portal. Both reach your service as environment variables when you deploy.

**How to get it:** 🟢 Automatic. Every service has a configuration folder and a secrets store from the day it's
created.

## Decide where each value goes

CDP keeps configuration and secrets apart because `cdp-app-config` stores values in clear text, in a repository that
**every team on CDP can see**. Secrets are stored in AWS Secrets Manager, and only your service can read them.

| | ⚙️ Configuration | 🔐 Secret |
| --- | --- | --- |
| **Use it for** | Settings that are safe to read: feature flags, URLs, timeouts, log levels | Passwords, API keys, tokens, anything sensitive |
| **Where it lives** | [`cdp-app-config`](https://github.com/DEFRA/cdp-app-config), in Git | The **Secrets** tab of your service in the CDP Portal |
| **How you change it** | Pull request, approved and merged | Directly in the Portal |
| **Who can see the value** | Every team on CDP | Only your service. The Portal never shows it, even to your team |
| **Set across all environments at once** | ✅ With `defaults.env` | ❌ Set it in each environment |

> [!CAUTION]
> **Never put a secret in `cdp-app-config`.** If you commit one by mistake, treat it as exposed: follow Defra's
> [credential exposure guidance](https://defra.github.io/software-development-standards/processes/credential_exposure/)
> and report it to the security team. Deleting it from the repository isn't enough, because it stays in the Git
> history. Full steps: [A secret has leaked](../operate/troubleshoot.md#a-secret-has-leaked).

The reverse also applies: don't store ordinary settings as secrets. Nobody can read them back, which makes them hard
to check and to debug.

## Before you start

- Your service has been created in the CDP Portal.
- You can open pull requests on [`cdp-app-config`](https://github.com/DEFRA/cdp-app-config), for configuration.
- You can sign in to the [CDP Portal](https://portal.cdp-int.defra.cloud/) as a member of the team that owns the
  service, for secrets.

## Set configuration

Each service has a folder in `cdp-app-config`, with a file for all environments and one for each environment:

```text
cdp-app-config/
└── services/
    └── bee-health-frontend/
        ├── defaults.env                   ← every environment
        ├── dev/
        │   └── bee-health-frontend.env    ← dev only
        ├── test/
        │   └── bee-health-frontend.env    ← test only
        ├── perf-test/ …
        ├── ext-test/ …
        └── prod/
            └── bee-health-frontend.env    ← prod only
```

1. Clone `cdp-app-config`, or pull the latest `main`, and create a branch:

   ```bash
   git checkout -b bee-health-frontend-config
   ```

2. Add or change values, one `KEY=VALUE` per line, in the file for where they apply:

   ```dotenv
   # services/bee-health-frontend/defaults.env
   FEATURE_NEW_JOURNEY=false
   API_TIMEOUT_MS=5000
   ```

   ```dotenv
   # services/bee-health-frontend/dev/bee-health-frontend.env
   # Try the new journey in dev only
   FEATURE_NEW_JOURNEY=true
   ```

   Lines starting with `#` are comments. With these files, `FEATURE_NEW_JOURNEY` is `true` in `dev` and `false`
   everywhere else, because an environment file overrides `defaults.env`.

3. Commit, push the branch, and open a pull request.
4. When it's approved, merge it into `main`.
5. [Redeploy your service](#apply-your-changes) in each environment you changed.

**Check it worked:** after the redeploy, your service reads the new values from its environment variables.

### Which value wins

CDP also sets values for every service, such as the MongoDB and Redis addresses, default log levels, and the port.
When your service is deployed, its environment variables are built up in five layers. **Each layer overrides the ones
before it**:

| Order | Layer | Set by | File |
| :---: | --- | --- | --- |
| 1 | Environment defaults | CDP | `environments/<env>/defaults.env` |
| 2 | Service defaults | Your team | `services/<service>/defaults.env` |
| 3 | Service environment config | Your team | `services/<service>/<env>/<service>.env` |
| 4 | Fixed platform values | CDP | `global/global_protected_fixed.env` |
| 5 | Secrets | Your team and CDP | The Portal's **Secrets** tab |

This means:

- you can override CDP's environment defaults, such as a log level, in your own files
- you can't override fixed values such as `PORT`, because they're applied after your files
- a secret overrides a configuration value with the same name, so don't reuse names across the two

## Add a secret

Secrets are set **per environment**. To use a secret in `dev`, `test`, and `prod`, add it three times.

1. In the [CDP Portal](https://portal.cdp-int.defra.cloud/services/), sign in and open your service.
2. Select the **Secrets** tab. Only members of the team that owns the service can see it.
3. Choose the environment, either with its **Edit** link or from the side bar.
4. In the form on the right, enter a name and the value, then save it.
5. [Redeploy your service](#apply-your-changes) in that environment.

**Check it worked:** the secret appears in the environment's list with a green tick, which means it's ready to use.
Its value is never shown.

### Update or remove a secret

On the environment's secrets page, select **Update** next to the secret to replace its value, or **Remove** to
delete it. Then redeploy. Until you do, your service keeps using the old value.

### Your secrets and CDP's secrets

The secrets list shows two kinds, by background colour:

| Colour | Who set it | Examples | Can you change it? |
| --- | --- | --- | --- |
| 🟩 Green | Your team | API keys for services you call | ✅ Create, update, remove |
| ⬜ Grey | CDP | Proxy details, database credentials | ❌ Read-only |

## Apply your changes

> [!IMPORTANT]
> Configuration and secrets are read **only when your service starts**. Merging a pull request or saving a secret
> changes nothing until you deploy.

To apply a change without releasing new code, **deploy the version that's already running** again:

1. In the CDP Portal, select **Deploy Service**.
2. Choose your service, its current version, and the environment you changed.
3. Keep the same instance count, CPU, and memory, then deploy.

## Rules for secrets

| Rule | Why |
| --- | --- |
| Name secrets in capitals with underscores, such as `EXTERNAL_API_KEY` | They're read as environment variables |
| Don't start names with `CDP` | It suggests a platform secret |
| Store plain text only, up to 20,000 characters | Split structured data, such as JSON, into separate secrets |
| Set the secret on each service that needs it | Secrets can't be shared between services. Each service has its own store |

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your service still uses the old value | It hasn't been redeployed since the change | [Redeploy](#apply-your-changes) the same version |
| Your value is ignored | It's a fixed CDP value, such as `PORT`, or a secret with the same name overrides it | See [Which value wins](#which-value-wins). Rename the setting, or remove the duplicate secret |
| A value works in `dev` but is missing in `test` | It's in an environment file, not `defaults.env`, or the secret was only added in `dev` | Add it to `defaults.env`, or add the secret in each environment |
| A new secret shows as pending | It's still being stored. This is usually almost instant | If it's still pending after several minutes, ask in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6) |
| You can't see the **Secrets** tab | You're not signed in, or not in the team that owns the service | Sign in to the Portal. If it's still missing, ask the owning team to add you |
| You need to see a secret's value | The Portal never shows saved values, even partly | Get the value from its source, then **Update** the secret |
| You can't edit a secret | It's a grey CDP secret | CDP manages it. If it seems wrong, ask in #cdp-support |

## Related

- [Platform requirements](../platform-requirements.md): why configuration and secrets come only from environment
  variables
- [Test locally](../test/test-locally.md): setting values on your own machine
- [Environment variables](../reference/environment-variables.md): the variables CDP sets for you

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Build | 1 of 16 | [Engineering guides](../README.md#engineering-guides) | **[Store data](store-data.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

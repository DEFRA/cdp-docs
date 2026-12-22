# 🔍 Inspect and fix data

Look at and change your service's data, queues, and files with CDP's tools. Build an admin service for routine work in
production, and get emergency access when there's no other way.

**How to get it:** 🔵 Self-service outside `prod`. 🔴 In `prod`, only with time-limited emergency access, apart from
the SQS Web UI.

🧩 **Design pattern:** [Internal users with Entra ID](../../architecture/patterns/internal-users-entra-id.md): how the
pieces fit together, and what to decide first.

## Choose a tool

All the tools start from the **Terminal** tab on your service's page in the CDP Portal, for services your team owns.
Choose the environment on the left, then the tool. Each one opens in a new browser tab, runs in the same environment
as your service, and has the same permissions and network access as your service.

| Tool | Use it to | Available for |
| --- | --- | --- |
| **CDP Terminal** | Run `mongosh`, `redis-cli`, `psql`, `aws`, `curl`, and `jq` | Every service |
| **Mongo Web UI** ([DBGate](https://docs.dbgate.io/dbgate/index.html)) | Browse and edit your MongoDB database in the browser | Services with MongoDB |
| **Redis Web UI** (DBGate) | Browse your Redis keys | Frontends |
| **Postgres Web UI** ([pgweb](https://github.com/sosedoff/pgweb)) | Query your PostgreSQL database. It connects as your service's user, so it can't change the schema | Services with PostgreSQL |
| **SQS Web UI** | See, redrive, or purge your dead-letter queues | Services with SQS queues |

| | Outside `prod` | In `prod` |
| --- | --- | --- |
| SQS Web UI | ✅ | ✅ Without message contents |
| Every other tool | ✅ | Only with [emergency access](#get-emergency-access-to-production) |

Sessions belong to the person who started them, and end after a few hours without use.

> [!CAUTION]
> These tools can change and delete your data. If you lose data with them, recovering it is your team's job: the CDP
> team doesn't restore data outside `prod`.

## Use CDP Terminal

CDP Terminal runs commands with your service's permissions and network access: `mongosh`, `redis-cli`, `psql`, `aws`,
`curl`, and more. See [Use CDP Terminal](use-cdp-terminal.md) for what it can do, the commands, and its limits.

## Build an admin service for routine work

In `prod`, you can't use these tools for routine work, such as fixing records, exporting data, importing data, turning
features on, or running a batch job. Build that into your service. Check with your data owner or security contact that
they approve of the access first.

| Need | Do this |
| --- | --- |
| Turn a feature on or off | Use [configuration](../develop/configure-your-service.md) |
| Create indexes, or run one-off setup | Do it when your service starts, safely, so it can run more than once |
| Anything else: fix data, import, export, manage users, run jobs | Build a separate **admin service** |

An admin service is an ordinary CDP frontend, usually from the Node.js frontend template, with no vanity URL, so only
people on Defra's network can reach it. It calls API endpoints on the services it manages, which do the actual work.
One small instance is enough. It needs:

- **user sign-in**: [Entra ID](../develop/sign-in-users.md#sign-in-defra-staff-with-entra-id), or HTTP basic auth
  with [`@hapi/basic`](https://www.npmjs.com/package/@hapi/basic) and credentials stored as
  [secrets](../develop/configure-your-service.md#add-a-secret)
- **a check on every call it makes**: the services it calls must check it's allowed. See
  [Check who's calling your backend](../develop/call-other-cdp-services.md#check-whos-calling-your-backend)
- **a record of who did what**: [logs](logs.md), without personal data, and [audit events](audit-events.md)

> [!WARNING]
> Don't add password-protected admin pages to your public service. Broken access control is the top risk on the
> [OWASP Top 10](https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control).

## Get emergency access to production

**Break-glass** access lets you use CDP Terminal and the other tools in `prod`, for 2 hours, to deal with a live
incident. It's for emergencies only, and it's audited and reviewed by Defra.

It's appropriate only when **all** of these are true:

- an incident is affecting, or about to affect, a live service
- it can't wait for a normal fix and deployment
- there's no other way to diagnose or fix it: no admin service, configuration change, or standard process

It's **never** for getting data out, fixing a record, a missing admin feature, feature flags, batch jobs, imports,
checking something, or because it's quicker. Use logs, metrics, dashboards, and an admin service for those. If your
team keeps needing production access for the same task, build it into your service.

You need **SC clearance** to access production data.

1. Ask the CDP team. During a live incident, ask the CDP people you're working with. Otherwise, ask in
   [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6). Give a clear reason, such as
   "Investigating incident INC0012345: messages failing to process".
2. A CDP team member grants access to you, for your team's production resources, for up to 2 hours.
3. Do only what you asked to do, and nothing that could affect the service's availability or data.
4. If you finish early, tell the CDP team, so they can end your access. For more time, ask again.
5. Afterwards, post a summary of what you did where you made the request.

Who asked, who approved, why, and when are all recorded, along with everything you do. Misuse can lead to loss of
access, disciplinary action, or legal action.

## Get data back after a loss

CDP backs up MongoDB and PostgreSQL. Redis isn't backed up, and S3 objects can only be recovered if the bucket has
versioning.

| Store | What the CDP team can restore |
| --- | --- |
| MongoDB | One collection, from the last hourly backup in the past 30 days, into a new collection beside it, such as `hives_restored`. You lose up to an hour of writes. See [Use MongoDB](../develop/use-mongodb.md#backups-and-restores) |
| PostgreSQL | The database at any point in the last 30 days, or a daily snapshot from the last 90 days. See [Use PostgreSQL](../develop/use-postgresql.md#backups) |

Restores are for **real data loss in production** only. They aren't a way to roll back a release, copy production data
to another environment, or recover data in `dev` or `test`: rebuild that from seed scripts or by replaying your
inputs.

To ask for a restore, post in #cdp-support, or use the incident route during an incident. Give the environment,
service, collection or table, and as exact a time of the loss as you can. Restores are done by hand, with no fixed
timescale.

After a restore, your team decides which data is correct, and copies it back. In `prod`, you'll need break-glass
access for that. Restoring data doesn't replay messages or fix data other services have already used, so plan how to
reprocess them. Then tell the CDP team, so they can remove the restored copy.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| No **Terminal** tab, or no tools | Your team doesn't own the service, or it isn't deployed in that environment | Ask the owning team, or deploy first |
| A tool isn't offered | Your service doesn't have that kind of store or queue | Only matching tools are shown |
| Tools aren't available in `prod` | `prod` needs break-glass access | Use the SQS Web UI, or request emergency access for an incident |
| `KEYS` fails in `redis-cli` | It's not allowed | Use `redis-cli --scan --pattern '<service>:*'` |
| Your code isn't in the terminal | The terminal is a separate container | Use your repository |
| A download returns `403` | The file's extension is blocked | Zip or rename the file |
| You can't change the schema in the Postgres Web UI | It connects as your service's user | Use [Liquibase migrations](../develop/use-postgresql.md) |
| You can't install a tool | The terminal isn't privileged | Ask the CDP team to add it |

## Related

- [Record audit events](audit-events.md): record what users of your admin service did
- [Store data](../develop/store-data.md): what each data store keeps, and how it's backed up
- [Database red lines](../reference/database-red-lines.md): what you can't do with a database, and what to do instead

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Operate | 6 of 7 | [Use CDP Terminal](use-cdp-terminal.md) | **[Record audit events](audit-events.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

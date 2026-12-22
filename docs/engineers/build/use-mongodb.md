# 🍃 Use MongoDB

Every backend created from a MongoDB-enabled template has its own MongoDB database, connected and ready to use. This
page shows how your service uses it, how to run it locally, and what happens to it in operation.

**How to get it:** 🟢 Automatic, with the **Node.js backend** or **.NET backend** template. The **Node.js backend
(minimal)** template has no database. Frontends can't use MongoDB; they call a backend instead.

🧩 **Design pattern:** [Frontend, backend, and database](../../architects/patterns/frontend-backend-mongo.md): how the
pieces fit together, and what to decide first.

## What you get

| | Detail |
| --- | --- |
| Database | One database, named after your service, created in every environment |
| Cluster | CDP's shared MongoDB cluster: three nodes, managed and patched by CDP |
| Version | MongoDB 7 (Percona Server for MongoDB), with the 7.0 feature set turned on |
| Sign-in | AWS IAM. There's no password to manage |
| Connection | CDP sets `MONGO_URI` in your service's environment |
| Dashboards | Grafana dashboards for your database, collections, and indexes |

You can't create more databases, and no other service can reach yours.

## Use the database in your code

The Node.js backend template connects on startup, in `src/plugins/mongodb.js`, and makes the database available on
every request as `request.db`:

```javascript
// In a route handler
const animals = await request.db
  .collection('animals')
  .find({ species: 'bee' })
  .toArray()
```

The connection reads two settings from `src/config.js`:

| Setting | Environment variable | In CDP environments | Locally |
| --- | --- | --- | --- |
| `mongo.mongoUrl` | `MONGO_URI` | Set by CDP | `mongodb://127.0.0.1:27017/` |
| `mongo.databaseName` | `MONGO_DATABASE` | Your service name | The template's name. Change it to yours |

You don't need to set `MONGO_URI` yourself. It's part of the configuration CDP adds for every backend. See
[Which value wins](configure-your-service.md#which-value-wins).

### Create indexes

The plugin creates indexes when your service starts, in `createIndexes()`. Replace the template's example with the
indexes your queries need:

```javascript
async function createIndexes(db) {
  await db.collection('mongo-locks').createIndex({ id: 1 })
  await db.collection('animals').createIndex({ species: 1 })
}
```

Keep the `mongo-locks` index: the template uses that collection for locking.

### Lock work across instances

Your service runs as several instances, so a scheduled job runs on all of them unless you lock it. The template
provides a lock manager on `request.locker` and `server.locker`, backed by the `mongo-locks` collection. See
[Run scheduled jobs](run-scheduled-jobs.md).

## Run it locally

The template's `compose.yml` runs MongoDB in Docker on port `27017`, which matches the local default for
`MONGO_URI`:

```bash
docker compose up mongodb
```

Then start your service as normal. Scripts in `compose/mongo/` run when the container is first created, so you can
use them to load test data.

## Look at data in an environment

In non-production environments, open **CDP Terminal** from the **Terminal** tab of your service in the CDP Portal,
then run:

```bash
mongosh
```

It signs you in to your service's database automatically, with your service's permissions. To export data, use
`mongodump --uri=${MONGO_URI} --gzip --archive=backup.archive`, then download the file from the **Files** tab.

> [!CAUTION]
> Terminal acts with your service's full permissions, and every session is recorded. If you delete or change data,
> recovering it is your team's job.

CDP Terminal isn't available in production. See [Inspect and fix data](../operate/inspect-data.md).

## What CDP does to your database

### Recycling

To keep the cluster patched, CDP replaces its nodes at least every 90 days, one at a time, and announces it in
[#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6). The MongoDB driver handles node changes
and elections as normal events, so services using the template's connection need no changes.

### Backups and restores

| Backup | How often | Kept for |
| --- | --- | --- |
| Logical, per collection | Hourly | 30 days |
| Physical snapshot of the whole cluster | Hourly | 24 hours |
| Physical snapshot, copied off-site | Daily | 90 days |

If data is lost in production, the CDP team can restore a single collection from the last hourly backup into a new
collection beside the original. For example, `animals` is restored as `animals_restored`. You can lose up to an
hour of writes.

Your team then decides which documents are correct and copies them back. Only your team knows what the right end
state is. Whole-cluster restores affect every service on the cluster, so they're used only when the cluster itself
fails.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your service can't connect locally | MongoDB isn't running | `docker compose up mongodb` |
| Data goes to a database with the template's name | `MONGO_DATABASE` still has the template's default | Change the default in `src/config.js` to your service name |
| A frontend can't connect to MongoDB | Frontends have no MongoDB access | Read and write data through a backend's API |
| `mongosh` isn't available in Terminal | You opened Terminal on a frontend, which has `redis-cli` instead | Open Terminal on the backend |
| You need another database | Each service has exactly one | Use collections. If the data belongs to a separate service, create one |
| Scheduled work runs several times | Each instance runs it | Use the lock manager. See [Run scheduled jobs](run-scheduled-jobs.md) |

## Related

- [Store data](store-data.md): choosing between MongoDB and the other stores
- [Database red lines](../reference/database-red-lines.md): what you can't do with a database, and what to do instead
- [Inspect and fix data](../operate/inspect-data.md): Terminal, admin tools, and production access

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Build | 3 of 16 | [Store data](store-data.md) | **[Use PostgreSQL](use-postgresql.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

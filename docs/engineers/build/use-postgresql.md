<!-- cspell:ignore isready -->

# 🐘 Use PostgreSQL

Request a PostgreSQL database for a backend, connect to it without a password, and change its schema with Liquibase
migrations that you apply from the CDP Portal.

**How to get it:** 🔴 Approval needed. PostgreSQL is a restricted capability, approved case by case. If your data
fits MongoDB, use [MongoDB](use-mongodb.md) instead: it's ready with every backend and needs no approval.

🧩 **Design pattern:** [Relational database](../../architects/patterns/relational-database.md): how the pieces fit
together, and what to decide first.

## When PostgreSQL is a poor fit

CDP's PostgreSQL is Amazon Aurora Serverless v2, which scales its compute up and down with demand. That suits
variable or spiky traffic, and services that need joins, constraints, transactions, or extensions such as PostGIS.
The same scaling makes it a poor fit for:

| Workload | Why | Instead |
| --- | --- | --- |
| Latency-sensitive services with bursty traffic | The first query after an idle period can take 2 to 9 seconds | [Keep connections warm](#keep-connections-warm), or use MongoDB |
| Steady, high, round-the-clock load | Per-second billing can cost more than a fixed-size database, which CDP doesn't offer | Weigh the cost with the CDP team before you request it |
| Bursts above the maximum capacity | Capacity stops at the cluster's maximum, so queries queue | Agree the right maximum with the CDP team |
| Analytics, reporting, or data warehousing | Large scans compete with your service's own queries | A purpose-built analytics store |
| Very high write volumes | There's a single writer; writes don't scale out | Design for one writer, or use another store |
| Key-value, cache, or document-shaped data | A relational database is heavier than needed | MongoDB, or Redis for sessions |

## Request a database

1. Post in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6) to start a discussion about
   your requirements and design.
2. Meet the CDP team to go through them. The CDP service owner approves each request.
3. When it's approved, post this in #cdp-support:

   ```text
   Hello CDP Support 👋
   Please can I request a PostgreSQL database cluster with the following details:

   - backend_service_name: <the backend that will connect to the database>
   - service_code: <your service code, if CDP doesn't already have it>
   ```

   Your service code is on your team's page in the [CDP Portal](https://portal.cdp-int.defra.cloud/teams).

The database is created in every environment.

## What you get

| | Default |
| --- | --- |
| Engine | Aurora PostgreSQL Serverless v2, compatible with PostgreSQL 16.6 |
| Instances | One writer and one reader |
| Capacity | 0.5 to 4 Aurora Capacity Units (ACUs). One ACU is about 2 vCPUs and 4 GB of memory |
| Schema | `public`, with permissions already granted. Don't create another schema |
| Port | `5432` |
| Owner | Your backend only. No other service can read it |

The minimum of 0.5 ACU keeps the database always running at the lowest cost. CDP can also set it to scale to zero,
which stops compute charges when idle, but the first query after a pause then takes 30 seconds or more.

<!-- -->

> [!NOTE]
> Storage grows and shrinks with your data, and you pay only for what you use. If I/O is more than about a quarter of
> your database cost, ask about Aurora I/O-Optimized storage. You can switch storage type once every 30 days.

### Names and users

Database names use underscores, because PostgreSQL doesn't allow hyphens. Hostnames use hyphens, because TLS
certificates don't allow underscores.

| | For a service called `bee-health-api` |
| --- | --- |
| Database | `bee_health_api` |
| Application user (DML) | `bee_health_api`: `SELECT`, `INSERT`, `UPDATE`, `DELETE` |
| Migration user (DDL) | `bee_health_api_ddl`: `CREATE`, `ALTER`, `DROP`, `TRUNCATE` |
| Hostname | Given to you when the database is created. It starts with `bee-health-api` |

Your running service uses the application user. It can change data, but not the schema. Schema changes run as the
migration user, through [Liquibase](#change-the-schema).

### Extensions

These are installed: `postgis`, `postgis_topology`, `postgis_tiger_geocoder`, `vector`, `uuid-ossp`, `pg_trgm`,
`pgcrypto`, `fuzzystrmatch`, and `pgaudit`.

To ask for another, check it's in the 16.6 column of
[AWS's supported extensions](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraPostgreSQLReleaseNotes/AuroraPostgreSQL.Extensions.html#AuroraPostgreSQL.Extensions.16),
then request it in #cdp-support. Each request is reviewed for compatibility and security.

## Connect from your service

There's no password. Your service asks AWS for a short-lived sign-in token, which lasts 15 minutes, and connects over
TLS. So your connection code must:

- generate a token using the service's own AWS credentials
- generate a new token before the old one expires
- use TLS, with the AWS database certificates that CDP already provides

The example below is a Hapi plugin for the Node.js backend template. A complete working service is in
[`cdp-example-node-postgres-be`](https://github.com/DEFRA/cdp-example-node-postgres-be).

1. Install the driver and AWS libraries:

   ```bash
   npm install pg pg-pool @aws-sdk/rds-signer @aws-sdk/credential-providers
   ```

2. Add the connection settings to `src/config.js`:

   ```javascript
   postgres: {
     host: { format: String, default: 'localhost', env: 'DB_HOST' },
     port: { format: Number, default: 5432, env: 'DB_PORT' },
     database: { format: String, default: 'postgres', env: 'DB_DATABASE' },
     user: { format: String, default: 'postgres', env: 'DB_USER' },
     iamAuthentication: { format: Boolean, default: isProduction, env: 'DB_IAM_AUTHENTICATION' },
     localPassword: { format: String, default: '', env: 'DB_LOCAL_PASSWORD' }
   },
   ```

3. Add the plugin, as `src/plugins/postgres.js`:

   ```javascript
   import Pool from 'pg-pool'
   import { Signer } from '@aws-sdk/rds-signer'
   import { fromNodeProviderChain } from '@aws-sdk/credential-providers'

   function createPasswordProvider(options) {
     if (!options.iamAuthentication) {
       return () => options.localPassword // local development
     }
     return async () =>
       new Signer({
         region: options.region, // required: a missing region gives a malformed token
         hostname: options.host,
         port: options.port,
         username: options.user,
         credentials: fromNodeProviderChain() // the service's own AWS credentials
       }).getAuthToken()
   }

   export const postgres = {
     plugin: {
       name: 'postgres',
       register(server, options) {
         const pool = new Pool({
           host: options.host,
           port: options.port,
           user: options.user,
           database: options.database,
           password: createPasswordProvider(options), // called for each new connection
           maxLifetimeSeconds: 60 * 10, // replace connections before the 15-minute token expires
           ...(server.secureContext && {
             ssl: { rejectUnauthorized: false, secureContext: server.secureContext } // TLS
           })
         })
         server.decorate('server', 'pg', pool)
         server.decorate('request', 'pg', pool)
       }
     }
   }
   ```

4. Register it in `createServer()`, **after** the template's `secureContext` plugin, so the certificates are loaded
   first:

   ```javascript
   await server.register({
     plugin: postgres.plugin,
     options: { ...config.get('postgres'), region: config.get('awsRegion') }
   })
   ```

5. In [`cdp-app-config`](configure-your-service.md#set-configuration), set `DB_HOST`, `DB_USER`, and `DB_DATABASE`
   for each environment, using the details the CDP team gives you.

You can now query with `request.pg.query(...)`.

**Check it worked:** deploy to `dev`. Your service starts, and its logs show no connection errors.

### Run it locally

Run PostgreSQL in Docker, then set `DB_IAM_AUTHENTICATION=false` and `DB_LOCAL_PASSWORD` to the local password. Your
service then connects with a password instead of AWS.

## Change the schema

Schema changes are Liquibase changesets that live in your service's repository. You **publish** them with GitHub
Actions, then **apply** them to each environment from the CDP Portal.

```mermaid
flowchart LR
    A["✍️ Write changesets<br/>in ./changelog"] --> B["📦 Publish<br/>GitHub Action"]
    B --> C["▶️ Apply<br/>CDP Portal"]
    C --> D[("🐘 Your database,<br/>one environment<br/>at a time")]

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    class A,B,C fe
    class D data
```

### Write changesets

Put your changelog in the repository, using these rules:

- XML format, in a `changelog` folder at the root
- the main file is called `db.changelog.xml`

```text
bee-health-api/
└── changelog/
    ├── db.changelog.xml
    ├── db.changelog-1.0.xml
    └── db.changelog-1.1.xml
```

Testing changesets is your team's responsibility. You can [check them on every pull request](#test-migrations-on-pull-requests).

### Publish changesets

Add a step to the end of `.github/workflows/publish.yml`, after **Build and Publish**:

```yaml
      - name: Publish Database Schema
        uses: DEFRA/cdp-build-action/publish-db-migrations@main
        with:
          path: ./changelog
          github-token: ${{ secrets.GITHUB_TOKEN }}
```

Each merge to `main` then publishes your changesets with the same version number as the service build:

- If the changesets haven't changed, nothing new is published.
- A published version can't be changed or overwritten.

#### Publish changesets on demand

To publish schema changes separately from your service, with their own version numbers, add a second workflow,
`.github/workflows/publish-db-schema.yml`:

```yaml
name: Publish DB Schema

on:
  workflow_dispatch:
    inputs:
      version:
        description: 'Changeset version'
        required: false
        default: ''
        type: string

permissions:
  id-token: write
  contents: read

env:
  AWS_REGION: eu-west-2
  AWS_ACCOUNT_ID: "094954420758"

jobs:
  build:
    name: CDP-build-workflow
    runs-on: ubuntu-latest
    steps:
      - name: Check out code
        uses: actions/checkout@v4

      - name: Publish Database Schema
        uses: DEFRA/cdp-build-action/publish-db-migrations@main
        with:
          path: ./changelog
          force: "true"
          version: ${{ inputs.version }}
          github-token: ${{ secrets.GITHUB_TOKEN }}
```

Run it from your repository's **Actions** tab:

- Leave **version** empty to use the latest version tag, or enter one to choose your own.
- `force: "true"` publishes even if nothing seems to have changed. You need this the first time you add the workflow
  to an existing service.
- `path` must point to the folder that holds your changesets.

The [`publish-db-migrations` action](https://github.com/DEFRA/cdp-build-action/tree/main/publish-db-migrations)
documents every option.

### Apply changesets

1. In the CDP Portal, open your service. Published versions appear under **Database Changelogs**.
2. Select **Apply**, then choose the changelog version and the environment. The form shows the last version applied
   in each environment.
3. Confirm. A progress page shows the result, with links to the logs.

To find a migration's logs later:

1. In OpenSearch for that environment, open **Discover** and choose the `cdp-codebuild*` index pattern.
2. Set the time range, and filter on `service` set to your service's name. Your database has the same name.
3. Add a filter on `version` to see one changeset version. Add `build.id` to see a single run.

Applying a changeset is separate from deploying your service, so plan the order. The version of your service that's
running when you apply a change must work with the new schema.

### Run different changes in different environments

CDP sets the Liquibase context to the environment name, so you can limit a changeset to some environments, for
example to load test data in `dev` only:

```xml
<changeSet id="seed-test-bees" author="bee-health-team" context="dev">
  <insert tableName="bees">
    <column name="id" value="999"/>
  </insert>
</changeSet>

<changeSet id="add-debug-column" author="bee-health-team" context="!prod">
  <addColumn tableName="bees">
    <column name="debug_info" type="varchar(255)"/>
  </addColumn>
</changeSet>
```

A changeset with no context runs everywhere.

### Test migrations on pull requests

Catch a broken changeset before it's merged by applying it to an empty PostgreSQL database on every pull request.
Add `.github/workflows/check-schema.yml`:

```yaml
name: Check Liquibase Schema

on:
  pull_request:

env:
  LIQUIBASE_VERSION: 5.0.1
  POSTGRES_USER: liquibase
  POSTGRES_PASSWORD: liquibase   # a throwaway database inside the workflow, not a real secret
  POSTGRES_DB: liquibase
  LIQUIBASE_CHANGELOG_PATH: db.changelog.xml

jobs:
  liquibase-update:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_USER: ${{ env.POSTGRES_USER }}
          POSTGRES_PASSWORD: ${{ env.POSTGRES_PASSWORD }}
          POSTGRES_DB: ${{ env.POSTGRES_DB }}
        ports:
          - 5432:5432
        options: >-
          --health-cmd="pg_isready -U liquibase"
          --health-interval=10s
          --health-timeout=5s
          --health-retries=5

    steps:
      - name: Check out repository
        uses: actions/checkout@v5

      - name: Install Liquibase
        run: |
          mkdir -p ./liquibase
          curl -sL "https://github.com/liquibase/liquibase/releases/download/v${LIQUIBASE_VERSION}/liquibase-${LIQUIBASE_VERSION}.tar.gz" | tar xz -C ./liquibase
          ./liquibase/liquibase lpm add postgresql --global

      - name: Validate Liquibase changelog
        run: |
          ./liquibase/liquibase --searchPath=./changelog --changeLogFile=${LIQUIBASE_CHANGELOG_PATH} \
            --url=jdbc:postgresql://localhost:5432/${POSTGRES_DB} \
            --username=${POSTGRES_USER} --password=${POSTGRES_PASSWORD} validate

      - name: Run Liquibase update
        run: |
          ./liquibase/liquibase --searchPath=./changelog --changeLogFile=${LIQUIBASE_CHANGELOG_PATH} \
            --url=jdbc:postgresql://localhost:5432/${POSTGRES_DB} \
            --username=${POSTGRES_USER} --password=${POSTGRES_PASSWORD} update
```

`validate` checks the changelog is well formed. `update` applies every changeset in order, so it fails if one
conflicts with an earlier one. Set `LIQUIBASE_CHANGELOG_PATH` to your root changelog file, inside `./changelog`.

**Check it worked:** open a pull request. The **Check Liquibase Schema** check runs and passes.

## Work with the database directly

In non-production environments, open [CDP Terminal](../operate/use-cdp-terminal.md) from your service's **Terminal** tab. It has a `psql` that
handles sign-in, host, and TLS for you:

```bash
psql                      # as the application user
psql -U ${SERVICE}_ddl    # as the migration user
```

The migration user can change the schema, but make schema changes through [Liquibase](#change-the-schema) so every
environment gets the same changes.

### Import existing data

For a dump under 1 GB, use Terminal:

1. Export the existing database with `pg_dump`. Compress it if that helps.
2. Open Terminal on your service and select the **Files** tab.
3. Upload the dump, and wait until it appears in the list. There's no progress bar.
4. In the **Terminal** tab, decompress it if needed, then load it:

   ```bash
   psql -U ${SERVICE}_ddl -f backup.sql             # plain SQL dump
   pg_restore -U ${SERVICE}_ddl -v backup.dump      # binary dump (pg_dump -Fc)
   ```

Terminal has 20 GB of temporary storage, so you can split a larger dump into uploads of 1 GB or less. For a larger
migration, ask in #cdp-support.

## Keep connections warm

The database keeps compute running, but idle connections can still go cold. The first query after a quiet period
can then take 2 to 9 seconds. If that's too slow for your service:

- **Use a connection pool**, as the plugin above does, with a few connections kept open. Opening a connection is
  slow, because it starts a database process and checks the IAM token.
- **Set the pool's idle timeout under 15 minutes**, the life of a token.
- **Send a heartbeat query**, such as `SELECT 1;`, every 1 to 5 minutes, depending on how long your quiet periods
  are.

## Monitor it

| What | Where |
| --- | --- |
| Metrics | A Grafana dashboard, created with the database, in your service's folder |
| Database logs | OpenSearch, index `cdp-rds-postgresql*`, filtered by `rds_aurora_cluster` = your database name |
| Migration logs | OpenSearch, index `cdp-codebuild*`, filtered by `service` and `version` |
| Query analysis | **PostgreSQL Database Insights** and **PostgreSQL PI Load Analysis** dashboards, on request |
| Audit logs | On request. The CDP team retrieves them for you |

Database logs include failed sign-ins, fatal errors, deadlocks, and failed queries.

> [!TIP]
> Enhanced monitoring and advanced Performance Insights cost extra. Ask for them in #cdp-support while you investigate
> a problem, then have them turned off.

## Backups

The database has continuous backups, so the CDP team can restore it to any point in the last 30 days. Daily
snapshots are kept for 90 days and copied off-site. Restores are carried out by the CDP team.

> [!WARNING]
> A point-in-time restore replays transactions, and can take a long time. Don't plan to use it to undo a bad release
> or migration: write a new changeset that fixes the data instead.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| `pg_hba.conf rejects connection ... no encryption` | The connection isn't using TLS | Register the plugin after `secureContext`, and pass `ssl` to the pool |
| `PAM authentication failed for user` | The sign-in token is malformed, usually because `region` is missing | Pass `region` to the `Signer` |
| The first request after a quiet period is slow | Cold connections | [Keep connections warm](#keep-connections-warm) |
| Your service gets `permission denied` when it changes a table's structure | The application user can't change the schema | Make the change in a Liquibase changeset |
| Your changeset version doesn't appear in the Portal | The changesets didn't change, so nothing was published | Change a changeset, or publish with the on-demand workflow and `force: "true"` |

## Related

- [Store data](store-data.md): choosing between PostgreSQL and the other stores
- [Database red lines](../reference/database-red-lines.md): what you can't do with a database, and what to do instead
- [Building blocks](../../architects/building-blocks.md#data): approval and lead times

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Build | 4 of 16 | [Use MongoDB](use-mongodb.md) | **[Use Redis](use-redis.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

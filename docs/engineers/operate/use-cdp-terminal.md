<!-- cspell:ignore mongoexport mongodump mongoshrc NOPERM -->

# ⌨️ Use CDP Terminal

Run commands in a browser with exactly your service's permissions and network access: query its database, look in
its buckets and queues, test its outbound calls, and move files in and out. Nobody has to give you credentials,
because the terminal acts as your service.

**How to get it:** 🔵 Self-service outside `prod`, for services your team owns. 🔴 In `prod`, only with time-limited
[emergency access](inspect-data.md#get-emergency-access-to-production).

## What CDP Terminal is

CDP Terminal is a separate container that CDP starts beside your service, with the same IAM role and the same proxy
rules. It's **not** a shell inside your running service, so your code and configuration aren't there. Anything your
service can reach, the terminal can reach; anything your service can't, the terminal can't either.

Your service type decides which data stores you can open:

| Your service | Data stores the terminal can open |
| --- | --- |
| Frontend | Redis |
| Backend | MongoDB, and PostgreSQL if your service has it |

Every session is recorded: each keystroke and everything on screen. The CDP team can replay a session, and can share
it with Defra's security and compliance teams.

> [!CAUTION]
> The terminal can change and delete your data. If you lose data with it, recovering it is your team's job: the CDP
> team doesn't restore data outside `prod`.

### Tools

| Tool | Use it to |
| --- | --- |
| `mongosh`, `mongodump`, `mongoexport` | Query, back up, and export your MongoDB database |
| `redis-cli` | Read your Redis keys |
| `psql` | Query and change your PostgreSQL database |
| `aws` | Work with your buckets, queues, secrets, and other AWS resources. It's a CDP version that supports only the AWS services CDP uses |
| `curl`, `nc` | Call APIs, and test your proxy allow list |
| `jq` | Read JSON output |
| `tar`, `gzip`, `zip` | Pack and unpack files |

To ask for another tool, post in #cdp-support. You can't install packages yourself.

### Environment variables

| Variable | Value |
| --- | --- |
| `$SERVICE` | Your service's name |
| `$ENVIRONMENT` | The environment the terminal runs in |
| `$MONGO_URI` | The full connection string for your MongoDB database |
| `$MONGO_CLUSTER_HOSTS` | The MongoDB cluster's nodes, separated by commas |
| `$CDP_HTTP_PROXY` | The outbound proxy's URL, with credentials |

Your service's secrets aren't loaded as variables. [Read them](#read-your-secrets) when you need them.

## Start a session

1. Open your service's page in the CDP Portal, and select the **Terminal** tab.
1. Choose the environment on the left. Only environments your service is deployed to are listed.
1. Select **CDP Terminal**. It opens in a new browser tab and takes about a minute to start.

**Check it worked:** the prompt shows `dev@terminal-<your-service>`, and `echo $SERVICE $ENVIRONMENT` prints your
service and environment.

A session ends after 2 hours, or when you close its browser tab. A closed session can't be reopened: start a new one.

## Work with MongoDB

On a backend, run `mongosh`. It signs you in to your service's database for you.

```javascript
show collections                                            // list the collections
db.hives.find()                                             // show the records in "hives"
db.getCollection('hive-inspections').find()                 // the same, for a name with a hyphen
db.hives.find({ apiary: 'AP-1042' })                        // find matching records
db.hives.updateOne({ id: 'H-77' }, { $set: { status: 'inactive' } })  // change one field in one record
```

To take a copy of data out, write a file and then [download it](#move-files-in-and-out):

| To | Run |
| --- | --- |
| Back up the whole database to one file | `mongodump --uri=${MONGO_URI} --gzip --archive=backup.archive` |
| Export chosen fields of a collection to CSV | `mongoexport --uri=${MONGO_URI} --collection=hives --type=csv --fields=id,apiary,updated --out=hives.csv` |

For anything you do more than once, or anything in `prod`, build it into an
[admin service](inspect-data.md#build-an-admin-service-for-routine-work) instead.

## Work with Redis

On a frontend, run `redis-cli`. It connects to your service's Redis with your service's credentials.

`KEYS` isn't allowed, because it's in Redis's group of slow commands. List your keys with a scan instead:

```bash
redis-cli --scan --pattern "${SERVICE}:*"
```

## Work with PostgreSQL

On a backend with PostgreSQL, `psql` connects to your database and handles the sign-in token, host, and TLS for you.

| To | Run |
| --- | --- |
| Read and change data, as your service does | `psql` |
| Change the schema | `psql -U ${SERVICE}_ddl` |

To load an existing database, see [Import existing data](../build/use-postgresql.md#import-existing-data).

## Look in your buckets and queues

The AWS CLI uses your service's role, so you can see what your service can see, and nothing more.

| To | Run |
| --- | --- |
| List a bucket | `aws s3 ls s3://<bucket>` |
| Copy an object to the terminal | `aws s3 cp s3://<bucket>/<key> .` |
| Move failed messages back to their queue | See [Handle failed messages](../build/send-and-receive-messages.md#handle-failed-messages) |

You can't create or delete queues from the terminal, because your service can't.

## Test calls your service makes

The terminal uses your service's proxy allow list, so a call that works here works from your service.

| To | Run |
| --- | --- |
| Call a site outside CDP | `curl -v https://login.microsoftonline.com` |
| Check a host and port through the proxy, such as SFTP | `nc -x 127.0.0.1:3128 -X connect -vz sftp.example.com 22` |
| Call another CDP service | `curl https://<other-service>.${ENVIRONMENT}.cdp-int.defra.cloud/health` |

If the proxy blocks a call, `curl` gets a `307` redirect and `nc` reports `Proxy error: "HTTP/1.1 307 Temporary
Redirect"`. See [Test a connection from CDP Terminal](../build/call-services-outside-cdp.md#test-a-connection-from-cdp-terminal).

## Read your secrets

```bash
aws secretsmanager get-secret-value --secret-id "cdp/services/$SERVICE" --query SecretString --output text | jq
```

> [!WARNING]
> Secret values are on screen, so they're in the session recording. Only read them when you need to.

## Check your API's app clients

If your service has an [API gateway](../build/publish-an-api.md) with Cognito, you can look at its app clients outside
`prod`. Find your user pool ID in the CDP Portal: on your service's **Resources** page, open the **Debug** view for the
environment, and look for the `cognito_user_pool` key.

```bash
# List the app clients, to find a client ID
aws cognito-idp list-user-pool-clients --user-pool-id <user-pool-id>

# See how one client is set up: OAuth flows, scopes, and token lifetimes
aws cognito-idp describe-user-pool-client --user-pool-id <user-pool-id> --client-id <app-client-id>

# List the client's secrets
aws cognito-idp list-user-pool-client-secrets --user-pool-id <user-pool-id> --client-id <app-client-id>
```

This access is read-only. To create, change, or delete app clients, use the
[credentials API](../build/manage-api-credentials.md).

## Other tasks

| Task | Where it's explained |
| --- | --- |
| Call the credentials API | [Try it from CDP Terminal](../build/manage-api-credentials.md#try-it-from-cdp-terminal) |
| Try a Bedrock model | [Try it from CDP Terminal](../build/use-ai-models.md#try-it-from-cdp-terminal) |
| Read your audit events, in `dev`, `test`, and `perf-test` | [Check your events](audit-events.md#check-your-events) |
| Look at objects in a bucket | [Look at objects in an environment](../build/use-s3-buckets.md#look-at-objects-in-an-environment) |

## Move files in and out

Use the terminal's **Files** tab to upload files to its home folder, or download files from it.

| Limit | |
| --- | --- |
| Upload size | 1 GB a file. Split bigger files, or ask in #cdp-support |
| Disk | 20 GB, deleted when the session ends |
| Blocked downloads | Files with some extensions, such as `.log`, because they can hold server details. Zip them, or rename them to `.log.txt` |

The terminal can't forward ports to your machine, and has no graphical tools.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| An environment isn't listed on the **Terminal** tab | Your service isn't deployed there | Deploy it first |
| Your code or config isn't in the terminal | The terminal is a separate container, not your service | Read your code in GitHub, and your config in the Portal |
| `mongosh` can't connect on a frontend, or `redis-cli` on a backend | Frontends can't use MongoDB, and backends can't use Redis | Open the terminal on a service that has the data store |
| `NOPERM` from `redis-cli` | `KEYS` isn't allowed | Use `redis-cli --scan --pattern "${SERVICE}:*"` |
| `AccessDenied` from an `aws` command | Your service's role doesn't allow it, or the CDP version of the CLI doesn't support that AWS service | Check your service should be able to do it; if so, ask in #cdp-support |
| `curl` gets a `307` | The domain isn't on your service's proxy allow list | [Add it](../build/call-services-outside-cdp.md#add-a-domain-to-your-allow-list) |
| `403 Forbidden` when downloading a file | Its extension is blocked | Zip it, or rename it |
| You closed the tab by mistake | Sessions can't be reopened | Start a new session. Files from the old one are gone |
| You deleted data you need | The terminal changes real data | Recovering it is your team's job outside `prod`. In `prod`, see [Get data back after a loss](inspect-data.md#get-data-back-after-a-loss) |

## Related

- [Inspect and fix data](inspect-data.md): the web tools for your databases and queues, admin services, and emergency
  access to `prod`
- [Limits](../reference/limits.md)
- [Environment variables](../reference/environment-variables.md)

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Operate | 5 of 7 | [Be on call out of hours](be-on-call.md) | **[Inspect and fix data](inspect-data.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

# 💻 Test locally

Run your service and its dependencies on your own machine, and check your logs will reach OpenSearch, before you
deploy anything.

**How to get it:** 🟢 Automatic. Everything you need is in your service's repository from the template.

## Run your service and its dependencies

Your service's repository has a `compose.yml` that runs what CDP gives you when deployed:

| Container | Stands in for | Port |
| --- | --- | --- |
| MongoDB | Your service's MongoDB database | `27017` |
| Redis | Frontend session storage | `6379` |
| [Floci](https://floci.io) | AWS: S3, SQS, and SNS | `4566` |
| Your service | Itself, built from the `development` stage of your `Dockerfile` | Your service's port |

You need [Docker](https://www.docker.com/) with Docker Compose.

1. Start everything:

   ```bash
   docker compose up --build -d
   ```

2. Or start only the dependencies, and run your service outside Docker so it restarts when you change code:

   ```bash
   docker compose up -d mongodb redis floci
   npm run dev
   ```

**Check it worked:** open `http://localhost:<port>/health`. It returns `200`.

### Add test data and AWS resources

| To create | Edit |
| --- | --- |
| Buckets, queues, and topics, when Floci starts | `compose/floci/start.d/10-setup-resources.sh` |
| MongoDB records, when MongoDB first starts | `compose/mongo/10-init.js` |
| Environment variables for AWS, such as the region and test keys | `compose/aws.env` |

MongoDB keeps its data in a Docker volume. To run your setup scripts again, remove it with `docker compose down -v`.

### Run other services alongside yours

`compose.yml` has a commented-out example of another service. Uncomment it and change the image to the service you
need. Services from public repositories are on [Defra's Docker Hub](https://hub.docker.com/u/defradigital), with
every version CDP has built.

Docker Compose doesn't fetch newer images by itself. Get the latest before you start:

```bash
docker compose pull
```

Inside Docker Compose, services reach each other by container name, such as `mongodb://mongodb:27017/`. From your
machine, use `localhost`.

## Run your unit tests

```bash
npm test
```

The Node.js templates use [Vitest](https://vitest.dev/). Your tests also run in GitHub on every pull request.

> [!NOTE]
> Older services may use Jest instead. Two problems are common:
>
> - **`SyntaxError: Cannot use import statement outside a module`**: a dependency only supports ES modules. Add it to
>   `transformIgnorePatterns` in `jest.config.js`, so Jest doesn't transpile it.
> - **`Cannot read properties of undefined (reading 'replSet')`** with `@shelf/jest-mongodb` on Node.js 20.19 or
>   later: run Jest with `node --no-experimental-require-module ./node_modules/jest/bin/jest.js`. See
>   [this example](https://github.com/DEFRA/cdp-user-service-backend/pull/168). Pin the Node.js version in `.nvmrc`
>   and your GitHub workflow, so a new runner version doesn't change your results.

## Check your logs before you deploy

CDP only keeps certain [log fields](../reference/log-fields.md). It renames some, hides personal data, and drops
fields it doesn't know. If a field has the wrong type, the whole line goes to `cdp-broken-logs` instead of your
service's logs.

[`@defra/cdp-log-pipeline`](https://www.npmjs.com/package/@defra/cdp-log-pipeline) runs the same steps on your
machine, so you can see what your logs will look like in OpenSearch. Pipe your service's output into it:

```bash
LOG_FORMAT=ecs npm run dev | npx @defra/cdp-log-pipeline --explain | jq .
```

- `LOG_FORMAT=ecs` makes the Node.js templates log JSON, as they do when deployed, instead of readable text.
- `--explain` shows each field that was added, renamed, redacted, or dropped.
- Lines that would be rejected are listed on stderr.

Then use your service, such as loading a page. `/health`, `/public`, and `/favicon.ico` requests usually aren't
logged.

For a .NET service, switch the console sink to `Elastic.CommonSchema.Serilog.EcsTextFormatter` while you check, and pass
the service name:

```bash
dotnet run | npx @defra/cdp-log-pipeline --service-name bee-health-api --explain | jq .
```

**Check it worked:** a line with a field of the wrong type is reported as rejected:

```bash
echo '{"log.level":"info","message":{"nested":true}}' | npx @defra/cdp-log-pipeline --explain
```

The tool doesn't add the container and ECS fields that CDP adds when deployed.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| Your service can't reach MongoDB or Floci in Docker Compose | It's using `localhost` inside a container | Use the container name, such as `mongodb` or `floci` |
| AWS calls go to real AWS, or fail with credentials errors | Your service isn't pointing at Floci | Set the endpoint to `http://localhost:4566`, the region to `eu-west-2`, and the test keys in `compose/aws.env` |
| Setup scripts don't run again | MongoDB's data volume already exists | Run `docker compose down -v`, then start again |
| Another service is an old version | Docker Compose uses the image you already have | Run `docker compose pull` |
| The log tool shows lots of `console.log` documents | Your service is logging text, not JSON | Set `LOG_FORMAT=ecs`. Ignore npm's own start-up lines |
| Calls to the internet work locally but fail when deployed | There's no proxy locally | See [Call services outside CDP](../build/call-services-outside-cdp.md) |

## Related

- [Write journey tests](journey-tests.md): test your whole service in a browser
- [Use logs](../operate/logs.md): find your logs once deployed

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Test | 1 of 4 | [Build a prototype](../build/build-a-prototype.md) | **[Write journey tests](journey-tests.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

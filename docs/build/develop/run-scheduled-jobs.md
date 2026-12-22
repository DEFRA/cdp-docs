<!-- cspell:ignore fera -->

# ⏰ Run scheduled jobs

Run work on a schedule, such as a nightly import or a report every hour, from inside your service, so that it runs
once and doesn't take your service offline.

**How to get it:** 🔵 Self-service. CDP has no separate scheduler: you add one to your service's code.

🧩 **Design patterns:** [Scheduled tasks](../../architecture/patterns/scheduled-tasks.md) and
[Long-running work](../../architecture/patterns/long-running-work.md): how the pieces fit together, and what to decide
first.

## Choose a scheduler library

Put the scheduler in your service. It starts with your service and runs on every instance.

| Language | Library | Use it when |
| --- | --- | --- |
| Node.js | [`node-cron`](https://www.npmjs.com/package/node-cron) | You want a lightweight scheduler. Add a lock, below, so only one instance runs each job |
| Node.js | [Pulse](https://docs-pulse.pulsecron.com/) | You want jobs stored in MongoDB and coordinated across instances for you. It's a maintained fork of Agenda |
| C# | [Quartz.NET](https://www.quartz-scheduler.net/) | You want a mature scheduler and will add your own lock |
| C# | [Hangfire](https://www.hangfire.io/) | You want jobs stored in MongoDB, and can accept a larger library |

A service that only runs scheduled jobs still needs an HTTP server with a working
[`/health` endpoint](../platform-requirements.md#4-curl-and-a-shell-for-the-health-check), or CDP stops it.

## Run each job on one instance only

Your service normally runs on more than one instance, and each instance runs its own scheduler. Without
coordination, a job set for 2am runs on every instance at 2am.

Use a **lock** in MongoDB: the first instance to take it runs the job, and the others skip it. The backend template
has a lock manager built in, as `server.locker`:

```javascript
import cron from 'node-cron'

cron.schedule('0 2 * * *', async () => {
  const lock = await server.locker.lock('nightly-import')
  if (!lock) {
    return // another instance is running it
  }
  try {
    await runNightlyImport()
  } finally {
    await lock.free()
  }
})
```

If an instance stops while it holds a lock, MongoDB frees the lock within a couple of minutes.

A lock stops two instances running the job **at the same time**. If the job is quick, an instance whose clock is
slightly behind could still run it straight afterwards. If running it twice would cause harm, also record each run,
for example by inserting a document with a unique key such as `nightly-import-2026-12-21`, and skip the job if the
insert fails.

```mermaid
sequenceDiagram
    box rgb(227,242,253)
    participant A as icon:ecs-task Instance A
    participant B as icon:ecs-task Instance B
    end
    box rgb(243,229,245)
    participant M as icon:mongodb MongoDB
    end
    Note over A,M: 🔒 TLS on every call
    Note over A,B: 02:00: both fire
    A->>M: lock('nightly-import')
    M-->>A: Lock taken
    B->>M: lock('nightly-import')
    M-->>B: Already taken: skip
    A->>A: Run the job
    A->>M: free()
```

## Don't block your service

Node.js runs your code on one thread. While a job does heavy work on that thread, such as parsing a large file or a
long calculation, your service can't answer anything else, including CDP's health checks. After a few missed health
checks, CDP replaces the instance, and your job stops partway through.

It can get worse:

- if the replacement instance picks up the same job, it's replaced too, and the problem moves from instance to
  instance
- if heavy work runs as your service starts, the service never passes its first health check, and never finishes
  deploying

To avoid this:

- **Use asynchronous code**, so the work gives way to other requests. Process large data in batches. See Node.js's
  [Don't block the event loop](https://nodejs.org/en/learn/asynchronous-work/dont-block-the-event-loop).
- **Move heavy work to a worker thread**, using Node.js's built-in `node:worker_threads`:

  ```javascript
  import { Worker } from 'node:worker_threads'

  const worker = new Worker(new URL('./nightly-import-worker.js', import.meta.url), {
    workerData: { date: '2026-12-21' }
  })
  worker.on('message', (result) => server.logger.info(result, 'Import finished'))
  worker.on('error', (err) => server.logger.error(err, 'Import failed'))
  ```

  A worker thread shares nothing with your service, except environment variables. It must create its own database
  connections, clients, and logger. To pass data, use `workerData` or `worker.postMessage()`, and in the worker, use
  `parentPort.postMessage()`. [`phi-etl-fera-backend`](https://github.com/DEFRA/phi-etl-fera-backend/blob/main/src/helpers/db/update-db-plant-worker.js)
  is a CDP service that does this.

- **Split long work into messages.** For large batches, put each item on an
  [SQS queue](send-and-receive-messages.md), and process them one at a time. Failed items are retried, and the work is
  spread across instances.

**Check it worked:** while the job runs locally, open `http://localhost:<port>/health` in your browser. If it answers
straight away, the job isn't blocking. If it hangs, something is blocking the thread. Libraries such as
[`blocked-at`](https://github.com/naugtur/blocked-at) show where.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| A job runs several times | Every instance runs it | Use a lock, or a scheduler that coordinates instances |
| A job still runs twice now and then, despite a lock | The job finishes before another instance tries to lock | Record each run with a unique key, and skip runs that already happened |
| The instance restarts during a job | The job blocks the thread, and health checks fail | Use asynchronous code or a worker thread |
| The service never finishes deploying | Heavy work at startup blocks the first health check | Start the work after the server is listening, in a worker thread |
| A worker thread can't use the database | Workers don't share the service's connections | Create a new connection inside the worker |

## Related

- [Use MongoDB](use-mongodb.md): the database the lock uses
- [Send and receive messages](send-and-receive-messages.md): spread long work across instances

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Develop | 14 of 16 | [Accept file uploads](accept-file-uploads.md) | **[Use AI models](use-ai-models.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

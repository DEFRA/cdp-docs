# 🗓️ Scheduled tasks

**Use it when** work runs on a timer, and only one instance should run it.

The recommended way to run scheduled work on CDP is inside the application, using a scheduling library.
Every instance runs the same schedule, so if a task must run only once, the instances need a way to agree which one
runs it. MongoDB is a simple place to do that.

## How it fits together

```mermaid
sequenceDiagram
    box rgb(227,242,253)
    participant A as Instance A
    participant B as Instance B
    participant C as Instance C
    end
    box rgb(243,229,245)
    participant M as MongoDB (lock collection)
    end

    Note over A,C: 02:00 - every instance's scheduler fires
    par
        A->>M: insert _id "nightly-export"
    and
        B->>M: insert _id "nightly-export"
    and
        C->>M: insert _id "nightly-export"
    end
    M-->>A: OK - lock acquired
    M-->>B: Duplicate key - skip
    M-->>C: Duplicate key - skip
    A->>A: Run nightly export
    opt Release early
        A->>M: delete _id "nightly-export"
    end
    Note over M: TTL index removes the lock if it isn't released
```

## How it works on CDP

1. Add a scheduling library to the service, for example `node-cron` or Pulse for Node.js, or Quartz.NET or Hangfire
   for .NET.
1. Create a `lock` collection with a TTL index on a timestamp field.
1. When the task fires, each instance tries to insert a document whose `_id` is the lock name. Only one insert can
   succeed. That instance runs the task and the others do nothing.
1. Pulse and Hangfire can coordinate through MongoDB themselves, in which case you don't need your own lock.

## Things to know

- Only backends can use MongoDB, so a task that must run once belongs in a backend.
- A service that only runs scheduled work still needs an HTTP server answering `/health`, or the platform kills it.
- Don't block the main thread. Hand heavy work to a worker thread or a queue. See
  [Long-running work](long-running-work.md).
- Set the TTL longer than the task's worst-case duration, or another instance may take the lock while the task is
  still running.

## Build it

- [Run scheduled jobs](../../engineers/build/run-scheduled-jobs.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Scheduled Tasks](../../engineers/build/run-scheduled-jobs.md)
- [Separate ingestion service](separate-ingestion-service.md)

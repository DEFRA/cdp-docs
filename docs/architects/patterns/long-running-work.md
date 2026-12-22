# ⏳ Long-running work

**Use it when** a request starts work that takes longer than an HTTP response.

Some requests start work that takes far longer than an HTTP response should, such as imports, batch processing or
generating a report. Instead of doing the work inside the request, accept it, return straight away, and process it in
the background. The caller checks back for the result.

This matters on CDP because the platform health-checks every instance every 30 seconds. An instance that is too busy
to answer `/health` for about 95 seconds is replaced, and the work it was doing is lost.

## How it fits together

```mermaid
flowchart LR
    C(["Caller<br/>(frontend or API client)"]):::user

    subgraph PRZ["Protected zone"]
        direction LR
        subgraph API["my-service-backend"]
            direction TB
            H["HTTP handlers<br/>+ /health"]:::be
            W["Consumer<br/>in a worker thread"]:::be
        end
        Q[/"SQS queue<br/>+ dead-letter queue"/]:::data
        M[("MongoDB<br/>job status and results")]:::data
    end

    C -->|"1. POST /imports"| H
    H -->|"2. save job: pending"| M
    H -->|"3. send job ID"| Q
    H -->|"4. 202 Accepted + job ID"| C
    Q -->|"5. receive"| W
    W -->|"6. update job: done"| M
    C -->|"7. GET /imports/ID"| H

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style PRZ fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
    style API fill:#ffffff,stroke:#1565c0,stroke-width:2px,stroke-dasharray:4
```

## How it works on CDP

1. The backend records the job in MongoDB, puts a message on its SQS queue and returns `202 Accepted` with a job ID.
1. A consumer reads the queue. In Node.js, run CPU-heavy work in a
   [worker thread](../../engineers/build/run-scheduled-jobs.md#dont-block-your-service) so the main thread keeps answering `/health`.
1. The consumer updates the job record. The caller polls a status endpoint, or the service notifies it when the job
   is done.
1. If processing fails repeatedly, the message moves to the dead-letter queue and raises the default DLQ alert.

## Variations

- **Separate worker service.** If the work needs different CPU, memory or scaling from the API, run the consumer as
  its own backend service. It still needs an HTTP server for `/health`.
- **Queue in MongoDB.** At low volume, the job collection itself can be the queue, and workers claim jobs with an
  atomic update. This avoids an extra resource but you have to build retries yourself.

## Things to know

- Never run long work during start-up. If the instance can't answer `/health`, it is killed before it is ready, again
  and again.
- Set the queue's visibility timeout longer than the slowest job, or the message is delivered a second time while
  still being processed.
- A worker thread can't share the main thread's database client or logger. Create new ones inside the worker.

## Build it

- [Run scheduled jobs](../../engineers/build/run-scheduled-jobs.md#dont-block-your-service)
- [Send and receive messages](../../engineers/build/send-and-receive-messages.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Long-running processes](../../engineers/build/run-scheduled-jobs.md#dont-block-your-service)
- [Publish and subscribe](publish-subscribe.md)
- [Scheduled tasks](scheduled-tasks.md)

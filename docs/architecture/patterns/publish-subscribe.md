# 📣 Publish and subscribe

**Use it when** several services react to the same event.

One service publishes an event to an SNS topic. Every SQS queue subscribed to that topic gets its own copy, and each
consuming service reads from its own queue. Publishers don't need to know who is listening, and consumers can be added
or fail without affecting each other.

This is the only way to message another service. Two services never share a queue: the publisher sends to a topic, and
each consuming service owns and manages the queue it reads from.

## How it fits together

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    subgraph PRZ["Protected zone"]
        PUB["icon:ecs-service Publisher"]:::be
        TOPIC[/"icon:sns SNS topic"/]:::data
        Q1[/"icon:sqs Payments queue"/]:::data
        DLQ1[/"icon:sqs Dead letters"/]:::data
        C1["icon:ecs-service Payments"]:::be
        Q2[/"icon:sqs Notify queue"/]:::data
        DLQ2[/"icon:sqs Dead letters"/]:::data
        C2["icon:ecs-service Notifications"]:::be
    end
    AZ["icon:azure Azure service"]:::ext
    PUB -->|"🔒"| TOPIC
    TOPIC -->|"🔒"| Q1
    TOPIC -->|"🔒"| Q2
    Q1 -->|"🔒"| C1
    Q2 -->|"🔒"| C2
    Q1 -.->|"failed"| DLQ1
    Q2 -.->|"failed"| DLQ2
    AZ -.->|"🔒 optional"| Q2

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    style PRZ fill:#f5f9ff,stroke:#1565c0,stroke-dasharray:4
```

Queues receive the raw message, without an SNS wrapper. An Azure service signs in with an OIDC role.

## How it works on CDP

1. Request topics, queues and subscriptions that your team owns through the Portal: `Create`, then `Resource Request`.
   The CDP team reviews and merges the request.
1. Every queue gets a dead-letter queue with a `-deadletter` suffix. By default, a message moves there after 3 failed
   receives.
1. Services use their IAM role through the AWS SDK. No credentials are needed.
1. To subscribe your queue to another team's topic, agree it with that team first, then ask in #cdp-support.

## Choices to make

| Choice | Standard | FIFO |
| --- | --- | --- |
| Delivery | At least once, duplicates possible | Exactly once within the 5 minute deduplication window |
| Ordering | Not guaranteed | Guaranteed within a message group |
| Consumers must | Be idempotent | Send `MessageGroupId`, and usually `MessageDeduplicationId` |

A topic and its subscribed queues must all be Standard or all be FIFO.

## Things to know

- **No subscription filter policies.** Every subscribed queue receives every message. Filter in the consumer's code,
  or agree separate topics with the publisher.
- Messages are limited to 1 MiB. Put large payloads in S3 and send a reference.
- Queues keep messages for 14 days. Default visibility timeout is 60 seconds, so make it longer than your slowest
  handler.
- A DLQ alert is created by default. Re-drive or purge DLQ messages with the SQS Web UI in
  [Portal Dev Tools](../../build/operate/inspect-data.md).
- Services in Azure can be given federated access to send to or receive from a queue.

## Build it

- [Send and receive messages](../../build/develop/send-and-receive-messages.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [SQS/SNS](../../build/develop/send-and-receive-messages.md)
- [Long-running work](long-running-work.md)

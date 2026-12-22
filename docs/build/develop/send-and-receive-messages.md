# 📬 Send and receive messages

Publish events to an SNS topic, consume them from an SQS queue, and handle the messages that fail, using queues and
topics that the CDP team creates for your service.

**How to get it:** 🔵 Self-service for queues, topics, and subscriptions your team owns. 🟡 On request to subscribe
to another team's topic.

🧩 **Design patterns:** [Publish and subscribe](../../architecture/patterns/publish-subscribe.md),
[Separate ingestion service](../../architecture/patterns/separate-ingestion-service.md), and
[Long-running work](../../architecture/patterns/long-running-work.md): how the pieces fit together, and what to decide
first.

## How messaging works on CDP

An **SNS topic** broadcasts each message to every queue subscribed to it. An **SQS queue** holds messages until a
consumer processes and deletes them. To message another service, always publish to a topic.
The service that reads the messages subscribes its own queue and manages it. Two services never share a queue. Use a
queue on its own only for work your service sends to itself.

```mermaid
%%{init: {"flowchart": {"rankSpacing": 34}}}%%
flowchart LR
    P["icon:ecs-service bee-health-api"] -->|"🔒"| T(["icon:sns hive-inspected"])
    T -->|"🔒"| Q1[["icon:sqs bee-reports"]]
    T -->|"🔒"| Q2[["icon:sqs Another team"]]
    Q1 -->|"🔒"| C["icon:ecs-service bee-reports-processor"]
    Q1 -.->|"3 failures"| D[["icon:sqs bee-reports-deadletter"]]

    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    class P,C be
    class T,Q1,Q2,D data
```

Every queue gets a **dead-letter queue**, named with `-deadletter` on the end. A message that fails three times moves
there, so it doesn't block the rest.

### Standard or FIFO

| | Standard | FIFO |
| --- | --- | --- |
| Delivery | At least once: a message can arrive more than once | Exactly once |
| Order | Not guaranteed | Guaranteed, within each message group |
| Use it for | Most events and background work | When order matters, such as updates to one record |
| Name | As requested | `.fifo` is added to the name |

A topic and the queues subscribed to it must be the same type.

> [!IMPORTANT]
> With Standard queues, the same message can arrive twice. Make your consumers safe to run twice on the same message.

## Request queues and topics

> [!NOTE]
> Create your service in the CDP Portal first.

For queues, topics, and subscriptions your team owns:

1. In the [CDP Portal](https://portal.cdp-int.defra.cloud/), sign in and select **Create**, then **Resource
   Request**.
2. Fill in the form for the queues, topics, and subscriptions you need, with any settings from the table below.
3. Submit it. The CDP team reviews the request and makes the resources available.

**Check it worked:** the queues and topics appear on your service's **Resource** tab.

### Subscribe to another team's topic

1. Get the owning team's agreement.
2. Post this in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6):

   ```text
   Hello CDP Support 👋
   Please can I request an SNS subscription with the following details:

   - owning_service: <the service that owns your SQS queue>
   - sqs_queue_name_subscribing: <your queue>
   - owning_service_for_sns_topic: <the service that owns the topic>
   - sns_topic_name_to_subscribe_to: <the topic>
   - agreed_by: <who agreed it in the other team>
   ```

### Queue settings

You can ask for these settings when you request a queue:

| Setting | Default | Range |
| --- | --- | --- |
| Visibility timeout | 60 seconds | 0 seconds to 12 hours |
| Attempts before a message moves to the dead-letter queue | 3 | 1 to 1,000 |
| Only this queue can move messages back from its dead-letter queue | Off | On or off |
| Content-based deduplication (FIFO only) | Off | On or off |
| High-throughput FIFO (FIFO only) | Off | On or off |

These are fixed for every queue:

| | Queue | Dead-letter queue |
| --- | --- | --- |
| Message retention | 14 days | 10 days |
| Receive wait time (long polling) | 20 seconds | 20 seconds |
| Maximum message size | 1 MiB | 1 MiB |

Topics and queues are encrypted at rest, with no setup needed.

> [!WARNING]
> **Subscriptions can't filter messages.** Every queue subscribed to a topic gets every message published to it. Filter
> in your consumer, or agree separate topics with the publishing team for event types that are clearly distinct. If
> you own a topic other teams use, document its event types and message format.

## Send and receive in your code

Your service already has permission to use its queues and topics, through its IAM role. Use the AWS SDK v3 with no
keys.

1. Install the clients:

   ```bash
   npm install @aws-sdk/client-sqs @aws-sdk/client-sns
   ```

2. Create one client of each when your service starts, and close them when it stops:

   ```javascript
   import { SQSClient } from '@aws-sdk/client-sqs'
   import { SNSClient } from '@aws-sdk/client-sns'

   const sqs = new SQSClient({ region: config.get('awsRegion'), endpoint: config.get('sqsEndpoint') })
   const sns = new SNSClient({ region: config.get('awsRegion'), endpoint: config.get('snsEndpoint') })

   server.events.on('stop', () => {
     sqs.destroy()
     sns.destroy()
   })
   ```

   CDP sets `AWS_REGION`, `SQS_ENDPOINT`, and `SNS_ENDPOINT` for you. You only need them to point at a local emulator.
   An endpoint isn't a queue address.

3. Put each topic ARN and queue URL in your [configuration](configure-your-service.md#set-configuration), for each
   environment. They follow a fixed pattern:

   | Environment | Account | Topic ARN | Queue URL |
   | --- | --- | --- | --- |
   | `dev` | `332499610595` | `arn:aws:sns:eu-west-2:332499610595:<topic>` | `https://sqs.eu-west-2.amazonaws.com/332499610595/<queue>` |
   | `test` | `756547862786` | `arn:aws:sns:eu-west-2:756547862786:<topic>` | `https://sqs.eu-west-2.amazonaws.com/756547862786/<queue>` |
   | `perf-test` | `120185944470` | `arn:aws:sns:eu-west-2:120185944470:<topic>` | `https://sqs.eu-west-2.amazonaws.com/120185944470/<queue>` |
   | `ext-test` | `711387132227` | `arn:aws:sns:eu-west-2:711387132227:<topic>` | `https://sqs.eu-west-2.amazonaws.com/711387132227/<queue>` |
   | `prod` | `409408189387` | `arn:aws:sns:eu-west-2:409408189387:<topic>` | `https://sqs.eu-west-2.amazonaws.com/409408189387/<queue>` |

   For FIFO, add `.fifo` to the name. You can also look up a queue's URL by name with `GetQueueUrlCommand`.

### Publish a message

```javascript
import { PublishCommand } from '@aws-sdk/client-sns'

await sns.send(
  new PublishCommand({
    TopicArn: config.get('hiveInspectedTopicArn'),
    Message: JSON.stringify({ type: 'hive-inspected', hiveId: '123' })
  })
)
```

Queues receive exactly what you publish: CDP subscriptions use raw message delivery, so there's no SNS envelope around
the message.

### Consume messages

A received message isn't removed from the queue. It's hidden for the **visibility timeout**, 60 seconds by default.
If your consumer doesn't delete it in that time, it becomes visible again and is received again. After three
receives, it moves to the dead-letter queue.

So a consumer must:

1. receive messages, usually in a loop
2. process each one
3. delete it, using its `ReceiptHandle`, once it's processed
4. stop cleanly when your service shuts down, finishing the messages it has

A library such as [`sqs-consumer`](https://www.npmjs.com/package/sqs-consumer) handles the loop and the deletes:

```javascript
import { Consumer } from 'sqs-consumer'

const consumer = Consumer.create({
  queueUrl: config.get('beeReportsQueueUrl'),
  sqs,
  handleMessage: async (message) => {
    const event = JSON.parse(message.Body)
    if (event.type !== 'hive-inspected') return message // not for us: delete it
    await processInspection(event) // if this throws, the message is retried
    return message // returning the message deletes it
  }
})

consumer.start()
server.events.on('closing', () => consumer.stop()) // stop before the SQS client is destroyed
```

If processing can take longer than the visibility timeout, set a longer one on the queue, or per receive with
`VisibilityTimeout`.

### Send to a FIFO queue

Every message sent to a FIFO queue needs:

- **`MessageGroupId`**: messages in the same group are delivered in order. Use an entity ID, such as a hive or
  customer ID. Different groups are processed in parallel.
- **`MessageDeduplicationId`**: messages with the same ID within 5 minutes are accepted only once. You can leave
  it out if you turned on content-based deduplication, which uses a hash of the message body instead.

**High-throughput FIFO** raises FIFO's throughput limits, but only if you spread messages across many message group
IDs. It also changes deduplication to work within each group, not across the queue.

## Handle failed messages

A message on the dead-letter queue failed every attempt. Fix the cause, then move the messages back to the source
queue (a **redrive**), or delete them.

The easiest way is the **SQS Web UI** in the CDP Portal. It lists your dead-letter queues and how many messages each
holds, and redrives or purges them. It works in every environment, including production, but in production you can't
see message contents. See [Inspect and fix data](../operate/inspect-data.md).

You can also redrive from [CDP Terminal](../operate/use-cdp-terminal.md), in non-production environments:

```bash
aws sqs start-message-move-task --region eu-west-2 \
  --source-arn arn:aws:sqs:eu-west-2:332499610595:bee-reports-deadletter
aws sqs list-message-move-tasks --region eu-west-2 \
  --source-arn arn:aws:sqs:eu-west-2:332499610595:bee-reports-deadletter
```

## Run it locally

The template's `compose.yml` runs [Floci](https://floci.io), which emulates SQS and SNS on port `4566`. Create your
queues and topics in `compose/floci/start.d/10-setup-resources.sh`:

```bash
TOPIC_ARN=$(aws sns create-topic --name hive-inspected --query TopicArn --output text)
QUEUE_URL=$(aws sqs create-queue --queue-name bee-reports --query QueueUrl --output text)
QUEUE_ARN=$(aws sqs get-queue-attributes --queue-url "$QUEUE_URL" \
  --attribute-names QueueArn --query Attributes.QueueArn --output text)
aws sns subscribe --topic-arn "$TOPIC_ARN" --protocol sqs --notification-endpoint "$QUEUE_ARN"
```

Then set `SQS_ENDPOINT` and `SNS_ENDPOINT` to `http://localhost:4566` when you run your service.

## Let a service in Azure use a queue

A service in Azure can send to and receive from an SQS queue using federated identity, with no stored AWS keys. Post
this in #cdp-support:

```text
Hello CDP Support 👋
Please can I request federated access to an SQS queue with the following details:

- sqs_queue_name: <the existing queue>
- owning_service: <the CDP service that owns the queue>
- issuer_url: <the OIDC issuer, usually https://sts.windows.net/<tenant-id> for Microsoft Entra ID>
- client_id: <the Application (client) ID of the app registration the Azure service uses>
- subject_id: <optional: the subject ID, if using a managed identity>
- external_owner: <a short tag for who owns the Azure service>
- environments: <where access is needed>
```

The CDP team creates an IAM role and sends you its ARN, for the Azure service to use.

## Monitor it

CDP creates two Grafana dashboards, `<service> (SQS)` and `<service> (SNS)`, for all your service's queues and topics.
If your service has default alerts turned on, you also get an alert when messages land on a dead-letter queue. To
replace it with your own alert, ask in #cdp-support.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| Messages are processed more than once | Standard queues deliver at least once, or messages aren't deleted in time | Make processing safe to repeat. Delete each message after processing, and check the visibility timeout is long enough |
| Messages end up on the dead-letter queue | Processing failed three times | Check your logs, fix the cause, then redrive |
| A FIFO send is rejected | `MessageGroupId` or `MessageDeduplicationId` is missing | Add both, or turn on content-based deduplication |
| High-throughput FIFO is no faster | All messages use one message group ID | Use an ID with many values, such as an entity ID |
| Your queue gets messages you don't want | Subscriptions can't filter | Ignore them in your consumer, or agree a separate topic |
| The message body is wrapped in SNS fields | Raw message delivery is turned off for that subscription | Read the payload from the `Message` field, or ask the CDP team to turn raw delivery back on |
| Can't subscribe a Standard queue to a FIFO topic | The types must match | Request a queue of the same type as the topic |
| `ListQueues` or `ListTopics` returns nothing useful | Listing across the account needs extra permission | Use the ARNs and URLs from your configuration, or ask the CDP team |
| Local calls go to AWS, not the emulator | The endpoints aren't set | Set `SQS_ENDPOINT` and `SNS_ENDPOINT` to `http://localhost:4566` |

## Related

- [Run scheduled jobs](run-scheduled-jobs.md): long-running work, and when a queue is the better choice
- [Publish an API](publish-an-api.md): a gateway that puts requests straight onto a queue

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Develop | 11 of 16 | [Call services outside CDP](call-services-outside-cdp.md) | **[Sign in users](sign-in-users.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)

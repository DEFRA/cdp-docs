<!-- cspell:ignore tcpinfo -->

# 🏷️ Log fields

Every log field OpenSearch keeps for your service, its type, and who can set it, plus the fields CDP renames and the
fields in Nginx logs.

CDP keeps about 50 of the 1,500 fields in [Elastic Common Schema](https://www.elastic.co/guide/en/ecs/current/ecs-field-reference.html).
Other fields are dropped before your logs reach OpenSearch, but kept in S3. To use a field that isn't listed, ask the
CDP team: fields with simple types can usually be added. To see what happens to your logs, run
[`@defra/cdp-log-pipeline`](../test/test-locally.md#check-your-logs-before-you-deploy) on your machine.

## How to read this page

- **Type:** a value of the wrong type sends the whole log line to `cdp-broken-logs`. OpenSearch's `text` is a JSON
  string, `long` is a whole number, `float` is a number, and `date` is an ISO 8601 string.
- **Form:** a **nested** field is written as objects, such as `{"error": {"message": "…"}}`. A **flat key** is
  written with the dot in its name, such as `{"log.level": "info"}`. The two forms are different fields: use the one
  shown, or the field won't appear.
- **Set by:** fields set by **CDP** are overwritten, whatever your service logs. In Node.js, fields marked as replaced
  from `req` and `res` are overwritten if the log line has a `req` or `res` object, as request logs do.

## Fields

| Field | Type | Form | Set by | What it is |
| --- | --- | --- | --- | --- |
| `@ingestion_timestamp` | `date` | Top level | CDP | The time the event was ingested into the system |
| `@timestamp` | `date` | Top level | CDP | The time the event occurred (event time) |
| `amazon.trace.id` | `text` | Nested | CDP | Unique identifier for the trace, typically used for distributed tracing |
| `cdp-uploader.fileId` | `text` | Nested | CDP | File ID related to the CDP uploader process |
| `cdp-uploader.fileIds` | `text` | Nested | CDP | Array of file IDs uploaded via CDP |
| `cdp-uploader.uploadId` | `text` | Nested | CDP | Identifier for the upload |
| `cdp-uploader.uploadStatus` | `text` | Nested | CDP | Can be initiated, pending, or ready |
| `client.address` | `text` | Nested | You, but replaced from `req`/`res` in Node.js | Client address (IP or hostname) |
| `client.ip` | `text` | Nested | You, but replaced from `req`/`res` in Node.js | IP address of the client |
| `client.port` | `long` | Nested | You, but replaced from `req`/`res` in Node.js | Network port of the client |
| `container_id` | `text` | Top level | CDP | ID of the container (e.g., Docker ID) |
| `container_name` | `text` | Top level | CDP | Name of the container |
| `date` | `float` | Top level | CDP | Custom or general event date |
| `ecs.version` | `text` | Flat key | CDP | Version of the ECS schema used |
| `ecs_cluster` | `text` | Top level | CDP | Name of the ECS (Elastic Container Service) cluster |
| `ecs_task_arn` | `text` | Top level | CDP | Amazon Resource Name (ARN) of the ECS task |
| `ecs_task_definition` | `text` | Top level | CDP | ECS task definition used to run the container |
| `error.code` | `text` | Nested | You | Numeric or symbolic error code |
| `error.id` | `text` | Nested | You | Unique identifier for the error instance |
| `error.message` | `text` | Nested | You | Descriptive error message |
| `error.stack_trace` | `text` | Nested | You | Full error stack trace |
| `error.type` | `text` | Nested | You | Error class or type |
| `event.action` | `text` | Nested | You | Specific action taken or observed (e.g., user_login) |
| `event.category` | `text` | Nested | You | Broad category of the event |
| `event.created` | `date` | Nested | You | Time the event was created in the system |
| `event.duration` | `long` | Nested | You | Total time of the event in nanoseconds |
| `event.kind` | `text` | Nested | You | High-level type of the event |
| `event.outcome` | `text` | Nested | You | Outcome of the event |
| `event.reason` | `text` | Nested | You | Reason or explanation for the event outcome |
| `event.reference` | `text` | Nested | You | A reference ID or URL tied to the event |
| `event.severity` | `long` | Nested | You | Custom or ECS severity level (0–10) |
| `event.type` | `text` | Nested | You | Type of event |
| `host.hostname` | `text` | Flat key | You | Hostname of the system where the event happened |
| `http.request.body.bytes` | `long` | Nested | You | Size in bytes of the HTTP request body |
| `http.request.bytes` | `long` | Nested | You | Total size in bytes of the HTTP request |
| `http.request.headers.Accept-language` | `text` | Nested | You | Languages accepted by the requester |
| `http.request.headers.accept-encoding` | `text` | Nested | You | Encoding formats accepted |
| `http.request.headers.cache-control` | `text` | Nested | You | Cache control directives |
| `http.request.headers.expires` | `text` | Nested | You | Expiration date from HTTP headers |
| `http.request.headers.referer` | `text` | Nested | You | Referring URL in the request |
| `http.request.id` | `text` | Nested | You | Unique identifier of the HTTP request |
| `http.request.method` | `text` | Nested | You, but replaced from `req`/`res` in Node.js | HTTP method used |
| `http.response.body.bytes` | `long` | Nested | CDP | Size of the HTTP response body in bytes |
| `http.response.bytes` | `long` | Nested | CDP | Total response size in bytes |
| `http.response.mime_type` | `text` | Nested | CDP | MIME type of the HTTP response |
| `http.response.response_time` | `long` | Nested | CDP | Time taken to serve the HTTP response |
| `http.response.status_code` | `long` | Nested | You, but replaced from `req`/`res` in Node.js | HTTP status code |
| `log.level` | `text` | Flat key | You | Log severity |
| `log.file.path` | `text` | Nested | You | Path to the log file |
| `log.logger` | `text` | Nested | You | Name of the logger or logging library |
| `message` | `text` | Top level | You | Original log message |
| `process.name` | `text` | Nested | You | Name of the process |
| `process.pid` | `long` | Nested | You | Process ID |
| `process.thread.id` | `long` | Nested | You | ID of the process thread |
| `process.thread.name` | `text` | Nested | You | Name of the thread (if available) |
| `server.address` | `text` | Nested | You, but replaced from `req`/`res` in Node.js | IP or hostname of the server |
| `service.name` | `text` | Nested | CDP | Name of the running service |
| `service.type` | `text` | Nested | You | Type of the service |
| `service.version` | `text` | Nested | CDP | Version of the service |
| `source` | `text` | Top level | CDP | Where the log is from (e.g., stdout, stderr) |
| `span.id` | `text` | Flat key | You | Unique span ID for tracing |
| `tenant.id` | `text` | Nested | You | Tenant or customer ID |
| `tenant.message` | `text` | Nested | You | Custom message related to tenant context |
| `trace.id` | `text` | Flat key | CDP | Unique trace identifier, from the `x-cdp-request-id` header. See [tracing](../operate/metrics-and-alerts.md#follow-a-request-across-services) |
| `transaction.id` | `text` | Flat key | You | ID of the transaction |
| `url.domain` | `text` | Nested | You | Domain portion of the URL |
| `url.full` | `text` | Nested | You | Full URL as seen in the request |
| `url.path` | `text` | Nested | You, but replaced from `req`/`res` in Node.js | Path component of the URL |
| `url.port` | `long` | Nested | You, but replaced from `req`/`res` in Node.js | Port number in the URL |
| `url.query` | `text` | Nested | You | Query string portion of the URL |
| `user.id` | `text` | Nested | You | Unique identifier of the user |
| `user_agent.device.name` | `text` | Nested | You | User agent device name |
| `user_agent.name` | `text` | Nested | You | User agent short name |
| `user_agent.original` | `text` | Nested | You, but replaced from `req`/`res` in Node.js | Full original user agent string |
| `user_agent.version` | `text` | Nested | You | User agent version |

`event.reason`, `event.action`, and `tenant.message` are useful places for your own information. Never log personal
data in any field. See [Keep personal data out of your logs](../operate/logs.md#keep-personal-data-out-of-your-logs).

## Fields CDP renames

Before filtering, CDP renames common fields from logging libraries, so they match the schema:

| Logged as | Stored as | Replaces an existing value |
| --- | --- | --- |
| `req.originalUrl` | `url.path` | Yes |
| `req.url` | `url.path` | Yes |
| `socket.remoteAddress` | `client.ip` | Yes |
| `req.ip` | `client.ip` | Yes |
| `req.remoteAddress` | `client.address` | Yes |
| `req.remotePort` | `client.port` | Yes |
| `req.headers.user-agent` | `user_agent.original` | Yes |
| `req.headers.host` | `server.address` | Yes |
| `req.method` | `http.request.method` | Yes |
| `req.id` | `http.request.id` | No: an existing value is kept |
| `req.headers.x-amzn-trace-id` | `amazon.trace.id` | Yes |
| `res.statusCode` | `http.response.status_code` | Yes |
| `responseTime` | `http.response.response_time` | Yes |
| `req.headers` | `http.request.headers` | Yes |
| `res.headers` | `http.response.headers` | Yes |
| `process.pid` | `process.pid` | Yes |
| `process.thread.id` | `process.thread.id` | Yes |
| `process.thread.name` | `process.thread.name` | Yes |
| `http.request.id` | `http.request.id` | No: an existing value is kept |
| `http.request.method` | `http.request.method` | Yes |
| `http.response.mime_type` | `http.response.mime_type` | Yes |
| `http.response.status_code` | `http.response.status_code` | Yes |
| `service.version` | `service.version` | Yes |
| `service.name` | `service.name` | Yes |
| `req.headers.x-cdp-request-id` | `trace.id` | Yes |
| `http.request.headers.x-cdp-request-id` | `trace.id` | Yes |
| `labels.x-cdp-request-id` | `trace.id` | Yes |
| `labels.CorrelationId` | `trace.id` | Yes |
| `trace.id` | `trace.id` | No: an existing value is kept |

So, for example, a request ID in the `x-cdp-request-id` header becomes `trace.id`, which is how
[tracing](../operate/metrics-and-alerts.md#follow-a-request-across-services) works.

## Nginx log fields

Requests pass through two Nginx proxies, which log to `cdp-nginx-proxy` and `cdp-ssl-sidecar`. Both use these fields:

| Field | What it is |
| --- | --- |
| `address` | The client's or upstream's IP address |
| `cdp_request_id` | The request ID CDP adds, for tracing |
| `connection_requests` | How many requests this TCP connection has carried |
| `host` | The request's `Host` header |
| `method` | The HTTP method |
| `request_id` | A unique ID Nginx gives the request |
| `request_length` | The size of the request, in bytes |
| `resp_body_size` | The size of the response body sent to the client |
| `resp_time` | The total time, in seconds, including reading the request and sending the response. A slow client makes this longer, even if your service was fast |
| `source` | `nginx` |
| `status` | The response's HTTP status |
| `tcpinfo_rtt` | The network round-trip time between the client and Nginx. It says nothing about your service |
| `time` | When the request was logged, in seconds, to the millisecond |
| `upstream` | The upstream group that handled the request |
| `upstream_addr` | The address of the instance that handled it |
| `upstream_connect_time` | How long it took to connect to your service |
| `upstream_header_time` | How long until your service sent the first byte of its response headers |
| `upstream_response_time` | How long until your service sent the last byte of its response. `0.000` or empty if Nginx couldn't connect |
| `uri` | The requested path, with its query string |
| `user_agent` | The client's `User-Agent` header |

To see how long **your service** took, use `upstream_response_time`, not `resp_time`.

## Related

- [Use logs](../operate/logs.md): search your logs, and find missing ones
- [Test locally](../test/test-locally.md#check-your-logs-before-you-deploy): check your logs before you deploy

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Reference | 4 of 6 | [Database red lines](database-red-lines.md) | **[Templates and libraries](templates.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

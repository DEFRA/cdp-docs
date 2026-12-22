# 🪣 Use S3 buckets

Request an S3 bucket for your service's files, read and write it with your service's own AWS credentials, and give
other services access when they need it.

**How to get it:** 🔵 Self-service. You request a bucket in the CDP Portal, and the CDP team reviews and merges the
request.

🧩 **Design pattern:** [File upload](../../architects/patterns/file-upload.md): how the pieces fit together, and what to
decide first.

## Request a bucket

1. In the [CDP Portal](https://portal.cdp-int.defra.cloud/), sign in and select **Create**, then **Resource
   Request**.
2. Choose your service, enter a bucket name, and choose whether to turn on [versioning](#versioning).
3. Submit the request. The CDP team reviews it and makes the bucket available.

**Check it worked:** the bucket appears on your service's **Resource** tab in the Portal.

### Bucket names

CDP adds the environment to the start of your bucket's name, and a five-character code for the environment's AWS
account to the end. A request for `bee-images` gives:

| Environment | Full bucket name |
| --- | --- |
| `dev` | `dev-bee-images-c63f2` |
| `test` | `test-bee-images-6bf3a` |
| `perf-test` | `perf-test-bee-images-05244` |
| `ext-test` | `ext-test-bee-images-8ec5c` |
| `prod` | `prod-bee-images-75ee2` |

Every bucket is in the `eu-west-2` (London) region. Because the name is different in each environment, set it in
your [configuration](configure-your-service.md#set-configuration) for each environment, not in your code.

## Read and write objects

Your service already has AWS credentials, through its IAM role, so use the AWS SDK with no keys:

```javascript
import { S3Client, PutObjectCommand } from '@aws-sdk/client-s3'

const s3 = new S3Client({ region: config.get('awsRegion') })

await s3.send(
  new PutObjectCommand({
    Bucket: config.get('bucketName'), // e.g. dev-bee-images-c63f2, from cdp-app-config
    Key: 'hives/123/photo.jpg',
    Body: fileBuffer
  })
)
```

If you switch your service to Node.js's built-in proxy support, include `.s3.eu-west-2.amazonaws.com` in `NO_PROXY`,
as CDP's proxy guidance shows. See [Call services outside CDP](call-services-outside-cdp.md).

### Run it locally

The template's `compose.yml` runs [Floci](https://floci.io), which emulates S3 on port `4566`. Create your bucket in
`compose/floci/start.d/10-setup-resources.sh`:

```bash
aws s3 mb s3://bee-images
```

Then point your S3 client at `http://localhost:4566` when running locally.

### Look at objects in an environment

In non-production environments, open [CDP Terminal](../operate/use-cdp-terminal.md) from your service's **Terminal** tab. Its AWS CLI uses your
service's permissions:

```bash
aws s3 ls s3://dev-bee-images-c63f2
```

## Choose your bucket's settings

### Versioning

Versioning keeps every earlier version of an object, so an overwritten or deleted file can be recovered. It's off by
default, because every version adds to your storage costs.

> [!WARNING]
> **Turning versioning on can't be undone.** Once a bucket has versioning, it can't be turned off.

Without versioning, an overwritten or deleted object is gone: CDP can't restore it. Turn it on if your bucket holds
the only copy of files that matter.

- **New bucket:** choose it in the resource request.
- **Existing bucket:** ask in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6).

### Automatic deletion

To delete objects automatically after a set time, ask in #cdp-support for a lifecycle policy. Give the prefix to
apply it to, such as `uploads/tmp/`, and the number of days to keep objects. There are no lifecycle policies by
default.

## Share a bucket

### With another CDP service

1. Get approval from the team that owns the bucket.
2. Ask in #cdp-support, with the approval, the service that needs access, and the access it needs:

| Access | The other service can |
| --- | --- |
| Read only | Read objects |
| Read and write | Do everything the owning service can |

### With a service in Azure

A service in Azure can read, or read and write, a bucket using federated identity, with no stored keys. Post this in
[#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6):

```text
Hello CDP Support 👋
Please can I request federated access to an S3 bucket with the following details:

- s3_bucket_name: <the existing bucket>
- owning_service: <the CDP service that owns the bucket>
- issuer_url: <the OIDC issuer, usually https://sts.windows.net/<tenant-id> for Microsoft Entra ID>
- client_id: <the Application (client) ID of the app registration the Azure service uses>
- subject_id: <optional: the subject ID, if using a managed identity>
- external_owner: <a short tag for who owns the Azure service>
- environments: <where access is needed>
- permissions: <read-only or read-write>
```

The CDP team creates an IAM role and sends you its ARN. The Azure service uses that role to access the bucket.

### For user uploads

To let users upload files, with virus scanning before they reach your bucket, use CDP Uploader. Create the bucket
first, then request it. See [Accept file uploads](accept-file-uploads.md).

## Monitor it

CDP creates a Grafana dashboard for each bucket, in every environment, in your service's folder. It shows the number
of objects and the bucket's size.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| `NoSuchBucket` | The bucket name is missing its environment prefix or account suffix | Use the full name from the **Resource** tab |
| Works in `dev`, fails in `test` | The `dev` bucket name is hard-coded | Set the name in each environment's configuration |
| `AccessDenied` on another service's bucket | Access hasn't been granted | [Request access](#with-another-cdp-service) with the owning team's approval |
| A deleted or overwritten file is needed back | The bucket isn't versioned | It can't be recovered. Turn on versioning to protect future changes |

## Related

- [Store data](store-data.md): choosing between S3 and the other stores
- [Accept file uploads](accept-file-uploads.md): virus-scanned uploads with CDP Uploader

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Build | 6 of 16 | [Use Redis](use-redis.md) | **[Call other CDP services](call-other-cdp-services.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

# 📎 Accept file uploads

Let users and other systems send you files. CDP checks every file for viruses before it reaches your S3 bucket, then
tells your service whether each file was accepted or rejected.

**How to get it:** 🟡 On request. Ask the CDP team to connect the uploader to your bucket. The upload address is
already on your service.

🧩 **Design pattern:** [File upload](../../architects/patterns/file-upload.md): how the pieces fit together, and what to
decide first.

## How uploads work

Your service never receives a file directly. The **CDP uploader**, a shared CDP service, receives it, holds it in
quarantine while it checks it for viruses, and only then puts it in your bucket. Rejected files are deleted.

```mermaid
sequenceDiagram
    box rgb(250,250,250)
    actor U as User
    end
    box rgb(224,242,241)
    participant F as Your frontend
    end
    box rgb(236,239,241)
    participant UP as CDP uploader
    end
    box rgb(243,229,245)
    participant B as Your S3 bucket
    end

    F->>UP: 1. POST /initiate (bucket, redirect, callback)
    UP-->>F: uploadId, uploadUrl, statusUrl
    F->>U: 2. Form that posts to uploadUrl
    U->>UP: 3. POST /upload-and-scan/{uploadId} (through your service's address)
    UP-->>U: Redirect to your redirect page
    Note over UP: 4. Quarantine and virus scan
    UP->>B: 5. Clean files only
    UP->>F: 6. Callback, or you poll statusUrl

```

Every service's address, and any vanity address, already sends `/upload-and-scan/...` to the uploader, so the file
upload looks like part of your service. You don't set this route up.

> [!CAUTION]
> Never write uploaded files to your bucket or service yourself. Every file must go through the uploader's virus scan
> first.

## Set it up

1. [Request an S3 bucket](use-s3-buckets.md#request-a-bucket) for the uploaded files, if you don't have one.
2. Ask the CDP team to connect the uploader to it. Post this in
   [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6):

   ```text
   Hello CDP Support 👋
   Please can I enable the cdp-uploader for my service:

   - bucket_name: <your bucket>
   - owning_service: <the service that owns the bucket>
   ```

3. Put the uploader's address in your [configuration](configure-your-service.md#set-configuration):
   `https://cdp-uploader.<env>.cdp-int.defra.cloud`.

## Let users upload from your frontend

1. When the user reaches your upload page, call the uploader's `/initiate` endpoint from your frontend's server code:

   ```http
   POST https://cdp-uploader.<env>.cdp-int.defra.cloud/initiate
   Content-Type: application/json

   {
     "redirect": "/apply/upload-received",
     "callback": "https://bee-health-backend.<env>.cdp-int.defra.cloud/uploads/callback",
     "s3Bucket": "bee-health-uploads",
     "s3Path": "inspections",
     "mimeTypes": ["application/pdf", "image/jpeg", "image/png"],
     "maxFileSize": 10000000,
     "metadata": { "applicationId": "4321" }
   }
   ```

   | Field | Required | What it does |
   | --- | --- | --- |
   | `s3Bucket` | Yes | The bucket clean files go to |
   | `redirect` | No | Where to send the user after the upload is received. A path on your service |
   | `callback` | No | An address the uploader calls when every file has been checked |
   | `s3Path` | No | A folder in the bucket. Files go to `<s3Path>/<uploadId>/<fileId>` |
   | `mimeTypes` | No | The file types you accept |
   | `maxFileSize` | No | The largest file you accept, in bytes. Without it, the uploader's own limit applies |
   | `metadata` | No | Anything you want back in the status and callback, such as your own reference |

   The response gives you the upload's addresses:

   ```json
   {
     "uploadId": "fc730e47-73c6-4219-a3c5-49b6dfce6e71",
     "uploadUrl": "/upload-and-scan/fc730e47-73c6-4219-a3c5-49b6dfce6e71",
     "statusUrl": "https://cdp-uploader.<env>.cdp-int.defra.cloud/status/fc730e47-73c6-4219-a3c5-49b6dfce6e71"
   }
   ```

2. Store the `uploadId` in the user's session. Render a form that posts to `uploadUrl`:

   ```html
   <form method="post" action="/upload-and-scan/fc730e47-73c6-4219-a3c5-49b6dfce6e71" enctype="multipart/form-data">
     <input type="file" name="inspectionReport">
     <input type="text" name="description">
     <button type="submit">Upload</button>
   </form>
   ```

   A form can have several files and ordinary fields. The uploader returns the fields to you, along with the files.

3. The user submits the form. The uploader receives it and redirects them to your `redirect` page. The scan carries on
   in the background.

4. Find out the result, in one of two ways:

   - **Callback:** the uploader sends the result to your `callback` address when every file has been checked.
   - **Status:** call `statusUrl` until `uploadStatus` is `ready`. A common pattern is a "checking your file" page
     that refreshes every few seconds.

   Both give the same result:

   ```json
   {
     "uploadStatus": "ready",
     "metadata": { "applicationId": "4321" },
     "form": {
       "description": "Spring inspection",
       "inspectionReport": {
         "fileId": "c17543b8-e440-4156-8df4-af62f40a7ac8",
         "filename": "inspection.pdf",
         "fileStatus": "complete",
         "contentLength": 5489,
         "detectedContentType": "application/pdf",
         "s3Bucket": "bee-health-uploads",
         "s3Key": "inspections/fc730e47-73c6-4219-a3c5-49b6dfce6e71/c17543b8-e440-4156-8df4-af62f40a7ac8"
       }
     },
     "numberOfRejectedFiles": 0
   }
   ```

   `uploadStatus` goes from `initiated` (nothing uploaded yet) to `pending` (being checked) to `ready` (all
   checked).

**Check it worked:** upload a small file. When `uploadStatus` is `ready`, the file's `fileStatus` is `complete`, and
the object at `s3Key` is in your bucket.

### Show rejected files to the user

A rejected file has `fileStatus: "rejected"`, `hasError: true`, and the reason:

| `errorCode` | Why |
| --- | --- |
| `FILE_VIRUS` | It contains a virus |
| `FILE_EMPTY` | It's empty |
| `FILE_TOO_LARGE` | It's bigger than `maxFileSize`, or the uploader's limit |
| `FILE_INVALID_TYPE` | It's not one of your `mimeTypes` |
| `FILE_UPLOAD_FAILED` | Uploading or scanning failed. The user can try again |
| `FILE_DOWNLOAD_FAILED` | The uploader couldn't download it (download requests only) |

Each rejected file also has an `errorMessage` written to GOV.UK Design System standards, such as "The selected file
contains a virus", which you can show the user as it is. To write your own messages, or translate them, use
`errorCode` and `errorParams`, such as `maxFileSize`.

## Accept files from other systems

Other departments and data centres can send files too. Keep the steps that start an upload in your **backend**, behind
an [API gateway](publish-an-api.md), so only trusted systems can use them.

| The other system… | Your backend calls `/initiate` with… | Then… |
| --- | --- | --- |
| Can give you a link to the file | `downloadUrls`, a list of links, instead of `redirect` | The uploader replies `202 Accepted`, downloads and checks the files, and sends the callback |
| Needs to send the file to you | `redirect` and `callback`, as for a form | Your backend joins your service's address and `uploadUrl`, and returns the full address. The other system posts the file there |

To send a file without a form, post the raw file with its `Content-Type`, and an `x-filename` header for its name:

```bash
curl -X POST "https://bee-health-backend.<env>.cdp-int.defra.cloud/upload-and-scan/<uploadId>" \
  -H "Content-Type: application/pdf" \
  -H "x-filename: inspection.pdf" \
  --data-binary @inspection.pdf
```

If a public user uploads through another organisation's website, return your **vanity** address joined with
`uploadUrl`, never your internal address. Their page should post with `fetch` and `redirect: 'manual'`, because the
uploader replies with a relative redirect.

> [!IMPORTANT]
> Keep `/initiate` and your callback endpoint private: in a backend, never on a public frontend. Check that requests
> come from systems you trust, and only accept download links from sources you trust.

## Run it locally

The [cdp-uploader repository](https://github.com/DEFRA/cdp-uploader#local-development) has a `compose.yml` that runs the
uploader on port `7337`, with an AWS emulator and Redis. Copy it and its `compose` folder into your project, and add a
line to its start-up script to create your bucket.

Locally:

- the uploader doesn't scan for viruses. It rejects any file with `virus` in its name, so you can test rejections
- the uploader turns relative `redirect` paths into full addresses, because your service and the uploader are on
  different ports

## Limits

| Limit | Value |
| --- | --- |
| Largest upload request | 2,304 MB, across all files in it |
| Largest file, unless you set `maxFileSize` | 100 MB |

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| Files never reach your bucket | The uploader isn't connected to your bucket | Ask in #cdp-support, with your bucket and service names |
| `uploadStatus` stays at `pending` | Files are still being checked | Wait, or use a callback. Big files take longer |
| A file is rejected with `FILE_TOO_LARGE` | It's over your `maxFileSize`, or the uploader's limit | Raise `maxFileSize`, or tell the user the limit |
| A JavaScript upload returns an opaque response | The uploader replied with a redirect | Use `redirect: 'manual'`, and treat the redirect as success |
| Uploads fail when running locally | The uploader or bucket isn't running locally | Use the uploader's `compose.yml`, and create your bucket in its start-up script |

## Related

- [Use S3 buckets](use-s3-buckets.md): read the files from your bucket
- [Send and receive messages](send-and-receive-messages.md): pass work on to another service after a file is accepted
- [cdp-uploader README](https://github.com/DEFRA/cdp-uploader/blob/main/README.md): the full API

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Build | 13 of 16 | [Sign in users](sign-in-users.md) | **[Run scheduled jobs](run-scheduled-jobs.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

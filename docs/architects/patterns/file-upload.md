<!-- cspell:ignore autonumber -->
# 📤 File upload

**Use it when** users or other systems send you files.

Files must never reach a tenant service or tenant bucket before they have been virus scanned. CDP Uploader handles
this. It receives the file on a path of your service's own URL, holds it in quarantine, scans it, and moves clean files
to your S3 bucket. Infected files are deleted.

The diagram shows the most common case, a public user uploading through a frontend form. The same service also
supports other systems uploading through an API, or giving a URL for CDP Uploader to download from.

## How it fits together

```mermaid
sequenceDiagram
    autonumber
    box rgb(250,250,250)
    actor U as Browser
    end
    box rgb(224,242,241)
    participant FE as my-service-frontend
    end
    box rgb(236,239,241)
    participant UP as CDP Uploader
    participant QB as Quarantine bucket
    end
    box rgb(243,229,245)
    participant TB as my-service bucket
    end
    box rgb(227,242,253)
    participant BE as my-service-backend
    end

    U->>FE: GET /upload
    FE->>UP: POST /initiate (bucket, redirect, callback, limits)
    UP-->>FE: uploadUrl /upload-and-scan/ID + statusUrl
    FE-->>U: Form posting to /upload-and-scan/ID
    U->>UP: POST /upload-and-scan/ID (multipart)
    Note over U,UP: Path on the frontend's own URL,<br/>routed by the platform to CDP Uploader
    UP->>QB: Store file
    UP-->>U: 302 to redirect URL
    U->>FE: GET /upload-received
    UP->>UP: Virus scan
    alt Clean
        UP->>TB: Deliver file
    else Infected or rejected
        UP->>QB: Delete file
    end
    opt Callback URL was given
        UP->>BE: POST callback (uploadStatus, files, errors)
    end
    opt Polling instead
        FE->>UP: GET /status/ID
    end
```

## How it works on CDP

1. Request a bucket through the Portal, then ask in #cdp-support to enable CDP Uploader for it.
1. The service calls `https://cdp-uploader.{env}.cdp-int.defra.cloud/initiate` with the destination bucket, an
   optional path prefix, size and MIME type limits, the redirect URL and an optional callback URL.
1. The form posts to the relative `uploadUrl`. Because it is on your service's own URL or vanity URL, the browser never
   sees an internal CDP hostname.
1. Find out when files are ready either from the callback or by polling the status URL. Both return the same payload,
   with stable `errorCode` values for rejected files.

## Other upload routes

| Route | Who uploads | How it starts |
| --- | --- | --- |
| API download | Another department or data centre | Your backend sends `downloadUrls` to `/initiate`; CDP Uploader fetches the files |
| API upload | Another system with no download URL | Your backend returns an internal upload URL; the system posts the file to it |
| Public users of other sites | Public users on another organisation's site | Your backend returns an upload URL on your vanity URL |

## Things to know

- Keep `/initiate` calls and callback endpoints on backends or server-side code only. Never expose them publicly.
- Scanning is asynchronous. Design the journey so the user doesn't wait on a spinner for the result.
- For uploads from other sites, the client must handle the `302` itself, for example `fetch` with `redirect: 'manual'`.

## Build it

- [Accept file uploads](../../engineers/build/accept-file-uploads.md)
- [Use S3 buckets](../../engineers/build/use-s3-buckets.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [File Upload](../../engineers/build/accept-file-uploads.md)
- [Buckets](../../engineers/build/use-s3-buckets.md)
- [CDP Uploader README](https://github.com/DEFRA/cdp-uploader/blob/main/README.md)

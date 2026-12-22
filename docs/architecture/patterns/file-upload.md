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
    participant U as icon:users User
    end
    box rgb(224,242,241)
    participant FE as icon:ecs-service Frontend
    end
    box rgb(236,239,241)
    participant UP as icon:ecs-service CDP Uploader
    participant QB as icon:s3 Quarantine
    end
    box rgb(243,229,245)
    participant TB as icon:s3 Your bucket
    end
    box rgb(227,242,253)
    participant BE as icon:ecs-service Backend
    end
    Note over U,BE: 🔒 TLS on every call

    U->>FE: GET /upload
    FE->>UP: POST /initiate
    UP-->>FE: uploadUrl, statusUrl
    FE-->>U: Upload form
    U->>UP: POST file
    Note over U,UP: On the frontend's own URL
    UP->>QB: Store file
    UP-->>U: 302 redirect
    U->>FE: GET /upload-received
    UP->>UP: Virus scan
    alt Clean
        UP->>TB: Deliver file
    else Infected or rejected
        UP->>QB: Delete file
    end
    opt Callback URL was given
        UP->>BE: Callback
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

- [Accept file uploads](../../build/develop/accept-file-uploads.md)
- [Use S3 buckets](../../build/develop/use-s3-buckets.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [File Upload](../../build/develop/accept-file-uploads.md)
- [Buckets](../../build/develop/use-s3-buckets.md)
- [CDP Uploader README](https://github.com/DEFRA/cdp-uploader/blob/main/README.md)

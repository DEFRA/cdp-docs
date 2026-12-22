<!-- cspell:ignore autonumber -->
# 🍪 Frontend session state

**Use it when** multi-page journeys need to hold answers before they are submitted.

Multi-page journeys need to hold a user's answers between pages before anything is submitted. On CDP frontends keep
this short-lived state in Redis. The browser cookie holds only a session key.

When the journey is complete, the frontend sends the data to a backend, which stores it in MongoDB.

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
    box rgb(243,229,245)
    participant R as icon:redis Redis
    end
    box rgb(227,242,253)
    participant BE as icon:ecs-service Backend
    end
    box rgb(243,229,245)
    participant M as icon:mongodb MongoDB
    end
    Note over U,M: 🔒 TLS on every call

    U->>FE: GET /start
    FE->>R: Create session
    FE-->>U: Set-Cookie: session=key
    loop Each page of the journey
        U->>FE: POST answers + cookie
        FE->>R: Update session by key
        FE-->>U: Next page
    end
    U->>FE: POST /check-answers/submit
    FE->>R: Read session
    FE->>BE: POST /applications
    BE->>M: Insert
    BE-->>FE: 201 Created
    FE->>R: Clear session
    FE-->>U: Confirmation page
```

## How it works on CDP

1. Frontends created in the Portal come with Redis enabled. Credentials are injected at start-up.
1. The template stores sessions in Redis through Hapi's cache, so a user can land on any instance of the frontend.
1. Only frontends can reach Redis. Only backends can reach MongoDB.

## Things to know

- Redis isn't backed up. Treat everything in it as disposable, and expect a user to restart a journey if their
  session is lost.
- Don't use Redis as a database. Send anything that must outlive the journey to a backend.
- Keep cookies small. Anything more than a session key belongs in Redis.

## Build it

- [Use Redis](../../build/develop/use-redis.md)

## Related

- [Reference architectures](../reference-architectures.md): how the patterns combine into whole services
- [Architectural Overview: Redis](../../onboarding/how-cdp-works.md)
- [Public users with Defra ID](public-users-defra-id.md)

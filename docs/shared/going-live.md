# 🚀 Going live

CDP doesn't stop your team deploying to production. It does have a few steps of its own before a service takes live
traffic, and some need weeks of notice.

> [!CAUTION]
> **Book these steps early.** The platform readiness review needs at least 2 weeks' notice, and out-of-hours support
> at least a month. If you leave them late, your go-live date slips.

## Countdown to go-live

```mermaid
flowchart LR
    A["🔍 During development<br/>Share PRR template<br/>with your team"] --> B["🌙 1 month+ before<br/>Arrange out-of-hours<br/>support (Tier 1/2)"]
    B --> C["🛡️ Before each beta<br/>Penetration test<br/>(tell CDP first)"]
    C --> D["📋 2 weeks+ before<br/>Platform readiness<br/>review"]
    D --> E["🚀 Go-live<br/>Deploy from<br/>the Portal"]

    classDef early fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef warn fill:#fff8e1,stroke:#f9a825,stroke-width:2px,color:#5d4037
    classDef must fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    classDef live fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    class A early
    class B,C warn
    class D must
    class E live
```

| | Step | Needed for | Contact CDP at least |
| --- | --- | --- | --- |
| 🌙 | Out-of-hours support agreement | Tier 1 and Tier 2 services | 🟡 1 month before you need cover |
| 📋 | Platform readiness review | Almost every service | 🔴 2 weeks before go-live |
| 🛡️ | Penetration test | Private beta and public beta | 🟡 Before the test starts |
| 🌐 | Custom web address | Services needing a friendly URL | 🟡 Early: needs DNS work |

<!-- VERIFY: no lead time is documented for vanity URLs. Confirm a recommended notice period with CDP. -->

> [!NOTE]
> Your own governance still applies on top of these: funding, stage gates, architecture and security approvals, GDS
> assessments, and release approval. For the service assessment, see [Service assessments](service-assessments.md):
> CDP provides much of the evidence for points 8, 9, and 11 to 15.

## Platform readiness review

The platform readiness review (PRR) checks three things:

| | Check | Why CDP needs it |
| --- | --- | --- |
| 🏘️ | Your service is safe on shared infrastructure | One badly behaved service can slow down others |
| 🧰 | It uses supported patterns and technologies | So CDP can keep supporting it |
| 🚨 | Your team is ready to run it in production | Because there's no operations team to catch problems |

> [!IMPORTANT]
> You must pass the review, and fix any actions it raises, **before your service takes live traffic**.

**Is it needed?** For almost every service. CDP always reviews your team's first service on CDP, and any new
public-facing service. Small changes to a service that has already passed, and some internal-only admin or reporting
services, may not need one. Ask the CDP team.

### How to prepare

1. **Early in development:** share the
   [PRR template](../assets/downloads/prr-template-v1.027.xlsx) with your
   technical lead, so the team builds towards it.
2. **Before booking:** your engineers can run the [PRR self-check](https://github.com/DEFRA/cdp-ai-skills/) against
   their code. It finds issues early, but doesn't replace the review.
3. **At least 2 weeks before go-live:** book the review in
   [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6). Include the service name, target
   go-live date, preferred review date, and whether the template is complete.

> [!TIP]
> Your team needs to be close to code complete before the review. Booking early still helps: CDP can raise concerns
> while there's time to fix them.

### What happens next

```mermaid
flowchart LR
    A["💬 Private Slack<br/>channel created"] --> B["⚠️ CDP flags<br/>early concerns"]
    B --> C["🔍 Review with<br/>your team"]
    C --> D["✏️ Agree<br/>actions"]
    D --> E["🏅 PRR badge<br/>in the Portal"]

    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class C,D fe
    class A,B,E platform
```

## Out-of-hours support

If your service is Tier 1 or Tier 2, arrange out-of-hours support with the CDP team **at least a month** before you
need it. Configuration and payment both take time.

> [!WARNING]
> You also need your own team's on-call rota in place. The CDP agreement only covers the platform. See
> [Costs](costs.md) for fees, and [Be on call out of hours](../engineers/operate/be-on-call.md) for the setup.

## Penetration testing

Your service needs a penetration test before **private beta** and before **public beta**, and usually once a year
after that. Check the frequency with your security representative.

| Test type | Who to ask |
| --- | --- |
| External test | Your security representative |
| Internal test (IT health check) | The CDP team |

For external tests, your security representative will point you to Defra's approved suppliers. For internal tests,
the CDP team will tell you who to contact.

> [!IMPORTANT]
> Tell the CDP team **before** any test starts. Testers usually need temporary VPN access, which CDP arranges.

## Custom web address

Every service gets an internal address by default. If your service needs a friendly address such as
`my-service.defra.gov.uk`, ask the CDP team to set up a vanity URL. It needs DNS changes outside CDP, so start early.

## On release day

Your team deploys to production from the CDP Portal whenever it's ready. CDP automatically creates a ServiceNow change
record for each production release. Follow your business area's change process as usual.

> [!WARNING]
> Releasing outside working hours? Arrange cover with CDP in advance. The out-of-hours engineer doesn't support
> releases.

## Full detail

- [Be on call out of hours](../engineers/operate/be-on-call.md): setting up PagerDuty and your rota
- [Put your service on the internet](../engineers/release/put-your-service-on-the-internet.md): vanity URLs
- [Deploy your service](../engineers/release/deploy.md#release-to-production): ServiceNow change records

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Pick the row for your role:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🏛️ [Architects](../architects/README.md) | [Service assessments](service-assessments.md) | 🏁 **[Finished: what's next](../architects/README.md#when-youve-finished)** |
| 👥 [Delivery Leads](../delivery-leads/README.md) | [Service assessments](service-assessments.md) | 🏁 **[Finished: what's next](../delivery-leads/README.md#when-youve-finished)** |
| 🛡️ [Security and Assurance](../security/README.md) | [Service assessments](service-assessments.md) | 🏁 **[Finished: what's next](../security/README.md#when-youve-finished)** |

🏠 [Start here](../README.md)

# ⛔ When the answer is no

Sooner or later, most teams ask CDP to make room for their design: their own database engine, their own network
rules, standing access for their database administrator. **CDP won't change for one service.** It changes when a need
is real for many teams, and then it changes for all of them. This page explains why, answers the requests the CDP
team hears most often, and shows how to ask for something new in a way that can succeed.

## Why CDP doesn't bend

CDP is a bargain. The platform takes the infrastructure decisions away from you, and in return it runs them for
you: patching, backups, certificates, networking, security controls, monitoring, and upgrades, for every service, on
one schedule. That only works because every service is built the same way.

**The decisions CDP takes away are the product.** They aren't gaps waiting for your team to fill. An architect who
wants to choose the network, the database engine, or the deployment pipeline is asking to take back the work CDP
exists to do, and to give up the support that comes with it.

An exception for one service is never small, because the platform has to carry it for as long as the service
exists:

| An exception means | And so |
| --- | --- |
| A second way of doing something | Every platform change has to be tested against it, for ever |
| Something only one team uses | Nobody else finds its problems first. Your service does, in production |
| A gap in the platform's automation | Someone has to do it by hand, which is slower and harder to audit |
| A different security posture | It has to be reviewed on its own, and it weakens the case for everyone else |
| A precedent | The next team asks for the same, and for something slightly different |

Service names show this in practice. A name can't change, because it's the key that links the repository,
addresses, certificates, IAM, pipelines, and dashboards. The CDP team won't rename a service by hand as a one-off,
because there's no tested way to do it safely. Instead, every service can have a
[vanity URL](../engineers/release/put-your-service-on-the-internet.md): one answer that works for everyone.

## How a need becomes part of CDP

```mermaid
flowchart TD
    N(["Your service needs something"]) --> B{"Is there a building block<br/>or pattern for it?"}
    B -- "Yes" --> U["Use it"]
    B -- "No" --> R{"Can you meet the need<br/>another way on CDP?"}
    R -- "Yes" --> D["Change the design"]
    R -- "No" --> A["Raise the need with the CDP team"]
    A --> M{"Do other teams<br/>need it too?"}
    M -- "Yes" --> P["Added for every team,<br/>on the roadmap"]
    M -- "No" --> F["Revisit the design, or whether<br/>CDP is the right home"]

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class N,B,R,M user
    class U,D,F fe
    class A,P platform
```

Most needs end at the first or second question. Recent additions show the last route working: PostgreSQL and generative AI through Bedrock both arrived as
**governed capabilities for every team**, with the same controls for all, not as one service's private arrangement.

## Common requests, and what to do instead

Each answer below is settled. Raising it again for a new service won't change it, so design with it from the start.

### Infrastructure

| "Can't we just…" | The answer | Do this instead |
| --- | --- | --- |
| …have our own AWS account, environment, or console access? | No. Every service shares the same five environments, and nobody gets console access | Design with the [building blocks](building-blocks.md). Developers use [CDP Terminal](../engineers/operate/inspect-data.md) to inspect resources |
| …use Kubernetes, Lambda, or a serverless design? | No. Services run as containers on ECS Fargate | Use a queue and a worker service for background work, and [scheduled jobs](../engineers/build/run-scheduled-jobs.md) inside a service |
| …configure our own network, load balancer, certificates, or proxy? | No. These are the same for every service | List every external domain in your design, so it can be added to the [proxy allow list](../engineers/build/call-services-outside-cdp.md) |
| …write our own firewall rules? | No. The firewall is the same for every public service | If it blocks a legitimate automated caller, the CDP team can allow its User-Agent. See [Put your service on the internet](../engineers/release/put-your-service-on-the-internet.md) |
| …run several containers, our own sidecar, or an ARM or Windows image? | No. One Linux x86 container per service | Split the work into separate services. See the [platform requirements](../engineers/platform-requirements.md) |

### Technology

| "Can't we just…" | The answer | Do this instead |
| --- | --- | --- |
| …use our team's preferred language or framework? | Only within the supported set. Node.js and .NET are the main path; Python and Java need permission | Start from a [template](../engineers/reference/templates.md). Anything else needs approval and gets less support |
| …deploy an off-the-shelf (COTS) product or a vendor's container? | No. CDP hosts software that Defra develops | Find the product another home. CDP isn't built to run it |
| …bring our own database engine, or a database extension? | No to an engine. Extensions are reviewed case by case | Use [MongoDB](../engineers/build/use-mongodb.md), or request [PostgreSQL](../engineers/build/use-postgresql.md) if it fits an approved use |
| …call an AI model from another region, or skip the guardrails? | No. Bedrock runs in London, with guardrails on every call | Design within the [AI building block](../engineers/build/use-ai-models.md) |

### Data

| "Can't we just…" | The answer | Do this instead |
| --- | --- | --- |
| …share a database between two services? | No. A database belongs to exactly one service | Share data through APIs or events. See [Design rules](design-rules.md) |
| …connect our reporting, BI, or analytics tool to the database? | No. A service's database isn't an integration point | Publish data through an API, or send events to a separate reporting store |
| …copy production data to a lower environment? | No. Personal data stays in production | Plan test data for every lower environment |
| …run our own backups, restores, or patching? | No. The platform runs these, and the CDP team carries out restores | Plan your recovery with the [restore process](../engineers/operate/inspect-data.md) |

### Access and operations

| "Can't we just…" | The answer | Do this instead |
| --- | --- | --- |
| …give our database administrator standing access to production? | No, for any role. Access is two hours, approved for a named person and a stated reason, and logged | Build an [admin service](../engineers/operate/inspect-data.md#build-an-admin-service-for-routine-work) for routine work. Use [break-glass access](../engineers/operate/inspect-data.md#get-emergency-access-to-production) for emergencies |
| …have a production database password, or a public database endpoint? | No. Credentials are short-lived and identity-based, and databases stay in the protected zone | Reach data through your own service's API |
| …hand the service to an operations team after go-live? | No. The team that builds a service runs it | See [Shared responsibility](../shared/shared-responsibility.md) |
| …have the CDP team do it by hand, just this once? | No. A manual change has no tested process behind it, and can't be repeated or audited | Ask for the need to be met properly, for everyone. See below |

## How to ask for something new

When the platform genuinely can't meet a need, raise it. CDP takes on new capabilities when several teams need them,
so a good request makes that case for you.

**Bring the need, not the solution.** "We must give partners a file every night" can lead to a design that works for
everyone. "We need an SFTP server" can only lead to yes or no.

| A request that can succeed | A request that won't |
| --- | --- |
| Describes the problem your users or service face | Names the product or setting you want |
| Shows you've checked the [building blocks](building-blocks.md) and [reference architectures](reference-architectures.md) | Skips straight to the exception |
| Names other teams or services with the same need | Is about one service only |
| Accepts that the answer may be a design change, or may take time | Needs a yes before your next deadline |

To raise one, start a conversation in
[#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6), or email
[cdpteam@defra.gov.uk](mailto:cdpteam@defra.gov.uk) if you're still deciding whether to use CDP. Ask whether
it's already on the CDP roadmap first: your need may already be planned. The CDP team updates the roadmap monthly,
for its drop-in sessions.

> [!IMPORTANT]
> **Raise needs early,** in discovery or alpha, not when you're preparing to go live. A capability that arrives for
> every team arrives gradually, and the [readiness review](../shared/going-live.md) checks your design against the
> platform as it is today.

## When CDP isn't the right home

The bargain suits most of Defra's digital services. It doesn't suit a design that needs bespoke infrastructure,
detailed control of the technology underneath, or a service that someone else will operate. That isn't a judgement
of the design. It's a sign the service belongs somewhere else, and the time to find out is before your team builds on
CDP, not after. See [What is CDP?](../shared/what-is-cdp.md) for what CDP is built for.

## Related

- [Design rules](design-rules.md): the constraints, and what each means for your design
- [Building blocks](building-blocks.md): every capability, and how to get it
- [Database red lines](../engineers/reference/database-red-lines.md): what you can't do with a database, and what to do instead

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Pick the row for your role:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🏛️ [Architects](README.md) | [Design rules](design-rules.md) | **[Reference architectures](reference-architectures.md)** |
| 👥 [Delivery Leads](../delivery-leads/README.md) | [Principles and trade-offs](../shared/principles.md) | **[Onboard your team](../delivery-leads/onboard-your-team.md)** |

🏠 [Start here](../README.md)

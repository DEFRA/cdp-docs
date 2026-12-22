<!-- cspell:ignore Sentinel -->

# 🔐 Security posture

How CDP protects the services it hosts and the data they hold, control by control. For each control, this page shows what
🟦 **CDP** does, what each 🟩 **Tenant** must do, and where the evidence is.

## How the protection fits together

A request from the internet passes through several layers before it reaches any data. Each layer is run by CDP, and
is the same for every service.

```mermaid
%%{init: {"themeVariables": {"fontSize": "18px"}, "flowchart": {"wrappingWidth": 400}}}%%
flowchart TB
    U(["👤 Internet user"]) --> E["<b>🛡️ Edge</b><br/>DDoS protection, web firewall, bot blocking"]
    E --> P["<b>🌐 Public zone</b><br/>Websites only. No databases"]
    P --> R["<b>🔒 Protected zone</b><br/>Services that hold data. No direct internet route"]
    R --> D[("<b>🗄️ Data</b><br/>UK only, encrypted, one database per service")]
    R -. "Outbound: blocked unless on the allow list" .-> X["<b>🌍 Outside systems</b>"]

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef be fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef data fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    classDef ext fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class U user
    class E platform
    class P fe
    class R be
    class D data
    class X ext
```

## Who's responsible, at a glance

| Marker | Means |
| --- | --- |
| 🟦 **CDP** | The CDP platform team, which runs the platform for every service |
| 🟩 **Tenant** | The team that builds and runs a particular service. CDP calls the teams it hosts tenants |

| Area | 🟦 CDP | 🟩 Tenant |
| --- | --- | --- |
| [Hosting and location](#hosting-and-location) | ✅ All of it | |
| [Network and perimeter](#network-and-perimeter) | ✅ Runs every control | Lists the outside systems its service calls |
| [Separation between services](#separation-between-services) | ✅ Enforces it | Designs within it |
| [Data protection](#data-protection) | Encrypts and locates data | ✅ Decides what data to collect and keep: the data controller |
| [Staff access to CDP](#staff-access-to-cdp) | Grants and removes access | ✅ Keeps its team list and clearances current |
| [Access to live data](#access-to-live-data) | ✅ Runs break-glass access | Builds admin features, so it rarely needs it |
| [Passwords and secrets](#passwords-and-secrets) | Stores them securely | ✅ Keeps them out of code |
| [Patching and maintenance](#patching-and-maintenance) | ✅ Patches the platform | Redeploys to pick up updates, and updates its own code's libraries |
| [Finding weaknesses](#finding-weaknesses) | Provides tools, and allows testing | ✅ Uses the tools, responds to unsafe libraries, arranges penetration tests, and fixes findings |
| [Logging and monitoring](#logging-and-monitoring) | Collects logs and feeds the security operations centre | ✅ Watches alerts, and keeps personal data out of logs |
| [Audit records](#audit-records) | Stores and passes them on | ✅ Decides what to record, and records it |
| [Backup and recovery](#backup-and-recovery) | ✅ Backs up and restores databases | Plans for data that isn't backed up |
| [Change control](#change-control) | Records every production release | ✅ Gets change approval |
| [Incidents](#incidents) | Purges leaked data from logs | ✅ Reports to the Defra security team, and fixes the cause |
| [Approvals and compliance](#approvals-and-compliance) | Approvals for the platform | ✅ Approvals for its service |

## Hosting and location

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Hosts everything on Amazon Web Services (AWS) in its **London region** only, spread across **three availability zones**. Each zone is one or more physically separate data centres with its own power, cooling, and network, so the platform keeps running if a whole data centre fails |
| 🟦 **CDP** | Keeps each environment in its own AWS account, separate from the others. There are five: `dev`, `test`, `perf-test`, `ext-test`, and `prod` |
| 🟦 **CDP** | Defines every part of the platform as code, reviewed in GitHub and applied automatically. Nothing is changed by hand, and every change is tested in lower environments first |
| 🟦 **CDP** | Gives AWS console access to platform engineers only. Tenant teams have no AWS credentials or console access |
| 🟦 **CDP** | Requires **every CDP platform engineer to hold Security Check (SC) clearance** |

📎 **Evidence:** [How CDP works](../shared/how-cdp-works.md).

## Network and perimeter

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | **DDoS protection:** AWS Shield Standard on every account, against network floods |
| 🟦 **CDP** | **Web firewall:** an AWS web application firewall on every load balancer. Public websites use AWS's managed rules for common attacks and known bad inputs |
| 🟦 **CDP** | **Bot blocking:** automated traffic to public websites is blocked, unless the CDP team allows a named legitimate client |
| 🟦 **CDP** | **Rate limits:** on every service, and on every API gateway |
| 🟦 **CDP** | **Two zones:** websites sit in a **public zone** that can't hold databases. Services that hold data sit in a **protected zone** with no direct route from the internet |
| 🟦 **CDP** | **Outbound traffic:** every call to a system outside CDP goes through a proxy, and is **blocked unless that system is on the service's allow list**. Every outbound call is logged |
| 🟦 **CDP** | **Encryption in transit:** all traffic is encrypted, with certificates renewed automatically |
| 🟦 **CDP** | **Staff access:** CDP's internal tools are reached from the Defra network, or through a VPN that needs multi-factor authentication |
| 🟩 **Tenant** | Lists every outside system its service calls, so each can be added to the allow list, and chooses whether its API needs callers to authenticate |

📎 **Evidence:** [Put your service on the internet](../engineers/release/put-your-service-on-the-internet.md#the-web-application-firewall),
[Call services outside CDP](../engineers/build/call-services-outside-cdp.md),
[Limits](../engineers/reference/limits.md#rate-limits).

## Separation between services

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Gives every service its own database, and lets no other service read or write it |
| 🟦 **CDP** | Gives every service its own identity, which controls exactly which resources it can use |
| 🟦 **CDP** | Gives every service its own password store. Secrets can't be shared between services |
| 🟦 **CDP** | Keeps environments apart: services in one environment can't talk to another environment |
| 🟩 **Tenant** | Shares data with other services only through defined interfaces, such as APIs and messages |

📎 **Evidence:** [Design rules](../architects/design-rules.md).

## Data protection

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Stores personal data in **UK AWS regions only** |
| 🟦 **CDP** | **Encrypts all data**, at rest and in transit |
| 🟦 **CDP** | Allows personal data in **production only**. Other environments use test or anonymised data, unless the data controller agrees otherwise |
| 🟦 **CDP** | Handles data classified **OFFICIAL** or **OFFICIAL-SENSITIVE**, unless the data controller specifies otherwise |
| 🟦 **CDP** | Helps the tenant team find data for subject access, rectification, and erasure requests |
| 🟦 **CDP** | When a service ends, securely deletes its personal data or returns it to the data controller, with a certificate of deletion |
| 🟩 **Tenant** | Acts as the **data controller**. It decides what personal data to collect, why, and how long to keep it, completes the data protection impact assessment, and handles data subject requests |

📎 **Evidence:** [Data protection statement](data-protection-statement.md).
It sets out alignment with UK GDPR, the Data Protection Act 2018, and the Cabinet Office Security Policy Framework,
and can be cited directly.

## Staff access to CDP

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Signs everyone in with their Defra Microsoft account. Anyone on the Defra network can view the CDP Portal, but only people the CDP team adds can create or deploy services |
| 🟦 **CDP** | Limits each person to their own team's services: only its tenant team can deploy or change it, or see its secrets |
| 🟦 **CDP** | Disables any Portal account that hasn't signed in for **20 days**. Its owner must ask the CDP team to re-enable it |
| 🟩 **Tenant** | Keeps its team membership current, removes leavers, and makes sure people hold the security clearance their work needs. Access to the code also needs membership of Defra's GitHub organisation, which Defra's principal developers manage |

📎 **Evidence:** [Onboard your team](../delivery-leads/onboard-your-team.md).

## Access to live data

Nobody has standing access to production data: not developers, not database administrators, and no other role. Access is by **break-glass** only.

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Grants break-glass access only for a **live incident** with no other way to fix it in time, never for routine work |
| 🟦 **CDP** | Requires **Security Check (SC) clearance**, and approval of the reason by the service owner. The CDP team reviews each request and Defra approves it |
| 🟦 **CDP** | Limits access to **two hours**, then removes it automatically. Access covers only that team's own production resources |
| 🟦 **CDP** | **Logs** each request and session: who asked, who approved, why, and when. These records are kept for **seven years** |
| 🟩 **Tenant** | Builds admin features for routine work, such as correcting records or running reports, so it doesn't need direct access. After any break-glass session, it writes up what it did |

📎 **Evidence:** [Inspect and fix data](../engineers/operate/inspect-data.md#get-emergency-access-to-production),
[Shared responsibility](../shared/shared-responsibility.md).

## Passwords and secrets

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Stores each service's passwords and keys in AWS Secrets Manager, and gives them to the service only as it starts |
| 🟦 **CDP** | Uses short-lived credentials tied to each service's identity wherever it can, such as for PostgreSQL databases and calls between systems, so there's no stored password to steal |
| 🟩 **Tenant** | Never puts secrets in its code, which is public, and rotates any secret that leaks |

📎 **Evidence:** [Configure your service](../engineers/build/configure-your-service.md).

## Patching and maintenance

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Keeps the platform patched on a published schedule, mostly automatically |
| 🟩 **Tenant** | Redeploys its service regularly, because the add-ons beside each service only update when it does. It also keeps the libraries in its own code up to date |

CDP's patching schedule:

| Component | How often |
| --- | --- |
| Public certificates | Renewed automatically, 60 days before expiry |
| Private certificates | Renewed automatically, 90 days before expiry |
| Web proxy and outbound proxy | Weekly |
| Server images | Every 60 days |
| Databases and Redis | As patches are released |
| Encryption and logging add-ons that run beside each service | Weekly or monthly |

📎 **Evidence:** the schedule above, and [How CDP works](../shared/how-cdp-works.md).

## Finding weaknesses

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Records a **software bill of materials** (SBOM) every time it builds a service: a list of every software library inside it. Provides **Dependency Explorer** in the CDP Portal to search them, by library and version |
| 🟦 **CDP** | Offers SonarCloud code analysis, which teams can switch on |
| 🟦 **CDP** | Scans every CDP account with **AWS Config** compliance packs, against two security standards: **CIS Level 1** and **NIST 800-53** |
| 🟦 **CDP** | Arranges access for penetration testers, and has the platform itself tested through IT Health Checks. Platform test reports are kept for 12 months |
| 🟩 **Tenant** | Keeps its own libraries up to date. When a library is found to be unsafe, uses Dependency Explorer to check whether its services contain it, then updates it and redeploys. CDP doesn't do this for tenants |
| 🟩 **Tenant** | Arranges a **penetration test before private beta and before public beta**, and usually once a year after that, either an internal IT Health Check or one by a company on Defra's approved list. It tells the CDP team first, and fixes what the test finds |

📎 **Evidence:** [Scan your code](../engineers/test/scan-your-code.md),
[Going live](../shared/going-live.md) (penetration testing section).

## Logging and monitoring

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Collects every service's logs. They're searchable for **6 weeks**, then archived indefinitely |
| 🟦 **CDP** | Keeps firewall logs indefinitely. Viewing them needs security approval |
| 🟦 **CDP** | Sends platform and network logs to Defra's **security operations centre (SOC)** |
| 🟦 **CDP** | Masks known sensitive fields in logs, as a safety net |
| 🟦 **CDP** | Provides dashboards and alerts for every service from the day it's created |
| 🟩 **Tenant** | **Keeps personal data out of its logs.** Logs are visible across Defra, and masking is only a last resort |
| 🟩 **Tenant** | Watches its alerts and responds to problems, including in production |

📎 **Evidence:** [Use logs](../engineers/operate/logs.md#how-long-logs-are-kept),
[Use metrics and alerts](../engineers/operate/metrics-and-alerts.md).

## Audit records

Audit records are separate from ordinary logs, and are for security and fraud monitoring.

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Stores each service's audit events in a protected store, from which the SOC copies them, read-only, into Microsoft Sentinel |
| 🟩 **Tenant** | Decides which events to record, with the SOC, and records them. CDP can't record business events for a service |

📎 **Evidence:** [Record audit events](../engineers/operate/audit-events.md).

## Backup and recovery

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Backs up every database automatically, keeps copies outside CDP's own accounts, and carries out restores |
| 🟩 **Tenant** | Keeps only short-lived data in Redis, decides how much data loss its service can accept, and plans for it |

CDP's backups:

| Data | Backups | Kept for | Copy held elsewhere |
| --- | --- | --- | --- |
| MongoDB | Hourly, plus daily snapshots | 30 days hourly, 90 days daily | ✅ Daily snapshots |
| PostgreSQL | Restore to any point, plus daily snapshots | 90 days daily | ✅ Daily snapshots |
| Redis | None | | ❌ |

📎 **Evidence:** [Inspect and fix data](../engineers/operate/inspect-data.md#get-data-back-after-a-loss),
[Use logs](../engineers/operate/logs.md#how-long-logs-are-kept).

## Change control

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Records every production release automatically as a change in ServiceNow |
| 🟩 **Tenant** | Gets any change approval its business area requires **before** releasing. CDP doesn't stop a release, so the ServiceNow record is an audit trail, not an approval |

📎 **Evidence:** [Deploy your service](../engineers/release/deploy.md).

## Incidents

| Incident | What happens |
| --- | --- |
| **Personal data found in logs** | The tenant team tells the CDP team, without sharing the data. The CDP team opens a private channel, the team stops the logging, and the CDP team purges the logs. The team reports it to [security.team@defra.gov.uk](mailto:security.team@defra.gov.uk) |
| **A password or key leaks** | The tenant team replaces it at once, and reports it to the Defra security team |
| **A service harms the platform** | The CDP team can pause it until it's fixed |

**Evidence:** [Use logs](../engineers/operate/logs.md#if-personal-data-reaches-your-logs),
[Troubleshoot](../engineers/operate/troubleshoot.md#a-secret-has-leaked).

## Approvals and compliance

| Who | What they do |
| --- | --- |
| 🟦 **CDP** | Gets security and architecture approval for every platform feature, and reviews each service before private beta, in the **platform readiness review**. CDP is approved to host **Tier 1** services, Defra's most critical |
| 🟩 **Tenant** | Gets security and architecture approval for its own service, passes its service assessment, and keeps its team's clearances current |

📎 **Evidence:** [Going live](../shared/going-live.md), [Service assessments](../shared/service-assessments.md).

## Related

- [Assurance questions](assurance-questions.md): these controls as answers to questionnaire questions
- [Jargon buster](jargon-buster.md): plain-English meanings for the terms on this page

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Your next page:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🛡️ [Security and Assurance](README.md) | [Shared responsibility](../shared/shared-responsibility.md) | **[Assurance questions](assurance-questions.md)** |

🏠 [Start here](../README.md)

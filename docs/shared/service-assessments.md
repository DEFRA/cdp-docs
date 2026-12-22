# 🏅 Service assessments

Defra services are assessed against the 14 points of the
[GOV.UK Service Standard](https://www.gov.uk/service-manual/service-standard), plus a 15th point Defra adds on
sustainability. Building on CDP doesn't pass an assessment for you, but it provides much of the evidence for several
points. This page shows, point by point, **what you can cite from CDP, and what your team must still show itself.**

> [!IMPORTANT]
> **Every answer has two layers.** CDP provides the platform layer: the evidence below. Your team provides the
> service layer: how you work, what you decided, and why. Assessors want both. Claiming the platform's work as your
> own, or leaving out your own, weakens your case.

## At a glance

| Point | What CDP gives you to cite | What your team must show |
| --- | --- | --- |
| [8. Iterate and improve frequently](#8-iterate-and-improve-frequently) | Release pipelines, a controlled path to production, `ext-test` for external testing, prototypes, monitoring | Your research, how you decide what to change, and how you act on feedback after go-live |
| [9. Create a secure service which protects users' privacy](#9-create-a-secure-service-which-protects-users-privacy) | Zone separation, encryption, no standing access to live data, secret storage, firewall, scanning, audit records | Your data protection impact assessment, what data you collect and keep, no personal data in logs, clearances and approvals |
| [11. Choose the right tools and technology](#11-choose-the-right-tools-and-technology) | A supported, patched technology stack, and governed routes to new technology such as PostgreSQL and AI | Why CDP suits your service, and the choices you made within it |
| [12. Make new source code open](#12-make-new-source-code-open) | Repositories created public, and secrets kept out of code | That your repositories are public, with a documented reason for any that aren't |
| [13. Use and contribute to open standards, common components and patterns](#13-use-and-contribute-to-open-standards-common-components-and-patterns) | A shared platform built on open standards, with common components such as Defra ID and CDP Uploader | That you reused them rather than building your own, and raised common needs with the CDP team |
| [14. Operate a reliable service](#14-operate-a-reliable-service) | Releases without downtime, multiple instances, monitoring and default alerts, backups, out-of-hours support | That you watch your service, respond to incidents, have tested your recovery plans, and keep dependencies current |
| [15. Deliver a sustainable service (Defra)](#15-deliver-a-sustainable-service) | A shared platform that avoids duplicated, idle infrastructure, on AWS | How you size, scale, and switch off your service, and the trade-offs you made |

The other points, such as understanding users, accessibility, and the team, are about how your team works. The CDP
documentation doesn't cover them.

## 8. Iterate and improve frequently

CDP removes the friction from releasing often, so your decisions, not the mechanics, set the pace.

**Cite from CDP:**

- Every push builds and publishes a new version. You deploy through the CDP Portal, and the same release path carries
  a change from `dev` to `prod`. See [Deploy your service](../engineers/release/deploy.md).
- There's no technical gate on deploying, even to production. Lower environments can deploy new versions
  automatically.
- `ext-test` lets you test with external organisations before a change reaches live users. See
  [Environments](how-cdp-works.md#environments).
- The GOV.UK Prototype Kit template lets you test ideas before building them. See
  [Build a prototype](../engineers/build/build-a-prototype.md).
- Logs, metrics, and dashboards show how the live service behaves. See [Use logs](../engineers/operate/logs.md).

**Show yourself:** how you run research, decide what to change and in what order, act on feedback and data, and keep
improving after go-live.

## 9. Create a secure service which protects users' privacy

CDP supports this point more than any other, because so much of it is built into the platform. Your team is still the
**data controller** for the personal data your service handles.

**Cite from CDP:**

- **Separation and encryption:** public and protected zones keep data away from the internet. Data is held in UK AWS
  regions, encrypted at rest and in transit, and each service's database is its own. See
  [How CDP works](how-cdp-works.md).
- **Access to data:** nobody has standing access to production. Emergency access lasts two hours, needs clearance, and
  is logged. See [Inspect and fix data](../engineers/operate/inspect-data.md#get-emergency-access-to-production).
- **Credentials:** secrets are stored per service and injected at runtime, never in code. Services use short-lived,
  identity-based credentials. See [Configure your service](../engineers/build/configure-your-service.md) and
  [Call other CDP services](../engineers/build/call-other-cdp-services.md).
- **Sign-in:** Defra ID and Entra ID for users. See [Sign in users](../engineers/build/sign-in-users.md).
- **Personal data:** the log pipeline masks known sensitive fields as a safety net, and a separate, restricted audit
  channel keeps records for seven years. See [Use logs](../engineers/operate/logs.md#keep-personal-data-out-of-your-logs)
  and [Record audit events](../engineers/operate/audit-events.md).
- **The perimeter:** a web application firewall, rate limits, an outbound proxy with an allow list, and virus-scanned
  uploads. See [Put your service on the internet](../engineers/release/put-your-service-on-the-internet.md) and
  [Accept file uploads](../engineers/build/accept-file-uploads.md).
- **Finding weaknesses:** SonarCloud analysis and Dependency Explorer for your team to use, IT Health Checks of the
  platform itself, and routine platform patching. Your team keeps its own libraries up to date, and arranges its own
  penetration tests. See [Scan your code](../engineers/test/scan-your-code.md) and [Going live](going-live.md) for penetration testing.
- **Compliance:** the [data protection statement](../security/data-protection-statement.md)
  covers UK GDPR, the Data Protection Act 2018, OFFICIAL and OFFICIAL-SENSITIVE data, data subject requests, and
  deletion when a service ends. You can cite it directly.

**Show yourself:** your data protection impact assessment, what personal data you collect and how long you keep it,
that you never log personal data, your own secure coding and testing, and the clearances and approvals your service
needs.

## 11. Choose the right tools and technology

Choosing CDP is itself a point 11 decision: you accept the platform's opinions in return for a supported foundation
you don't have to build or run. See [Principles and trade-offs](principles.md).

**Cite from CDP:**

- Supported templates and a maintained technology stack. See [Templates and libraries](../engineers/reference/templates.md).
- New technology arrives through governed routes, such as [PostgreSQL](../engineers/build/use-postgresql.md) by
  approval and [AI models](../engineers/build/use-ai-models.md) with guardrails, rather than each team adopting it
  alone.
- CDP patches base images and infrastructure, and upgrades the technology it provides, on its own schedule. Dependency
  Explorer shows what every service uses.

**Show yourself:** why CDP suits your service, honestly including what you give up, and the technology choices you
made inside your service.

## 12. Make new source code open

**Cite from CDP:**

- CDP creates every service's repositories **public**, so new code is open from the start.
- Secrets and environment settings live outside the code. See
  [Configure your service](../engineers/build/configure-your-service.md), and
  [Troubleshoot](../engineers/operate/troubleshoot.md) for what to do if a secret is committed.

**Show yourself:** that your repositories are public, that any private repository has a documented reason that fits
the [GOV.UK guidance](https://www.gov.uk/service-manual/technology/making-source-code-open-and-reusable), agreed with
the CDP team, and that no credentials are in your code.

## 13. Use and contribute to open standards, common components and patterns

CDP is itself a common component: the foundations every service needs are built once and shared.

**Cite from CDP:**

- Open standards and open-source technology: containers, PostgreSQL, Redis, MongoDB, Elastic Common Schema logs, REST
  APIs, and OpenID Connect.
- GOV.UK Frontend and the Prototype Kit in the templates.
- Shared components and patterns: CDP Uploader, Defra ID, service-to-service authentication, structured logging, and
  monitoring. See [Building blocks](../architects/building-blocks.md).
- Needs that many teams share become platform features for everyone. See
  [When the answer is no](../architects/when-the-answer-is-no.md#how-to-ask-for-something-new).

**Show yourself:** that you reused these rather than building your own, that your frontend uses the GOV.UK Design
System, that your code is open, and that you raised common needs with the CDP team rather than solving them privately.

## 14. Operate a reliable service

**Cite from CDP:**

- Resilient, managed AWS infrastructure. Rolling deployments release without downtime, and you can run several
  instances. See [Deploy your service](../engineers/release/deploy.md).
- Logs, dashboards, and default alerts from the day a service is created. See
  [Use metrics and alerts](../engineers/operate/metrics-and-alerts.md).
- Out-of-hours support for Tier 1 and Tier 2 services, by agreement and at a cost, with PagerDuty. See
  [Costs](costs.md).
- Backups, with off-site copies, and restores carried out by the CDP team. See
  [Inspect and fix data](../engineers/operate/inspect-data.md).
- Dependency Explorer, to find vulnerable or out-of-date dependencies. See
  [Scan your code](../engineers/test/scan-your-code.md).

**Show yourself:** that you watch your service and know what normal looks like, have on-call arrangements that suit
how critical it is, have thought through and tested your recovery expectations, and keep your dependencies current.

> [!CAUTION]
> Restoring a database to a point in time can take a long time. Don't present it as your way to roll back a release.

## 15. Deliver a sustainable service

Defra adds this point because it exists to protect the natural environment. You capture your approach in a
**sustainability statement**, using the template and Greener Service Principles in the
[Defra digital service manual](https://digital.defra.gov.uk/sustainability).

**Cite from CDP:**

- A shared, multi-tenant platform: networking, logging, pipelines, and shared services are built once, and services
  share capacity at far higher use than one team could reach alone. Choosing CDP is your biggest sustainability
  decision.
- Hosting on AWS in UK regions, under AWS's own decarbonisation commitments. Cite the current figures from AWS.
- Carbon reporting today is for the whole platform, not each service. Your service's costs are the best proxy for
  its footprint until that improves.

**Show yourself:** what you control, which also cuts your costs:

- Size your service to its real load, not an imagined peak. See [Limits](../engineers/reference/limits.md).
- Let it scale with demand.
- Turn off what you don't use: undeploy idle services, and let PostgreSQL scale to zero in lower environments.
- Write efficient code and queries.
- Use your dashboards to see how hard your service works.
- Keep only the data you need, for as long as you need it.

## Related

- [Going live](going-live.md): the platform readiness review, which is separate from your service assessment
- [Shared responsibility](shared-responsibility.md): what CDP does, and what your team does
- [GOV.UK Service Standard](https://www.gov.uk/service-manual/service-standard): the authoritative wording of each point

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Pick the row for your role:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🏛️ [Architects](../architects/README.md) | [Architecture checklist](../architects/architecture-checklist.md) | **[Going live](going-live.md)** |
| 👥 [Delivery Leads](../delivery-leads/README.md) | [Costs](costs.md) | **[Going live](going-live.md)** |
| 🛡️ [Security and Assurance](../security/README.md) | [Assurance questions](../security/assurance-questions.md) | **[Going live](going-live.md)** |

🏠 [Start here](../README.md)

<!-- cspell:ignore CCoE Sentinel -->

# 📋 Assurance questions

Ready answers to the questions security and assurance questionnaires usually ask about a service hosted on CDP. Copy
the answers you need into your questionnaire.

**Who answers** tells you where the answer comes from:

| Who answers | Means |
| --- | --- |
| 🟦 **CDP** | The answer is the same for every service on CDP. You can use it as written |
| 🟦🟩 **Both** | CDP's part is written here. Ask the tenant team for the rest |
| 🟩 **Tenant** | Only the team that builds and runs the service can answer. Send them the question |

> [!TIP]
> **Download these answers as a spreadsheet:** [assurance-questions.csv](assurance-questions.csv). It has the same
> rows, with the area of each question in its own column, so you can sort, filter, and paste them into your own
> template.

<!-- -->

> [!NOTE]
> These answers describe the platform as documented today. CDP keeps improving, so for a formal submission, check
> anything critical with the CDP team at [cdpteam@defra.gov.uk](mailto:cdpteam@defra.gov.uk). The detail behind each
> answer is in [Security posture](security-posture.md).

## Hosting and data location

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| H1 | Where is the service hosted? | On Defra's Core Delivery Platform (CDP), which runs on Amazon Web Services (AWS) in the London region (`eu-west-2`), across three availability zones, each made up of one or more separate data centres | 🟦 CDP |
| H2 | Is data stored outside the UK? | No. Personal data is stored in UK AWS regions only | 🟦 CDP |
| H3 | Who is the hosting provider? | AWS, under Defra's own AWS accounts. CDP is built and run by Defra's CDP platform team | 🟦 CDP |
| H4 | Is the hosting shared with other services? | Yes. CDP is a shared platform, but each service has its own database, identity, and secret store, and no service can reach another's data | 🟦 CDP |
| H5 | Are environments separated? | Yes. Each environment (`dev`, `test`, `perf-test`, `ext-test`, `prod`) is a separate AWS account and network | 🟦 CDP |
| H6 | How is the infrastructure built and changed? | Entirely as code, reviewed in GitHub and applied automatically. Nothing is changed by hand, and changes are tested in non-production environments first | 🟦 CDP |

## Data protection

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| D1 | Who is the data controller? | The service's owning team and business area. CDP processes data on the controller's behalf | 🟩 Tenant |
| D2 | What personal data does the service collect, and why? | Only the tenant team can say. It should be in the data protection impact assessment | 🟩 Tenant |
| D3 | Has a data protection impact assessment been done? | Only the tenant team can say | 🟩 Tenant |
| D4 | Is personal data used in test environments? | No. Personal data is allowed in production only. Other environments use test or anonymised data, unless the data controller agrees otherwise | 🟦🟩 Both |
| D5 | What data classification can the platform handle? | OFFICIAL and OFFICIAL-SENSITIVE | 🟦 CDP |
| D6 | How long is the service's data kept? | The tenant team sets and enforces its retention periods. CDP's log and backup retention is in L3 and B2 | 🟦🟩 Both |
| D7 | How are data subject requests handled? | The tenant team handles them as controller. CDP helps find the data when needed | 🟦🟩 Both |
| D8 | What happens to data when the service ends? | CDP securely deletes personal data or returns it to the controller in a machine-readable format, with a certificate of deletion | 🟦 CDP |
| D9 | Which laws and policies does the platform align to? | UK GDPR, the Data Protection Act 2018, and the Cabinet Office Security Policy Framework | 🟦 CDP |

## Encryption

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| E1 | Is data encrypted at rest? | Yes, all data | 🟦 CDP |
| E2 | Is data encrypted in transit? | Yes, all traffic. Certificates are renewed automatically | 🟦 CDP |
| E3 | How are passwords and keys stored? | In AWS Secrets Manager, one store per service, given to the service only as it starts. They're never stored in code | 🟦🟩 Both |

## Access control

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| A1 | How do staff sign in to the platform? | With their Defra Microsoft account. The VPN, for people not on a Defra device, needs multi-factor authentication | 🟦 CDP |
| A2 | Who can deploy or change the service? | Only members of the tenant team, as recorded in the CDP Portal | 🟦 CDP |
| A3 | Who manages the team's membership, and removes leavers? | The tenant team, with the CDP team adding people to CDP | 🟦🟩 Both |
| A4 | Do developers have access to the cloud console? | No. Only CDP platform engineers have AWS console access | 🟦 CDP |
| A5 | Do staff need security clearance? | Security Check (SC) clearance is needed for any access to production data. Teams must hold the clearance Defra requires for their work | 🟦🟩 Both |
| A6 | How do users sign in to the service? | Usually Defra ID for the public, or Microsoft Entra ID for staff. The tenant team chooses and configures it | 🟩 Tenant |
| A7 | How do other systems authenticate to the service's API? | With client credentials issued per calling system, or without authentication if the team chooses. The team decides | 🟩 Tenant |
| A8 | Are the people who run the platform security cleared? | Yes. Every CDP platform engineer holds Security Check (SC) clearance | 🟦 CDP |
| A9 | Are unused accounts disabled? | Yes. A CDP Portal account that hasn't signed in for 20 days is disabled automatically, and can only be re-enabled by the CDP team on request | 🟦 CDP |

## Privileged access

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| P1 | Does anyone have standing access to production data? | No one, in any role, including database administrators | 🟦 CDP |
| P2 | How is emergency access to production granted? | Through break-glass access, for live incidents only. It needs SC clearance, approval of the reason by the service owner, review by the CDP team, and Defra's approval | 🟦 CDP |
| P3 | How long does emergency access last? | Two hours at most, then it's removed automatically. Longer needs a new approval | 🟦 CDP |
| P4 | Is privileged access logged? | Yes. Who asked, who approved, why, when, and what was done. Records are kept for seven years | 🟦 CDP |
| P5 | How is routine data correction done? | Through admin features the tenant team builds into its service, with their own sign-in and audit | 🟩 Tenant |

## Network security

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| N1 | Is there DDoS protection? | Yes. AWS Shield Standard on every account | 🟦 CDP |
| N2 | Is there a web application firewall? | Yes, on every load balancer, using AWS managed rules for common attacks and known bad inputs | 🟦 CDP |
| N3 | Is automated bot traffic blocked? | Yes, on public websites. The CDP team can allow named legitimate clients | 🟦 CDP |
| N4 | Are there rate limits? | Yes, on every service and every API gateway | 🟦 CDP |
| N5 | Can databases be reached from the internet? | No. Data is held only in a protected zone with no direct internet route | 🟦 CDP |
| N6 | Is outbound traffic controlled? | Yes. All outbound traffic goes through a proxy, and is blocked unless the destination is on the service's allow list. Every outbound call is logged | 🟦 CDP |
| N7 | Which outside systems does the service send data to? | Only the tenant team can say. They're the entries on its allow list | 🟩 Tenant |

## Vulnerability and patch management

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| V1 | How is the platform patched? | On a published schedule, mostly automatically: proxies weekly, server images every 60 days, databases as patches are released, certificates before expiry | 🟦 CDP |
| V2 | How are the service's own libraries kept up to date? | The tenant team is responsible for keeping them up to date, and redeploying. CDP doesn't update them. Ask the team how often they check, and whether they use Dependency Explorer or automated update tools | 🟩 Tenant |
| V3 | Does the service pick up platform updates? | Add-ons that run beside each service update when the team redeploys, so teams should redeploy regularly | 🟩 Tenant |
| V4 | Is code scanned for vulnerabilities? | SonarCloud analysis is available for teams to switch on. Ask the tenant team whether they use it | 🟦🟩 Both |
| V5 | Is the platform checked against security standards? | AWS Config compliance packs scan every CDP account against CIS Level 1 and NIST 800-53 | 🟦 CDP |
| V6 | Has the service been penetration tested? | It must be, before private beta and before public beta, and usually yearly after that. Ask the team for the latest report and fixes | 🟩 Tenant |
| V7 | Is the platform itself tested? | Yes, through IT Health Checks. Reports are kept for 12 months | 🟦 CDP |
| V8 | Is the source code public? | Yes, by default, as the Service Standard expects. Secrets are never stored in code | 🟦🟩 Both |
| V9 | Is there a software bill of materials (SBOM), and can you find which services use a vulnerable component? | Yes. CDP records an SBOM for every build of every service. Dependency Explorer searches them by library and version, and can filter to what's running in production | 🟦 CDP |
| V10 | How would a supply-chain attack, such as a compromised library, be handled? | By the tenant team. It's responsible for finding whether its services contain the library, using Dependency Explorer, then updating or removing it and redeploying. CDP provides the tool, but doesn't find, update, or redeploy affected services. Ask the team how quickly they'd act | 🟩 Tenant |

## Logging, monitoring, and audit

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| L1 | Are logs collected? | Yes, from every service, automatically | 🟦 CDP |
| L2 | Who can see the logs? | Operational logs are visible across Defra for troubleshooting, so they must not contain personal data | 🟦🟩 Both |
| L3 | How long are logs kept? | Searchable for 6 weeks, then archived indefinitely. Firewall logs are archived indefinitely, and viewing them needs security approval | 🟦 CDP |
| L4 | How is personal data kept out of logs? | The tenant team must not log it. CDP masks known sensitive fields as a safety net | 🟦🟩 Both |
| L5 | Are security events sent to a security operations centre? | Yes. Platform and network logs, and each service's audit events, go to Defra's SOC, which uses Microsoft Sentinel | 🟦 CDP |
| L6 | Which business events are audited? | The tenant team decides, with the SOC, and records them | 🟩 Tenant |
| L7 | Is the service monitored, and who responds to alerts? | CDP provides dashboards and default alerts. The tenant team watches them and responds, including out of hours if agreed | 🟦🟩 Both |

## Backup, recovery, and continuity

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| B1 | Is data backed up? | Yes. MongoDB and PostgreSQL databases are backed up automatically. Redis, used for short-lived data, isn't | 🟦 CDP |
| B2 | How long are backups kept? | MongoDB: hourly for 30 days, daily for 90 days. PostgreSQL: daily for 90 days, with restore to a point in time | 🟦 CDP |
| B3 | Are backups held off-site? | Yes. Daily backups are copied to a separate Defra account run by the Cloud Centre of Excellence (CCoE) | 🟦 CDP |
| B4 | Who restores data? | The CDP team, on request | 🟦 CDP |
| B5 | Is the platform resilient to a data centre failure? | Yes. It runs across three AWS availability zones in London, each one or more physically separate data centres with its own power and network | 🟦 CDP |
| B6 | What are the service's recovery targets? | The tenant team sets them, and decides how many copies of the service to run | 🟩 Tenant |
| B7 | Is out-of-hours support available? | For Tier 1 and Tier 2 services, by agreement and at a cost. The team must provide its own on-call engineers | 🟦🟩 Both |

## Change and incident management

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| C1 | How are changes to the service approved? | The tenant team follows its business area's change process. CDP doesn't block releases | 🟩 Tenant |
| C2 | Are production releases recorded? | Yes. Every production release creates a ServiceNow change record automatically, for audit | 🟦 CDP |
| C3 | What happens if personal data appears in logs? | The team stops the logging, the CDP team purges the logs, and the team reports it to the Defra security team | 🟦🟩 Both |
| C4 | What happens if a password or key leaks? | The team replaces it at once and reports it to the Defra security team | 🟩 Tenant |
| C5 | Who do we report a security incident to? | [security.team@defra.gov.uk](mailto:security.team@defra.gov.uk), and the CDP team | 🟦🟩 Both |

## Approvals

| ID | Question | Answer | Who answers |
| --- | --- | --- | --- |
| G1 | Is the platform approved for critical services? | Yes. CDP is approved to host Tier 1 services, Defra's most critical | 🟦 CDP |
| G2 | Who approves the platform's security? | The CDP team gets security and architecture approval for every platform feature | 🟦 CDP |
| G3 | Who approves the service's security? | The tenant team gets security and architecture approval for its service | 🟩 Tenant |
| G4 | Is the service reviewed before it goes live? | Yes. The CDP team runs a platform readiness review before private beta. The service also goes through its service assessment | 🟦🟩 Both |

## Related

- [Security posture](security-posture.md): the detail and evidence behind each answer
- [Jargon buster](jargon-buster.md): plain-English meanings for the terms in these answers
- [Service assessments](../onboarding/service-assessments.md): Service Standard point 9, security and privacy

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Your next page:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🛡️ [Security and Assurance](README.md) | [Security posture](security-posture.md) | **[Service assessments](../onboarding/service-assessments.md)** |

🏠 [Start here](../README.md)

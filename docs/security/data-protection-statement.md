<!-- cspell:ignore DPIA -->

# 🔏 Data protection statement

This is CDP's statement of how it handles personal data for the services it hosts. You can cite it in a data
protection impact assessment (DPIA), a security questionnaire, or a service assessment.

Each tenant team is the **data controller** for its own service. CDP processes personal data on the team's behalf,
and the commitments below are what it provides.

## How data is stored and processed

- Personal data is stored in UK-based AWS regions only.
- Personal data is only processed and stored in the production environment.
- All data is encrypted at rest and in transit.
- Processing is limited to what's needed to run tenant services, such as storage, retrieval, indexing, and analysis.
- Non-production environments use test or anonymised data, unless the data controller has agreed otherwise.

What the platform provides is described in [How CDP works](../onboarding/how-cdp-works.md).

## Access controls and security

- Access to personal data is governed by AWS IAM roles that grant the least privilege needed.
- Emergency (break-glass) access to production is restricted to people with valid UK Government Security Check (SC)
  clearance, with the intent explicitly approved by a team or service owner. It lasts at most **2 hours**, and is
  fully logged.
- Logs and monitoring are collected through AWS CloudTrail, OpenSearch, and other monitoring tools, and feed into
  Defra's central security operations where applicable.

## Retention of logs and records

| Record | Kept for |
| --- | --- |
| Application logs | See [How long logs are kept](../build/operate/logs.md#how-long-logs-are-kept) |
| Vulnerability reports from platform IT Health Checks | 12 months |
| Audit records, including break-glass approvals and access | 7 years, to meet government compliance standards |

## Compliance

- The platform aligns to UK GDPR, the Data Protection Act 2018, and the Cabinet Office Security Policy Framework.
- Data on the platform is classified as OFFICIAL or OFFICIAL-SENSITIVE, unless the data controller specifies
  otherwise.
- Data subject rights requests, such as access, rectification, and erasure, are handled by the tenant team as data
  controller. CDP helps find the relevant data where needed.
- When a service ends, all its personal data is either securely deleted, or returned to the data controller in a
  machine-readable format, with a certificate of deletion.

## Commitment

CDP takes its data privacy responsibilities seriously. It works with tenant teams to meet UK Government standards, so
personal data is processed securely and lawfully, in line with the principles of fairness, transparency,
accountability, integrity, and confidentiality.

## Related

- [Security posture](security-posture.md#data-protection): what CDP and each tenant team do to protect data
- [Assurance questions](assurance-questions.md#data-protection): ready answers on data protection

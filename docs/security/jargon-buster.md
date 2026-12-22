<!-- cspell:ignore CCoE DPIA -->

# 📖 Jargon buster

Plain-English meanings for the technical terms in the security pages.

| Term | What it means |
| --- | --- |
| **Allow list** | The list of outside systems a service is allowed to contact. Anything not on it is blocked |
| **API** | A way for one computer system to ask another for data or to do something, without a person using a web page |
| **API gateway** | The front door for an API. It checks who's calling, limits how often they can call, and passes requests on |
| **Audit events** | Records of who did what, kept separately from logs for security and fraud monitoring |
| **Availability zone** | One or more separate data centres within an AWS region, with their own power and network. Running across three means one can fail without the service stopping |
| **AWS** | Amazon Web Services, the cloud provider CDP runs on |
| **AWS Config** | An AWS service that checks cloud account settings against a set of rules, called a compliance pack, and reports anything that doesn't match |
| **Backup snapshot** | A complete copy of a database at one moment, which it can be restored to |
| **Break-glass access** | Emergency, temporary access to live data during an incident, approved case by case and fully recorded. Named after breaking the glass on a fire alarm |
| **CCoE** | Defra's Cloud Centre of Excellence, which provides Defra's AWS accounts |
| **CDP Portal** | The website teams use to create, deploy, and manage their services on CDP |
| **CIS Level 1** | A widely used baseline of security settings for cloud accounts, from the Center for Internet Security |
| **Container** | A standard package holding a service's code and everything it needs to run, so it runs the same everywhere |
| **Data controller** | The organisation that decides why and how personal data is used, and is accountable for it under UK GDPR |
| **DDoS** | Distributed denial of service: an attack that floods a service with traffic to knock it offline |
| **Dependency** | A piece of software written by someone else that a service is built with, such as a library for reading dates. A typical service has hundreds |
| **DPIA** | Data protection impact assessment: a document that identifies the risks a service poses to people's personal data, and how they're reduced |
| **Encryption at rest** | Stored data is scrambled, so it's unreadable without the key, for example if a disk were stolen |
| **Encryption in transit** | Data is scrambled while it travels between systems, so it can't be read if intercepted |
| **Environment** | A separate copy of the same platform. CDP has five, and only `prod` is live. The others, `dev`, `test`, `perf-test`, and `ext-test`, are named by convention. They aren't stages on the way to production. Teams do most of their testing on their own machines |
| **IAM** | Identity and access management: the AWS rules that control exactly what each person or service can do |
| **ITHC** | IT Health Check: a government-standard security test of a system by approved testers |
| **Logs** | Records a service writes as it runs, used to understand and fix problems |
| **MFA** | Multi-factor authentication: signing in with something extra as well as a password, such as a code on a phone |
| **NIST 800-53** | A comprehensive catalogue of security controls from the US National Institute of Standards and Technology, widely used as a benchmark |
| **OFFICIAL, OFFICIAL-SENSITIVE** | UK Government security classifications for most public sector information. OFFICIAL-SENSITIVE needs extra care in handling |
| **Penetration test** | Authorised testers try to break into a service the way an attacker would, then report the weaknesses they find |
| **Platform readiness review** | The CDP team's check that a service is ready to run on CDP, before private beta |
| **Protected zone** | The part of CDP for services that hold data. It can't be reached directly from the internet |
| **Proxy** | A checkpoint all outbound traffic passes through, so it can be controlled and logged |
| **Public zone** | The part of CDP for websites that the public use. It can't hold databases |
| **Rate limit** | A cap on how many requests a caller can make in a period, to stop abuse and overload |
| **Region** | A geographic area where AWS has data centres. CDP uses London only |
| **SC clearance** | Security Check: a UK Government security vetting level, needed for access to live data on CDP |
| **Secret** | A password, key, or token a service uses to prove who it is to another system |
| **Secrets Manager** | The AWS service that stores secrets securely, and hands them to a service only when it starts |
| **ServiceNow** | Defra's IT service management tool, where change records are kept |
| **Shared responsibility** | The split of security and operational work between the CDP team and each tenant team |
| **SOC** | Security operations centre: Defra's team that monitors security events across its systems |
| **Software bill of materials (SBOM)** | A complete list of the dependencies inside a piece of software, with their versions. Like an ingredients list |
| **Supply-chain attack** | An attack that hides harmful code in a dependency, so it reaches every service that uses it |
| **Tenant, tenant team** | The team that builds and runs a particular service. CDP calls the teams it hosts tenants |
| **Tier 1, Tier 2** | Defra's categories for how critical a service is. Tier 1 is the most critical |
| **VPN** | Virtual private network: a secure connection into Defra's network from elsewhere |
| **Web application firewall (WAF)** | A filter in front of websites that blocks common attacks, such as attempts to inject malicious code |

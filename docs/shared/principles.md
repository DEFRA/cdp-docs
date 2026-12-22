# 🤝 Principles and trade-offs

CDP is an opinionated platform. It rests on one bargain: **the platform does the heavy, repetitive work of running
cloud infrastructure, and in return your team works the way CDP has decided is safe, fast, and repeatable.** This page
sets out the principles behind that bargain, what each one gives you and asks of you, and what CDP deliberately
isn't. Use it to judge whether CDP suits the way your team wants to deliver.

## The principles

Every principle gives your team something and asks for something back.

| Principle | What you get | What you give up |
| --- | --- | --- |
| ☁️ **The cloud is handled for you** | No infrastructure to build or maintain. You move quickly from idea to running service | Low-level control. You build for CDP, not directly for AWS, and the deep configuration choices are made for you |
| 🛤️ **Common patterns over bespoke ones** | Supported, proven routes for what most services need: the easiest and fastest way to live | Freedom to assemble your own stack. Unusual technology or designs are harder, and get less support |
| 🔧 **You build it, you own it** | Autonomy, and no hand-over delays to a separate operations team | Your team runs the service everywhere, including production: alerts, incidents, and maintenance |
| 📝 **Self-service, with everything written down** | Speed, a clear record of what changed, and the ability to repeat it. Deployments, configuration, and infrastructure are all declared as code, behind the CDP Portal | A particular way of working to learn. Nothing is changed by hand |
| 🧱 **Services are kept separate** | Reliability and scale, and many teams sharing one platform without interfering with each other | Quick, informal connections. Each service owns its data, and others reach it only through defined interfaces |
| 🤝 **Good citizenship on shared ground** | A professionally run platform for a fraction of the cost of your own | A duty of care to other teams. A service that degrades the platform for everyone can be paused until it's fixed |
| 🔒 **Security and data protection are built in** | Much of the security and compliance work done for you | Easy access to live data. It's time-limited, audited, and only for cleared people with a genuine need |
| 👀 **Open by default, controlled where it matters** | Code and information anyone in Defra can read, learn from, and reuse | Private-by-default code. Only reading is open: changing and deploying are restricted to the owning team |
| 📈 **The tools are provided; watching is your job** | Logging, metrics, auditing, and default alerts from day one | Someone else watching your service. Knowing what's normal and responding to problems stays with your team |
| 🚀 **Trusted to deploy, responsible for governance** | No technical gate on releases, even to production. You release when you judge you're ready | An excuse to skip process. Approvals, change control, and cost management stay with your team |
| 🌱 **An honest, evolving platform** | A platform that improves steadily, shaped by what teams ask for | Certainty that everything is in place today. Check the current state of a capability before you rely on it |

The principles explain the rules you'll meet elsewhere: the [design rules](../architects/design-rules.md) follow from
them, and [When the answer is no](../architects/when-the-answer-is-no.md) explains why CDP doesn't make exceptions
to them for one service.

## What CDP isn't

Most friction with CDP comes from arriving with an expectation it was never designed to meet. Each boundary below is
the other side of a principle above, not a shortcoming.

| CDP isn't | Because | So instead |
| --- | --- | --- |
| A blank slice of cloud to configure as you wish | The cloud is handled for you | Design with the [building blocks](../architects/building-blocks.md) |
| A place to run any technology you like | Common patterns are preferred | Use the supported templates. Other technologies need approval, and get less support |
| A home for off-the-shelf (COTS) products | CDP hosts software that Defra develops | Find the product another home |
| A service you build and hand over | You build it, you own it | Plan your team's skills and capacity to run it. See [Shared responsibility](shared-responsibility.md) |
| An open door to production data | Security and data protection are built in | Build admin features for routine work. Use [break-glass access](../engineers/operate/inspect-data.md#get-emergency-access-to-production) for emergencies |
| A data warehouse, or a home for heavy batch work | CDP runs transactional services that answer requests quickly | Send data to a separate reporting store, through an API or events |
| A managed service that watches yours | The tools are provided; watching is your job | Tune your alerts, and agree who responds. See [Use metrics and alerts](../engineers/operate/metrics-and-alerts.md) |
| Private by default | Open by default, controlled where it matters | Keep secrets out of code. Ask the CDP team if a repository genuinely needs to be private |
| A way around your own responsibilities | Trusted to deploy, responsible for governance | Follow your business area's change control, and manage your [costs](costs.md) |
| Finished | An honest, evolving platform | Check the [roadmap](../roadmap.md), updated monthly for the CDP team's drop-in sessions, and raise needs early |

## Is CDP right for you?

| CDP suits a team that | CDP suits less well a team that |
| --- | --- |
| Wants to build a service-based system quickly | Needs bespoke or unusual infrastructure |
| Is content to follow well-supported common patterns | Wants detailed control of the underlying technology |
| Will take real ownership of running what it builds | Expects to hand its service to a separate team to operate |

Neither column is a judgement of a team's work. It's whether the bargain matches how you want to deliver. If you're
unsure, check the fit checklist in [What is CDP?](what-is-cdp.md), or email
[cdpteam@defra.gov.uk](mailto:cdpteam@defra.gov.uk).

## Related

- [What is CDP?](what-is-cdp.md): what CDP offers, and a checklist for whether your service fits
- [Shared responsibility](shared-responsibility.md): where the platform's duties end and your team's begin
- [Service assessments](service-assessments.md): how CDP helps you meet the Service Standard

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue your path.** Pick the row for your role:

| Your path | ⬅️ Previous | ➡️ Next |
| --- | --- | --- |
| 🏛️ [Architects](../architects/README.md) | [How CDP works](how-cdp-works.md) | **[Building blocks](../architects/building-blocks.md)** |
| 👥 [Delivery Leads](../delivery-leads/README.md) | [What is CDP?](what-is-cdp.md) | **[When the answer is no](../architects/when-the-answer-is-no.md)** |

🏠 [Start here](../README.md)

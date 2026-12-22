# 📟 Be on call out of hours

Keep a Tier 1 or Tier 2 service running outside working hours: arrange cover with CDP, set up PagerDuty, and make
sure the right engineer is woken by the right alert.

**How to get it:** 🟡 On request, for **Tier 1** (24/7) and **Tier 2** (7am to 7pm, Monday to Friday) services in
`prod`. It needs an agreement with CDP, a yearly fee, and **your own engineers on call**. Ask at least **a month**
before you need it.

> [!CAUTION]
> **CDP's on-call engineer looks after the platform, not your service.** Alerts from your service wake your
> engineers. If your service breaks at 2am because of your code, your deployment, or its performance, your team fixes
> it.

## How cover works

The platform runs all the time: the Portal works and you can deploy at any hour. The CDP team answers questions from
**9am to 5pm, Monday to Friday**, excluding bank holidays. Out-of-hours support adds an on-call rota in PagerDuty, so an
alert reaches a person who can act on it.

| What happens | Who's woken |
| --- | --- |
| An alert from your service fires | 🟩 Your on-call engineer |
| An alert about the platform fires | 🟦 CDP's on-call engineer |
| Someone raises an incident or major incident | Whoever the Defra incident process calls, from either team |

Both rotas are needed. Tier 1 or Tier 2 cover doesn't start until your team has engineers on call **and** the
agreement with CDP is in place.

## Arrange cover

1. Email [cdpteam@defra.gov.uk](mailto:cdpteam@defra.gov.uk), or ask in
   [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6), **at least a month** before you need
   cover. The agreement and payment take time.
2. Agree your service's size and the yearly fee with the CDP team. The indicative prices are in
   [Costs](../../shared/costs.md#out-of-hours-support).
3. Send the CDP team what they need to set up PagerDuty:
   - your team's `@defra.gov.uk` distribution list, which must include everyone in the team
   - the first name, last name, and email address of each engineer who'll be on call
   - your team's name, exactly as it appears in the CDP Portal
   - your three-letter service cost code
   - the services that need paging, named exactly as in the Portal
   - the Slack channel your production alerts go to
   - the date you need paging from

> [!WARNING]
> Each PagerDuty licence costs money. Only list the engineers who'll respond out of hours.

## What CDP sets up for you

| Item | What it does | Can you change it? |
| --- | --- | --- |
| A team account | Uses your team address. Receives **every** production alert, in and out of hours | — |
| An account for each on-call engineer | Lets PagerDuty call, text, or notify that person | Your own profile, yes |
| A PagerDuty team | Groups your people, services, schedule, and escalation policy | — |
| A schedule | Working hours are 9am to 5pm, Monday to Friday. Outside them, it pages the on-call engineer | ✅ Yes, and you must |
| An escalation policy | Sends every production alert to your team address, then out of hours to whoever the schedule names | ✅ Yes |
| One PagerDuty service for each of your CDP services | Routes that service's alerts, with the same name as in the Portal | ❌ No |
| A `grafana` integration on each PagerDuty service | Connects your Grafana alerts to PagerDuty | ❌ No |

> [!CAUTION]
> **The schedule starts with only your team address in it.** Until you add your on-call engineers, out-of-hours
> alerts reach no on-call engineer.

Each PagerDuty service starts with two settings you can change under its **Settings**: incidents don't resolve on
their own, and an acknowledged incident doesn't fire again while you investigate.

## Join PagerDuty

Each engineer on the list gets an invitation email.

1. Select **Join now**, set a password, and select **Sign Up**.
2. Enter your mobile number and verify it.
3. Install the PagerDuty app on your phone, by scanning the QR code.
4. Choose how to be told about incidents. You can change this later.

Then fill in your profile at [defra.eu.pagerduty.com/users](https://defra.eu.pagerduty.com/users):

| Field | Set it to | Then |
| --- | --- | --- |
| Title | Your role in the team | — |
| Phone | Your mobile number | Select **Test** |
| SMS | Your mobile number | Select **Test** |
| Email | Already set from your invitation | Select **Test**, and check your spam folder |
| Mobile app | Sign in to the app | Follow PagerDuty's [mobile app permissions](https://support.pagerduty.com/main/docs/mobile-app#mobile-app-permissions) guidance, so silent mode doesn't block calls |
| Slack | Select **Defra Digital Team**, then **Authorize Slack** | Select **Test** |

Finally, open **Notification Rules** on your profile and decide how quickly, and by which methods, you're told about
an incident. You're responsible for getting these right: if they're wrong, you won't be woken.

**Check it worked:** each contact method's **Test** reaches you.

## Set your rota and escalation

1. Open your team on PagerDuty's [Teams page](https://defra.eu.pagerduty.com/teams).
2. Edit the **schedule** so that, outside working hours, it names the engineer on call. Use overrides for swaps and
   holidays. See [Edit schedules](https://support.pagerduty.com/main/docs/edit-schedules).
3. Edit the **escalation policy** to decide which production alerts wake someone, and who's next if they don't
   respond. See [Edit an escalation policy](https://support.pagerduty.com/main/docs/escalation-policies#edit-an-escalation-policy).

Not every production alert needs to wake someone. An alert that can wait until morning should still go to your team
address and Slack, but not page the on-call engineer.

**Check it worked:** the schedule shows an engineer for tonight, and your escalation policy has an out-of-hours level
that points at the schedule.

## What CDP's on-call engineer does

| ✅ Does | ❌ Doesn't |
| --- | --- |
| Responds to platform alerts, and tells affected teams about any impact | Respond to alerts from your service |
| Fixes platform problems by following tested runbooks, where it's safe | Write new code or fixes during an incident without the wider CDP team |
| Makes the platform stable, then hands remaining work to the CDP team in working hours | Support your releases out of hours, unless you've arranged cover in advance |
| Joins a major incident call when the platform may be the cause | Stay on a major incident call once it's shown the platform isn't the cause |

If you've investigated an alert from your service and believe the platform is the cause, escalate to the CDP team.
Bring what you found: they'll ask for it.

> [!IMPORTANT]
> **Releasing out of hours?** Arrange cover with the CDP team **before** you deploy. The on-call engineer must stay
> free to respond to platform alerts.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| Nobody was paged out of hours | The schedule still names only your team address | Add your on-call engineers to the schedule |
| One engineer wasn't woken | Their notification rules, phone permissions, or contact details are wrong | Check their **Notification Rules**, and test each method |
| Alerts stopped reaching PagerDuty | A PagerDuty service or its `grafana` integration was edited | Ask the CDP team in #cdp-support to restore it |
| A schedule or policy was deleted by mistake | PagerDuty changes aren't stored as code | Ask the CDP team for the latest daily backup, and restore it by hand |

## Related

- [Use metrics and alerts](metrics-and-alerts.md): build the alerts that page you
- [Shared responsibility](../../shared/shared-responsibility.md): who looks after what, in and out of hours
- [Costs](../../shared/costs.md#out-of-hours-support): yearly out-of-hours fees

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Operate | 4 of 7 | [Use metrics and alerts](metrics-and-alerts.md) | **[Use CDP Terminal](use-cdp-terminal.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

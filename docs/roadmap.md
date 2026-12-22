---
hide:
  - navigation
  - toc
---

# 🗺️ CDP roadmap

What the CDP team is working on, and what comes after it, so you can plan your service around it.

The time ranges show the order of work. They aren't delivery dates, and items can move as priorities change. Design
for the platform as it is today, and treat anything here as a bonus until it arrives.

<!-- roadmap: generated from roadmap.yml by tools/build-roadmap.py; do not edit between these comments -->

**Last reviewed:** 22 December 2026

<div class="roadmap" markdown="1">
<details class="roadmap__lane" markdown="1">
<summary>Quality of Life and Tooling <span class="roadmap__counts">Now: 8 · Next: 5 · Later: 0</span></summary>
<div class="roadmap__columns" markdown="1">
<div class="roadmap__column" markdown="1">
<p class="roadmap__horizon">Now <span class="roadmap__period">1 to 2 months</span></p>
<ul class="roadmap__items" markdown="1">
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--in-progress">In progress</span><strong class="roadmap__title">Skill for teams to pre-check their platform readiness review</strong><span class="roadmap__link">Until then: [Going live](shared/going-live.md#how-to-prepare)</span></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--available">Available</span><strong class="roadmap__title">Self-service alert promotion</strong><span class="roadmap__link">How to use it: [Use metrics and alerts](engineers/operate/metrics-and-alerts.md#build-dashboards-and-alerts)</span></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--available">Available</span><strong class="roadmap__title">ServiceNow integration</strong><span class="roadmap__link">How to use it: [Deploy your service](engineers/release/deploy.md#release-to-production)</span></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--available">Available</span><strong class="roadmap__title">Self-service SQS redrives and purge</strong><span class="roadmap__link">How to use it: [Send and receive messages](engineers/build/send-and-receive-messages.md#handle-failed-messages)</span></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--available">Available</span><strong class="roadmap__title">GUI-based database tools through the terminal</strong></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--available">Available</span><strong class="roadmap__title">Self-service request status viewer</strong></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--available">Available</span><strong class="roadmap__title">Performance analytics built into templates</strong></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--available">Available</span><strong class="roadmap__title">Docs refresh, stage 2</strong></li>
</ul>
</div>
<div class="roadmap__column" markdown="1">
<p class="roadmap__horizon">Next <span class="roadmap__period">3 to 6 months</span></p>
<ul class="roadmap__items" markdown="1">
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Scheduled scale to zero, version 1</strong></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Docs refresh, stage 3</strong></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Default alerts when a service is created</strong><span class="roadmap__link">Until then: [Use metrics and alerts](engineers/operate/metrics-and-alerts.md#use-the-default-alerts)</span></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Self-service for existing topics and subscriptions</strong><span class="roadmap__link">Until then: [Send and receive messages](engineers/build/send-and-receive-messages.md)</span></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Self-service vanity URLs</strong><span class="roadmap__link">Until then: [Put your service on the internet](engineers/release/put-your-service-on-the-internet.md#get-a-vanity-url)</span></li>
</ul>
</div>
<div class="roadmap__column" markdown="1">
<p class="roadmap__horizon">Later <span class="roadmap__period">6 months or more</span></p>
<p class="roadmap__empty">Nothing planned</p>
</div>
</div>
</details>
<details class="roadmap__lane" markdown="1">
<summary>Additional Features, Patterns and Integration <span class="roadmap__counts">Now: 5 · Next: 4 · Later: 0</span></summary>
<div class="roadmap__columns" markdown="1">
<div class="roadmap__column" markdown="1">
<p class="roadmap__horizon">Now <span class="roadmap__period">1 to 2 months</span></p>
<ul class="roadmap__items" markdown="1">
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--in-progress">In progress</span><strong class="roadmap__title">A better way to import data to CDP</strong><span class="roadmap__link">Until then: [Use PostgreSQL](engineers/build/use-postgresql.md#import-existing-data)</span></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--in-progress">In progress</span><strong class="roadmap__title">Better support for AI-enabled teams</strong><span class="roadmap__outcome">Includes the readiness review skill, the Claude App Gateway proof of concept, and the CDP knowledge base bot.</span></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--in-progress">In progress</span><strong class="roadmap__title">Pattern for tenant-managed Cognito credentials: creating and retrieving them</strong><span class="roadmap__link">Until then: [Manage API credentials](engineers/build/manage-api-credentials.md)</span></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--in-progress">In progress</span><strong class="roadmap__title">External-facing API Hub, version 1</strong><span class="roadmap__link">Until then: [Publish an API](engineers/build/publish-an-api.md#publish-your-documentation)</span></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--available">Available</span><strong class="roadmap__title">Claude App Gateway proof of concept</strong></li>
</ul>
</div>
<div class="roadmap__column" markdown="1">
<p class="roadmap__horizon">Next <span class="roadmap__period">3 to 6 months</span></p>
<ul class="roadmap__items" markdown="1">
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--in-progress">In progress</span><strong class="roadmap__title">CDP knowledge base bot, 'Philbot'</strong></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Platform readiness review built into the Portal</strong><span class="roadmap__link">Until then: [Going live](shared/going-live.md#platform-readiness-review)</span></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">'Dead-O-Meter'</strong></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Pattern for simple static content sites</strong><span class="roadmap__link">Until then: [Reference architectures](architects/reference-architectures.md)</span></li>
</ul>
</div>
<div class="roadmap__column" markdown="1">
<p class="roadmap__horizon">Later <span class="roadmap__period">6 months or more</span></p>
<p class="roadmap__empty">Nothing planned</p>
</div>
</div>
</details>
<details class="roadmap__lane" markdown="1">
<summary>Core Platform Work <span class="roadmap__counts">Now: 6 · Next: 3 · Later: 1</span></summary>
<div class="roadmap__columns" markdown="1">
<div class="roadmap__column" markdown="1">
<p class="roadmap__horizon">Now <span class="roadmap__period">1 to 2 months</span></p>
<ul class="roadmap__items" markdown="1">
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--in-progress">In progress</span><strong class="roadmap__title">Dedicated Redis capability</strong><span class="roadmap__link">Until then: [Use Redis](engineers/build/use-redis.md)</span></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--in-progress">In progress</span><strong class="roadmap__title">Platform scaling review</strong></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Platform maintenance, bug fixes and support</strong></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Support for AI Labs work</strong></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--available">Available</span><strong class="roadmap__title">Mitigation of GitHub Actions minutes limits</strong></li>
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--available">Available</span><strong class="roadmap__title">Metrics cost-saving review</strong></li>
</ul>
</div>
<div class="roadmap__column" markdown="1">
<p class="roadmap__horizon">Next <span class="roadmap__period">3 to 6 months</span></p>
<ul class="roadmap__items" markdown="1">
<li class="roadmap__item" markdown="span"><span class="roadmap__status roadmap__status--in-progress">In progress</span><strong class="roadmap__title">Alert naming and full workflow restructuring</strong><span class="roadmap__link">Until then: [Use metrics and alerts](engineers/operate/metrics-and-alerts.md)</span></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Platform maintenance, bug fixes and support</strong></li>
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Support for AI Labs work</strong></li>
</ul>
</div>
<div class="roadmap__column" markdown="1">
<p class="roadmap__horizon">Later <span class="roadmap__period">6 months or more</span></p>
<ul class="roadmap__items" markdown="1">
<li class="roadmap__item" markdown="span"><strong class="roadmap__title">Platform maintenance, bug fixes and support</strong></li>
</ul>
</div>
</div>
</details>
</div>

<!-- /roadmap -->

## If what you need isn't here

[Raise it with the CDP team](architects/when-the-answer-is-no.md#how-to-ask-for-something-new). Bring the problem your users
have, and the names of any other teams that share it.

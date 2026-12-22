<!-- cspell:ignore awsdns -->

# 🌐 Put your service on the internet

Give your frontend or public API a friendly address, such as `bee-health.defra.gov.uk`, understand the firewall in
front of it, and take it offline for maintenance when you need to.

**How to get it:** 🟡 On request. The CDP team sets up the address, and the domain's owner delegates it to CDP.
Shuttering is 🔵 self-service.

🧩 **Design pattern:** [Public website on a vanity URL](../../architects/patterns/public-vanity-url.md): how the pieces
fit together, and what to decide first.

## How public traffic reaches your service

Every service has an internal address, `<service>.<env>.cdp-int.defra.cloud`, that only works inside Defra's network. A
**vanity URL** gives a frontend or a [public API gateway](../build/publish-an-api.md) an address the public can use.

```mermaid
flowchart LR
    U["👤 The public"] --> V["bee-health.defra.gov.uk"]
    V --> W{"🛡️ Web application<br/>firewall"}
    W -->|allowed| F["Your frontend"]
    W -->|blocked| B["403"]
    W -->|shuttered| S["Shutter page"]

    classDef user fill:#fafafa,stroke:#616161,color:#212121
    classDef fe fill:#e0f2f1,stroke:#00796b,stroke-width:2px,color:#004d40
    classDef platform fill:#eceff1,stroke:#546e7a,color:#263238
    class U user
    class F fe
    class V,W,B,S platform
```

| | |
| --- | --- |
| **Environments** | `prod`, and `ext-test` for teams with access to it |
| **Services** | Frontends and public API gateways. Not backends |
| **Length** | 63 characters at most, including dots. That leaves 50 for your part of `defra.gov.uk`, and 48 for `service.gov.uk` |
| **How many** | As many as you need. They all point at the same service |
| **Certificate** | Created for you |

## Choose your address

CDP doesn't decide your address. It maps the one you choose to your service.

| Domain | When | Who delegates it |
| --- | --- | --- |
| `<service>.ext-test.cdp.defra.gov.uk` | Testing in `ext-test`. The quickest option | Nobody: CDP owns it |
| `<name>.defra.gov.uk` | Most services, including in private beta | CCoE, through a MyIT request |
| `<name>.service.gov.uk` | Usually only after you pass a GDS beta assessment. See [Get a domain name](https://www.gov.uk/service-manual/technology/get-a-domain-name) | GDS |
| Any other domain | When you already own one | That domain's owner |

Many services start on `defra.gov.uk` and add a `service.gov.uk` address later. Both can work at once.

## Get a vanity URL

### In `ext-test`

Post this in [#cdp-support](https://defra-digital-team.slack.com/archives/C05UJ3SE5C6):

```text
Hello CDP Support 👋
Please can I request a Vanity URL for my service in EXT-TEST:

- service_name: <as it appears in the Portal>
- service_type: <Frontend or API Gateway>
```

You get `<service>.ext-test.cdp.defra.gov.uk` for a frontend, or `<service>.api.ext-test.cdp.defra.gov.uk` for an API
gateway. Request the [API gateway](../build/publish-an-api.md) first.

### In `prod`, or on your own domain

1. Ask the CDP team to set up your domain. Post this in #cdp-support:

   ```text
   Hello CDP Support 👋 Please can I request an initial vanity url set up:

   - vanity_url: <the address, 63 characters at most>
   - service_type: <frontend or API gateway>
   - owning_service: <the service it points to>
   ```

2. Wait for the CDP team to confirm it's set up. Don't ask for delegation before then.
3. Ask the domain's owner to **delegate** it to CDP, using CDP's name servers:

   | Environment | Name servers |
   | --- | --- |
   | `prod` | `ns-600.awsdns-11.net`, `ns-1703.awsdns-20.co.uk`, `ns-77.awsdns-09.com`, `ns-1073.awsdns-06.org` |
   | `ext-test` | `ns-1656.awsdns-15.co.uk`, `ns-1363.awsdns-42.org`, `ns-102.awsdns-12.com`, `ns-746.awsdns-29.net` |

   For `defra.gov.uk`, raise a
   [Public DNS Amendment - Simple](https://defragroup.service-now.com/esc?id=sc_cat_item&table=sc_cat_item&sys_id=90512e831b658210848b8594e34bcb63)
   request in MyIT. Choose **New Sub-Domain Creation**, answer **Yes** to "Is this sub-domain for delegation?", and add
   the name servers. For `service.gov.uk`, talk to GDS.

4. Tell the CDP team when delegation is done. They finish the setup.

**Check it worked:** your vanity URL loads your service.

### Subdomains, extra records, and moving an existing address

- **Subdomains:** another service can have a subdomain of your address, such as `api.bee-health.defra.gov.uk`. It
  doesn't need delegating again. Ask in #cdp-support, with permission from the team that owns the parent address.
  A service whose address has subdomains can't be removed until the services using those subdomains are.
- **Extra DNS records:** CDP can add a `TXT` record with a single value, such as to prove you own the domain for
  analytics tools. Ask in #cdp-support.
- **An address already in use elsewhere:** talk to the CDP team. How to move it depends on the domain and how much
  downtime you can accept.

## The web application firewall

Every request to a public frontend passes through a firewall. Requests are checked in this order:

1. AWS's common rules and known bad inputs.
2. **Bot control:** anything that identifies itself as a bot, scraper, or HTTP library, such as `curl` or Python
   `requests`, is blocked. Real browsers are unaffected.
3. Shuttering, below.
4. Paths that are blocked for every service, or for yours.
5. An IP address allow list, if your service has one.

Blocked requests get `403 Forbidden`, and never reach your service. Bot control doesn't apply to API gateways.

To change the firewall's rules, such as blocking a path or allowing only certain IP addresses, ask in #cdp-support.
The CDP team manages them.

### Let a legitimate automated client through

If a monitoring service, webhook, or partner system is blocked by bot control, ask in #cdp-support to add it to the
trusted list, with:

- the `User-Agent` it sends
- the address it calls
- what the traffic is

A trusted client skips bot control only. Every other rule still applies.

To test your public frontend with `curl`, send a browser's `User-Agent` header.

## Take your service offline

**Shuttering** shows visitors a maintenance page instead of your service, for planned work or an incident. You can only
shutter a vanity URL in `prod`.

1. In the CDP Portal, open your service and select **Maintenance**.
2. Under **Shuttering**, select **Shutter** next to the address, then **Shutter url** to confirm.
3. After a few minutes, the status changes to `Shuttered`.

To bring the service back, select **Unshutter**. The status returns to `Active` after a few minutes.

While shuttered, visitors to a frontend see the shutter page, with status `503`. An API gateway returns `503` with
`{"shuttered": true}`.

### Change your shutter page

You can change the page's content, but not its layout:

1. Clone [cdp-app-shuttering](https://github.com/DEFRA/cdp-app-shuttering), run `npm install`, and create a branch.
2. Run `npm run preview:interactive` and select your service.
3. Edit `tenants/<your-service>/content.njk`. You can use any HTML and GOV.UK Design System styles.
4. Raise a pull request. Once it's merged, your page is live.

### Get told when a service is shuttered

On your service's **Notifications** tab, add a rule for the `shuttered` or `unshuttered` event, as for
[deployment notifications](deploy.md#get-notified). The message says who made the change.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| The CDP team can't create your address | It's longer than 63 characters | Choose a shorter address |
| The address doesn't load after delegation | The CDP team hasn't finished setting it up | Tell them delegation is done |
| You can't get a vanity URL for a backend | Vanity URLs are for frontends and public API gateways | Put a [public API gateway](../build/publish-an-api.md) in front of it |
| `curl` or a partner system gets `403` | Bot control blocked it | Use a browser `User-Agent` to test. Ask for legitimate clients to be trusted |
| No **Shuttering** section in the Portal | Your service has no vanity URL in `prod` | Shuttering needs a vanity URL |
| You can't remove a service | Another service uses a subdomain of its address | Remove that subdomain, or that service, first |

## Related

- [Publish an API](../build/publish-an-api.md): public API gateways
- [Deploy your service](deploy.md): release to `prod`

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the engineering guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Release | 2 of 2 | [Deploy your service](deploy.md) | **[Troubleshoot](../operate/troubleshoot.md)** |

📚 [Engineering guides](../README.md#engineering-guides) · 🏠 [Start here](../../README.md)

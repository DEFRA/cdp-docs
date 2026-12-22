# Maintaining this guide

Readers start with **Onboarding**, the introduction for everyone. They then go to **Build**, **Architecture**, or
**Security & Assurance**, depending on what they're doing. So Build and Architecture don't repeat the introduction: they
link back to it. Security & Assurance keeps its own copy, because its readers often read nothing else.

To run the site on your machine and test a change before you commit it, see `README.md` in the project folder.

## How it's organised

Each tab's pages are in the folder of the same name.

| Folder | Tab | Holds | Rule |
| --- | --- | --- | --- |
| `onboarding/` | Onboarding | The introduction to CDP, and facts every reader needs: how it works, responsibilities, costs, go-live | Each fact lives here once. Other folders link to it, and don't copy from it |
| `architecture/` | Architecture | A reading path, plus reference architectures and patterns | Link to `onboarding/`; don't copy from it |
| `build/` | Build | A short reading path, plus task guides in `develop/`, `test/`, `release/`, `operate/`, `reference/` | One task per page; steps here, capabilities in building blocks |
| `security/` | Security & Assurance | A reading path for security and assurance staff, with no technical background assumed | Explain every term, or link to the jargon buster |

Each folder's `README.md` is its reading path: an ordered table that can include pages from other folders.
The Build one is also a hub: it lists every task guide, grouped by develop, test, release, operate, and reference.

## Navigation footers

Some pages are on more than one path, so every page ends with a footer table showing the previous
and next page **for each path that includes it**, one row per path. Every page uses the same table layout, so readers
always know where to look.

- **Path start pages** (`<folder>/README.md`) get a "Start the path" link to step 1.
- **Build guides** (`build/develop/`, `test/`, `release/`, `operate/`, `reference/`) aren't a reading path,
  but each one links to the previous and next guide **in the order the build guides list shows them**, and back
  to the list. To reorder them, reorder the tables in `build/README.md`. The script stops with an error if a page
  in `build/` isn't listed there.
- **The last step** of each path links to the "When you've finished" section of the path's start page, which says
  what to do next. Every path start page must have that section; the script stops with an error if one is missing.
- **Keep readers on their path.** Don't suggest optional pages in the middle of a path: a page that isn't on the
  reader's path has no row for them, so they lose their way. Put optional reading in "When you've finished" instead.

The footers are generated from the `PATHS` list in `tools/build-nav.py`. Don't edit them by hand. When you add,
remove, or reorder a page in a path:

1. Update the path's table in its `README.md`.
2. Make the same change to `PATHS` in `tools/build-nav.py`.
3. Run `uv run python -I docs/tools/build-nav.py` from the project folder.

The script is safe to re-run: it replaces everything below the `nav: generated` comment on each page.

## Where things live

| Topic | Single home |
| --- | --- |
| Out-of-hours support: what it covers and who's on call | `onboarding/shared-responsibility.md` |
| Out-of-hours setup: PagerDuty, rotas, escalation | `build/operate/be-on-call.md` |
| Database rules that don't bend | `build/reference/database-red-lines.md` |
| Out-of-hours fees | `onboarding/costs.md` |
| Booking out-of-hours support, the readiness review, penetration tests | `onboarding/going-live.md` |
| No routine access to production data | `onboarding/shared-responsibility.md` |
| Environments, zones, and deployment | `onboarding/how-cdp-works.md` |
| Capabilities and how to get them | `architecture/building-blocks.md` |
| What the CDP team plans to do | `roadmap.yml` |
| Colour keys for boxes and diagrams | `README.md` |
| Common questions: links only, never answers | `build/reference/common-questions.md` |

If you're about to repeat a fact, link to its home instead. A role page can add what the fact **means** for that
role, as `architecture/design-rules.md` does for the production data rule.

## Writing a build guide

Every guide in `build/` is written. Pages don't link to the old Portal documentation they replaced: this guide
is the source. To add a new guide:

1. Merge the source material into the template below. Fold matching FAQ answers into "If it doesn't work", so the
   FAQ page can later be retired. Check facts against the current templates and `cdp-app-config`, which are newer
   than some source pages.
2. Add a row for it to the right section of `build/README.md`, in reading order.
3. Run `uv run python -I docs/tools/build-nav.py`. Task pages get previous and next links automatically.

Keep one page to one type. A how-to page completes a task; a reference page is for looking things up; explanations
of *why* belong in `architecture/design-rules.md` or `onboarding/how-cdp-works.md`. `build/first-service.md` is the
model for a tutorial, and `build/platform-requirements.md` for a reference page.

Diagrams use only the six colours in the key in `README.md`: copy its `classDef` lines exactly, and give every box a
class. Process diagrams colour each step by who does it: `fe` (teal) for your team, `platform` (grey) for the CDP team,
`ext` (amber) for anyone outside CDP. In sequence diagrams, wrap each participant in `box rgb(...)` using the key's fill
as written in `site-theme/expand-diagrams.js`, which restores the colours Material would otherwise flatten.

Keep labels to a few words, and put the detail in the page's text. Start a label with `icon:` and a product's name to show
its icon, such as `Q[/"icon:sqs SQS"/]` or `participant Q as icon:sqs SQS`. Flowchart labels can have several, such as
`"icon:waf icon:alb Public ALB"`. The names are the files in `site-theme/icons/`, and the build stops if one doesn't exist.

| For | Use |
| --- | --- |
| A service, including Squid and the Portal | `ecs-service` |
| One running instance of a service | `ecs-task` |
| Redis on CDP, or on your own machine | `redis` (ElastiCache), or `redis-logo` |
| A container inside a task | `container`, or its product, such as `fluent-bit` |
| People, staff devices, offices, and the internet | `users`, `client`, `office`, `internet` |

Label each network connection with a padlock, before any other words, such as `-->|"🔒 token"|`. It means the connection
uses TLS. In a sequence diagram, use one note across the top instead. Draw databases and Redis outside the zones. Leave the label off steps inside a task, such as a service writing to its log sidecar.
Say TLS, not SSL, except in real names such as the `cdp-ssl-sidecar` index.

Use a product's icon only for that product. To add one, copy the 48-pixel SVG from
[AWS's icon package](https://aws.amazon.com/architecture/icons/), or for other products an SVG logo from
[Iconify](https://icon-sets.iconify.design/logos/), and give it a short name. Don't redraw or recolour logos.

Two diagrams are deliberate exceptions, because their colours show importance rather than who does what: the
environments diagram in `onboarding/how-cdp-works.md` highlights `prod` in green, and the countdown in
`onboarding/going-live.md` marks its warning and must-do steps in amber and red.

Only the page title (`#`) starts with an emoji. Section headings (`##` and below) never have one: they make up the
table of contents on the right of each page, and they set each section's link anchor.

Emoji follow two rules, and the build applies both for you:

- **Page items in the left-hand menu never have an emoji.** The build drops the title's emoji from the menu and the
  browser tab, so the menu reads as plain words. Only tab and group labels written in `mkdocs.yml`, such as
  `🔨 Develop`, keep theirs.
- **Every picture emoji is grey**, in the tabs, the menu and the page, so it sits with the GOV.UK colours. Emoji whose
  colour carries meaning (🟢 🔵 🟣 🟡 🟠 🔴, 🟩 🟦 🟪 ⬜ 🟨 ◽, ✅ ❌) are redrawn in the site's colours instead. A new one of
  these needs adding to `SWATCHES` or `MARKS` in `mkdocs_hooks.py` and to `site-theme/govuk.css`.

After changing a title emoji, check the built page: the menu item has no emoji, and the heading's emoji is grey. If
either is wrong, `EMOJI` in `mkdocs_hooks.py` doesn't recognise that emoji, so add it there.

`mkdocs serve` doesn't reload `mkdocs_hooks.py` when the file changes. After editing it, stop the server and start it
again, or the site keeps the old behaviour.

### How-to template

```markdown
# <Emoji> <Task, as a verb phrase>

One sentence: what the reader will have at the end.

## Before you start

- What they need. How to get the capability: 🟢 🔵 🟡 🔴, linking to building blocks.

## Steps

1. One action per step. Node.js example, then .NET.

**Check it worked:** what they should see.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |

## Related

- Reference pages, and the design rule that explains why.
```

### Where build facts live

| Fact | Home |
| --- | --- |
| What a capability is, and how to get it | `architecture/building-blocks.md` |
| Steps to use it | The build guide for that task |
| Why a rule exists | `architecture/design-rules.md` |
| What a container must do to start | `build/platform-requirements.md` |

## Open questions

Facts the CDP team needs to confirm are marked in the pages:

```bash
grep -rn 'VERIFY' docs/
```

## The roadmap

The board in `roadmap.md` is generated from `roadmap.yml`, so change items there. The comments at the top of that file
explain each field. Edit the text around the board in `roadmap.md`.

At each monthly review:

1. Move items by changing `horizon`, and set `status` to `in-progress` when work starts or `available` when teams can
   use it. Available items stay on the board until you move them. Set delivered items to `done`, and point `link` at the
   guide that explains how to use them. Delete them once they're no longer news.
2. Change `reviewed` to today's date, even if nothing moved, so readers can trust the page.
3. Build the site, then commit `roadmap.yml` and `roadmap.md` together. To update the page without a build, run
   `uv run python -I docs/tools/build-roadmap.py`.

Write each title as something teams will be able to do. "Restore your own database" tells a reader more than "Backup
phase 2". Lane names, time ranges, and which lanes start open are set in `LANES`, `HORIZONS` and
`OPEN_LANES` in `tools/build-roadmap.py`.

## The assurance questions spreadsheet

`security/assurance-questions.csv` is generated from the tables in `security/assurance-questions.md`, so the page and
the download always match. After editing the tables, run:

```bash
uv run python -I docs/tools/build-csv.py
```

Each question row needs an ID such as `H1` in its first column, and four columns in all. The MkDocs preview runs the
script on every build.

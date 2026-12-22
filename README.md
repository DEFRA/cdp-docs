# Core Delivery Platform guide

The source of the Core Delivery Platform (CDP) guide: one site with a section for each stage and
need (onboarding, build, architecture, and security and assurance), built with [MkDocs](https://www.mkdocs.org/) and
[Material for MkDocs](https://squidfunk.github.io/mkdocs-material/).

This page covers running the site on your machine and testing a change. To write or change pages, see
[docs/MAINTAINING.md](docs/MAINTAINING.md).

## What's where

| Path | Holds |
| --- | --- |
| `docs/` | The pages, one Markdown file each. This is the only folder you edit to change content |
| `docs/tools/` | Scripts that generate the page footers, the assurance questions spreadsheet, and the roadmap board |
| `site-theme/` | The GOV.UK colours and fonts (`govuk.css`), the script that makes diagrams expandable (`expand-diagrams.js`), and the script that stops the left-hand menu jumping between pages (`keep-menu-still.js`) |
| `site-theme/icons/` | The product icons used in diagrams: AWS's from its official icon package, others from Iconify |
| `mkdocs.yml` | The site settings and the menu |
| `mkdocs_hooks.py` | Build steps that give each tab its own copy of the shared pages on its path, and keep diagram source out of search |
| `pyproject.toml`, `uv.lock` | The Python tools the site needs, at fixed versions |
| `Dockerfile`, `.dockerignore` | A container that builds the site and serves it on port 3000 |
| `.site/` | The built site. It's recreated on every build, and isn't committed |

## Before you start

Install [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs the right version of Python and
every tool the site needs, so you don't need anything else.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then, from this folder, install the tools:

```bash
uv sync
```

**Check it worked:** `uv run mkdocs --version` prints `mkdocs, version 1.6.1`.

## Run the site on your machine

```bash
uv run mkdocs serve
```

Open <http://127.0.0.1:8000>. The page reloads by itself when you save a page, the styling, the settings in
`mkdocs.yml`, or the build steps in `mkdocs_hooks.py`.

To let other machines on your network see it, such as a phone, choose the address and port:

```bash
uv run mkdocs serve -a 0.0.0.0:8090 --livereload
```

## Run the site in Docker

Use this to see the site as it's served, or if you'd rather not install uv. You need
[Docker](https://docs.docker.com/get-started/get-docker/).

From this folder, build the image and start it:

```bash
docker build -t cdp-guide .
docker run --rm -p 3000:3000 cdp-guide
```

Open <http://localhost:3000>. Stop it with `Ctrl+C`.

**Check it worked:** `curl http://localhost:3000/health` prints `ok`.

The build runs `mkdocs build --strict`, so the image builds only if the site would pass the strict checks in
[Test a change](#test-a-change). The site doesn't reload when you save a page: build the image and start it again to see
a change. To change pages and see them update as you go, use [`uv run mkdocs serve`](#run-the-site-on-your-machine)
instead.

To use another port on your machine, change the first number. For example, `-p 8080:3000` serves the site at
<http://localhost:8080>.

## Test a change

Run these before you commit. Together they take a few seconds.

1. Regenerate the footers, so every page's previous and next links match the reading paths:

    ```bash
    uv run python -I docs/tools/build-nav.py
    ```

2. Build the site in strict mode:

    ```bash
    uv run mkdocs build --strict
    ```

    Strict mode turns every warning into a failure. It catches:
    - a link to a page that doesn't exist
    - a link to a section that doesn't exist, such as `logs.md#no-such-section`
    - a page that isn't in the menu in `mkdocs.yml`
    - a broken setting
    - a mistake in `docs/roadmap.yml`, such as an unknown lane

    The build also regenerates `docs/security/assurance-questions.csv` from its page, and the board in
    `docs/roadmap.md` from `docs/roadmap.yml`.

    **Check it worked:** the last line is `Documentation built in …` and the command exits without an error.

3. Look at what you changed in the running site (`uv run mkdocs serve`). The build can't check these:
    - Diagrams draw, rather than showing an error, and their colours follow the key on the start page.
    - The page is in the right place in the menu, and reads well.

If the footers, the spreadsheet or the roadmap changed, commit them with your change.

## Update the tools

`uv.lock` fixes the exact version of every tool, so everyone builds the same site. To move to the newest versions that
`pyproject.toml` allows:

```bash
uv lock --upgrade
uv sync
uv run mkdocs build --strict
```

Commit `uv.lock` if the build passes and the site looks right.

The `Dockerfile` fixes its own version of uv, in its `COPY --from=ghcr.io/astral-sh/uv:<version>` line. When you
update uv on your machine, change that version to match, then check the image still builds.

`pyproject.toml` keeps MkDocs below version 2 and Material below version 10, because a major version can change how
the site is set up.

> [!IMPORTANT]
> Material for MkDocs gets critical fixes and security updates only until **5 May 2027**. Its maintained successor
> is [Zensical](https://zensical.org/docs/compatibility/mkdocs/migration/), from the same team, which can read this
> site's `mkdocs.yml`. Plan the move before that date.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| A box saying **Material for MkDocs reaches end of life** on every build | Material's end-of-life notice. It doesn't affect the site | Hide it by starting the command with `NO_MKDOCS_2_WARNING=1`, for example `NO_MKDOCS_2_WARNING=1 uv run mkdocs serve` |
| `Config file 'mkdocs.yml' does not exist` | You're not in this folder | Run the command from the folder that holds `mkdocs.yml` |
| `[Errno 98] Address already in use` | Another server is using the port | Stop it, or choose another port: `uv run mkdocs serve -a 127.0.0.1:8001` |
| A change doesn't show in the browser | The server missed it, or the browser cached the old page | Refresh the page. If that doesn't help, stop the server with `Ctrl+C` and start it again |
| The strict build fails with `contains a link … but the target is not found` | A link points to a page that doesn't exist | Fix the path in the page the message names |
| The strict build fails with `but there is no such anchor on this page` | A link points to a section heading that doesn't exist, often because the heading was renamed | Change the link to match the heading. A section's anchor is its heading in lower case, with spaces as hyphens |
| The strict build fails with `are not included in the "nav" configuration` | A new page isn't in the menu | Add it to `nav` in `mkdocs.yml`. If it mustn't be in the menu, add it to `not_in_nav` instead |
| A diagram shows an error instead of drawing | Its Mermaid code has a mistake | Paste the code into the [Mermaid live editor](https://mermaid.live) to find it |
| `docker build` fails at the `mkdocs build --strict` step | The site doesn't pass the strict checks | Read the error above the failure, and fix it as for the strict build in this table |
| `docker run` fails with `port is already allocated` | Something else is using port 3000 | Stop it, or choose another port: `docker run --rm -p 3001:3000 cdp-guide` |
| `uv: command not found` | uv isn't installed, or isn't on your `PATH` | [Install uv](https://docs.astral.sh/uv/getting-started/installation/), then open a new terminal |

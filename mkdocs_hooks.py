"""MkDocs hook: show each tab's reading path, in order, under that tab. A "role" below is a tab with a reading path, named
by its folder: onboarding/, build/, architecture/ and security/.

Some pages are on more than one path: onboarding/what-is-cdp.md is step 1 of Onboarding and of Security & Assurance. A
MkDocs sidebar can only hold a page in one place, so at build time this hook:

1. Gives each role its own copy of every page on its path that lives in another folder, such as
   security/what-is-cdp.md. Copies exist only in the built site; docs/ is never changed.
2. Points links on a role's pages at that role's copies, so a reader stays inside their own tab. Search and links from
   anywhere else go to the original.
3. Keeps only the reader's own row in the "Continue your path" footer.
4. Keeps diagram source out of search, and draws product icons in diagrams.

Paths come from PATHS in docs/tools/build-nav.py, so there's one list to maintain.
"""

import hashlib
import importlib.util
import os
import posixpath
import re

from mkdocs.exceptions import PluginError
from mkdocs.structure.files import File
from mkdocs.utils import get_relative_url

_nav = None
ROLES = {}      # role folder -> (icon, name, path pages)
COPIES = {}     # (role folder, original page) -> copy page


def _load_paths():
    """Read PATHS from build-nav.py. Called on every build, so `mkdocs serve` picks up path changes without a restart."""
    global _nav
    spec = importlib.util.spec_from_file_location(
        'build_nav', os.path.join(os.path.dirname(__file__), 'docs', 'tools', 'build-nav.py'))
    _nav = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(_nav)
    ROLES.clear()
    COPIES.clear()
    for icon, name, start, pages in _nav.PATHS:
        folder = start.split('/')[0]
        ROLES[folder] = (icon, name, pages)
        for page in pages:
            if not page.startswith(folder + '/'):
                COPIES[(folder, page)] = f'{folder}/{posixpath.basename(page)}'


LINK = re.compile(r'\]\((?!https?:|mailto:|#)([^)\s#]+\.md)(#[^)]*)?\)')


def _rewrite(markdown, original, role, new_location):
    """Re-point links in a page from `original`, shown in `role`'s tab at `new_location`."""
    def fix(match):
        target = posixpath.normpath(posixpath.join(posixpath.dirname(original), match.group(1)))
        target = COPIES.get((role, target), target)
        rel = posixpath.relpath(target, posixpath.dirname(new_location))
        return f']({rel}{match.group(2) or ""})'

    markdown = LINK.sub(fix, markdown)

    # In the footer, keep only this role's row.
    marker = _nav.MARKER
    if role and marker in markdown and '🧭 **Continue your path.**' in markdown:
        body, foot = markdown.split(marker, 1)
        icon, name, _ = ROLES[role]
        lines = [line for line in foot.splitlines()
                 if not (line.startswith('| ') and not line.startswith('| Your path') and not line.startswith('| ---')
                         and not line.startswith(f'| {icon} '))]
        foot = '\n'.join(lines).replace('Pick the row for the section you\'re reading:', 'Your next page:')
        markdown = body + marker + foot + '\n'
    return markdown


def _role_of(src_uri):
    folder = src_uri.split('/')[0]
    return folder if folder in ROLES else None


# Site styling lives in site-theme/govuk.css, the expandable-diagram script in site-theme/expand-diagrams.js, and the
# script that stops the left-hand menu jumping between pages in site-theme/keep-menu-still.js, so
# that docs/ holds only the docs. They're read on every build, so
# style changes show up in `mkdocs serve` without a restart.
THEME_CSS = os.path.join(os.path.dirname(__file__), 'site-theme', 'govuk.css')
THEME_JS = os.path.join(os.path.dirname(__file__), 'site-theme', 'expand-diagrams.js')
MENU_JS = os.path.join(os.path.dirname(__file__), 'site-theme', 'keep-menu-still.js')
ICONS = os.path.join(os.path.dirname(__file__), 'site-theme', 'icons')


def _run_tool(name):
    """Run build() in a script from docs/tools."""
    spec = importlib.util.spec_from_file_location(
        name.replace('-', '_'), os.path.join(os.path.dirname(__file__), 'docs', 'tools', f'{name}.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.build()


def on_pre_build(config):
    """Regenerate the assurance questions spreadsheet from its page, and the roadmap board from roadmap.yml, so they
    always match."""
    _run_tool('build-csv')
    try:
        _run_tool('build-roadmap')
    except ValueError as error:  # a mistake in roadmap.yml: show the message without a traceback
        raise PluginError(str(error)) from error


def _add_asset(files, config, setting, name, source):
    """Publish `source` as `name` with a fingerprint of its contents added, such as assets/extra.1a2b3c4d.css, and point
    the entry for `name` in mkdocs.yml at it. Without this, a browser that has kept the old file pairs it with the new
    pages after a release, and new parts of the site appear unstyled."""
    with open(source, encoding='utf-8') as f:
        content = f.read()
    stem, extension = posixpath.splitext(name)
    hashed = f'{stem}.{hashlib.sha256(content.encode()).hexdigest()[:8]}{extension}'
    entries = config[setting]
    entries[[str(entry) for entry in entries].index(name)] = hashed  # keep its place: scripts load in this order
    files.append(File.generated(config, hashed, content=content))


def on_files(files, config):
    _load_paths()
    _add_asset(files, config, 'extra_css', 'assets/extra.css', THEME_CSS)
    _add_asset(files, config, 'extra_javascript', 'assets/expand-diagrams.js', THEME_JS)
    _add_asset(files, config, 'extra_javascript', 'assets/keep-menu-still.js', MENU_JS)
    for name in sorted(os.listdir(ICONS)):
        with open(os.path.join(ICONS, name), encoding='utf-8') as f:
            files.append(File.generated(config, f'assets/icons/{name}', content=f.read()))
    docs = config['docs_dir']
    for (role, original), copy in COPIES.items():
        with open(os.path.join(docs, original), encoding='utf-8') as f:
            text = f.read()
        # Leave copies out of search, so it finds each page once: the original.
        content = '---\nsearch:\n  exclude: true\n---\n\n' + _rewrite(text, original, role, copy)
        files.append(File.generated(config, copy, content=content))
    return files


LEADING_COMMENTS = re.compile(r'\A(?:\s*<!--.*?-->)+\s*', re.S)


def on_page_markdown(markdown, page, config, files):
    # MkDocs takes a page's title from its "# heading" only when the heading comes first, so drop the leading
    # comments (such as cspell:ignore) that would otherwise turn "🔑 Manage API credentials" into "Manage api
    # credentials".
    markdown = LEADING_COMMENTS.sub('', markdown)
    src = page.file.src_uri
    if page.is_homepage:
        # The home page's left-hand menu would hold one item, "Start here": the page itself, which the tab above
        # already names. Hide it there. The mobile menu still lists it, as the way back home.
        page.meta['hide'] = ['navigation']
    if src in COPIES.values():
        return markdown
    return _rewrite(markdown, src, _role_of(src), src)


# Emoji. Astral-plane pictographs are always emoji. Symbols in the Basic Multilingual Plane are emoji only with the
# emoji variation selector (U+FE0F), or when Unicode shows them as emoji by default (DEFAULT_EMOJI), so box-drawing
# characters, plain arrows such as →, and the ✓ and ✗ in MARKS stay text. Number keycaps such as 1️⃣ are a digit
# followed by U+20E3.
# DEFAULT_EMOJI is every single-character, fully-qualified emoji below U+10000 in Unicode's emoji-test.txt. Unicode
# adds new emoji only above U+10000, so the list is complete.
DEFAULT_EMOJI = ('\u231A-\u231B\u23E9-\u23EC\u23F0\u23F3\u25FD-\u25FE\u2614-\u2615\u2648-\u2653\u267F\u2693\u26A1'
                 '\u26AA-\u26AB\u26BD-\u26BE\u26C4-\u26C5\u26CE\u26D4\u26EA\u26F2-\u26F3\u26F5\u26FA\u26FD\u2705'
                 '\u270A-\u270B\u2728\u274C\u274E\u2753-\u2755\u2757\u2795-\u2797\u27B0\u27BF\u2B1B-\u2B1C\u2B50\u2B55')
EMOJI = re.compile(
    '(?:[\U0001F000-\U0001FAFF]|[\u2190-\u2BFF]\uFE0F|[' + DEFAULT_EMOJI + ']'
    '|[0-9#*]\uFE0F?\u20E3)'
    '[\U0001F3FB-\U0001F3FF\uFE0F]*(?:\u200D[\U0001F000-\U0001FAFF\u2600-\u27BF]\uFE0F?)*')
LEADING_EMOJI = re.compile(r'\A\s*(?:' + EMOJI.pattern + r')\s*')

# Emoji that carry meaning by their colour, drawn instead as shapes in the site's own colours. Circles match the
# callout colours in site-theme/govuk.css; squares match the diagram key in README.md.
SWATCHES = {
    '🟢': ('circle', 'green'), '🔵': ('circle', 'blue'), '🟣': ('circle', 'purple'),
    '🟡': ('circle', 'yellow'), '🟠': ('circle', 'orange'), '🔴': ('circle', 'red'),
    '🟩': ('square', 'teal'), '🟦': ('square', 'blue'), '🟪': ('square', 'purple'),
    '⬜': ('square', 'grey'), '🟨': ('square', 'amber'), '◽': ('square', 'white'),
}
MARKS = {'✅': ('yes', '✓', 'Yes'), '❌': ('no', '✗', 'No')}

# Text inside these elements is code or diagram source, so its emoji are left alone.
RAW_ELEMENTS = re.compile(r'<(/?)(pre|code|script|style|svg)\b', re.I)


def _style_emoji(match, decorative):
    emoji = match.group(0)
    if emoji in SWATCHES:
        shape, colour = SWATCHES[emoji]
        return (f'<span class="cdp-swatch cdp-swatch--{shape} cdp-swatch--{colour}" role="img" '
                f'aria-label="{colour} {shape}"></span>')
    if emoji in MARKS:
        kind, glyph, label = MARKS[emoji]
        return f'<span class="cdp-mark cdp-mark--{kind}" role="img" aria-label="{label}">{glyph}</span>'
    hidden = ' aria-hidden="true"' if decorative else ''
    return f'<span class="cdp-emoji"{hidden}>{emoji}</span>'


def _theme_emoji(html):
    """Wrap emoji in page text so site-theme/govuk.css can draw them in the site's colours. Leaves tags, attributes,
    code and diagram source untouched. The emoji that starts the page title is decoration, so screen readers skip it."""
    out, depth, in_h1, title_done = [], 0, False, False
    for part in re.split(r'(<[^>]+>)', html):
        if part.startswith('<'):
            raw = RAW_ELEMENTS.match(part)
            if raw:
                depth += -1 if raw.group(1) else 1
            elif re.match(r'<h1\b', part, re.I):
                in_h1 = True
            elif re.match(r'</h1\b', part, re.I):
                in_h1, title_done = False, True
            out.append(part)
        elif depth > 0 or not part:
            out.append(part)
        else:
            decorative = in_h1 and not title_done
            out.append(EMOJI.sub(lambda m: _style_emoji(m, decorative), part))
    return ''.join(out)


DIAGRAM = re.compile(r'<pre class="mermaid">.*?</pre>', re.S)
ICON_TOKENS = re.compile(r'(?:\bicon:[a-z0-9-]+ )+')


def _draw_icons(diagram, page):
    """Turn `icon:sqs ` at the start of a diagram label into that product's icon, from site-theme/icons. Two in a row sit
    side by side. The icon goes inside the box, so the box keeps its shape and its colour from the diagram key.

    Sequence diagrams can't hold images, so their names are only checked here: site-theme/expand-diagrams.js draws the
    icons once Mermaid has drawn the diagram."""
    def images(match):
        out = ''
        for name in re.findall(r'icon:([a-z0-9-]+)', match.group(0)):
            if not os.path.isfile(os.path.join(ICONS, f'{name}.svg')):
                raise PluginError(f'{page.file.src_uri}: no icon called "{name}" in site-theme/icons')
            src = get_relative_url(f'assets/icons/{name}.svg', page.url)
            # Mermaid stretches images to the width of the label, so fix the size here. The label already names the
            # product, so the icon needs no text of its own.
            out += f"&lt;img src='{src}' alt='' style='min-width:48px;max-width:48px;height:48px'&gt;"
        if 'sequenceDiagram' in diagram:
            return match.group(0)
        return f"&lt;span style='display:flex;justify-content:center;gap:6px;margin-bottom:4px'&gt;{out}&lt;/span&gt;"
    return ICON_TOKENS.sub(images, diagram)


def on_page_content(html, page, config, files):
    # A title taken from the page's "# heading" drops its emoji in the menu and the browser tab: a menu of words is
    # quicker to scan, and screen readers don't read out an emoji name before every item. The heading on the page keeps
    # it. Labels written in mkdocs.yml (the tabs, such as "🚀 Start here", and groups such as "🔨 Develop") keep theirs.
    if page.title and page.title == page._title_from_render:
        page.title = LEADING_EMOJI.sub('', page.title)

    # Keep diagram source out of search. Until the browser draws it, a diagram is its Mermaid source in a
    # <pre class="mermaid"> block, so search would match "classDef" and the like. Material's search skips any element
    # marked data-search-exclude, and builds its index after this hook runs.
    html = DIAGRAM.sub(lambda match: _draw_icons(match.group(0), page), html)
    html = html.replace('<pre class="mermaid">', '<pre class="mermaid" data-search-exclude>')
    return _theme_emoji(html)


ARTICLE = re.compile(r'(<article\b.*?</article>)', re.S)


def on_post_page(output, page, config):
    # Grey the emoji in the tabs and menus too. Material writes those from mkdocs.yml after on_page_content, so they're
    # wrapped here, in the finished page. The article was done in on_page_content, and <head> holds no visible text.
    head_end = output.find('</head>') + len('</head>')
    parts = ARTICLE.split(output[head_end:])
    body = ''.join(part if part.startswith('<article') else _theme_emoji(part) for part in parts)
    return output[:head_end] + body


def on_post_template(output, template_name, config):
    # The "page not found" page is built from a template, not a page, so on_post_page doesn't see it.
    if template_name == '404.html':
        head_end = output.find('</head>') + len('</head>')
        return output[:head_end] + _theme_emoji(output[head_end:])
    return output

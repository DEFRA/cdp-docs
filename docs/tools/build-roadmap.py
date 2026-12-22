"""Generate the board in roadmap.md from roadmap.yml.

roadmap.yml is the single source: edit it, then run this. The text around the board is edited in roadmap.md.

    uv run python -I docs/tools/build-roadmap.py

The MkDocs preview also runs it on every build. It only writes the page when its contents change.
"""

import datetime
import html
import os
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, 'roadmap.yml')
TARGET = os.path.join(ROOT, 'roadmap.md')
START = '<!-- roadmap: generated from roadmap.yml by tools/build-roadmap.py; do not edit between these comments -->'
END = '<!-- /roadmap -->'

# Lanes run down the board, and horizons run across each lane. Both are in this order.
LANES = {
    'tooling': 'Quality of Life and Tooling',
    'features': 'Additional Features, Patterns and Integration',
    'core': 'Core Platform Work',
}
OPEN_LANES = set()  # lanes that are open when the page loads, such as {'tooling'}; the rest are folded until opened
HORIZONS = {
    'now': ('Now', '1 to 2 months'),
    'next': ('Next', '3 to 6 months'),
    'later': ('Later', '6 months or more'),
}
DONE = 'done'
STATUSES = {'available': 'Available', 'in-progress': 'In progress'}  # govuk.css adds each one's emoji and colour
REQUIRED = {'title', 'lane', 'horizon'}
OPTIONAL = {'outcome', 'status', 'link'}


def check(data):
    """Every mistake in roadmap.yml, as a list of messages."""
    if not isinstance(data, dict) or not isinstance(data.get('items'), list):
        return ['needs a list called "items"']
    errors = []
    if type(data.get('reviewed')) is not datetime.date:
        errors.append('"reviewed" must be a date, such as 2026-12-22')
    if not isinstance(data.get('example', False), bool):
        errors.append('"example" must be true or false')
    for key in sorted(set(data) - {'reviewed', 'example', 'items'}):
        errors.append(f'unknown setting "{key}"')
    for number, item in enumerate(data['items'], 1):
        if not isinstance(item, dict):
            errors.append(f'item {number}: must have a title, lane and horizon')
            continue
        name = f'item {number} ({item.get("title", "no title")})'
        for key in sorted(REQUIRED | ({'outcome'} & set(item))):
            if not isinstance(item.get(key), str) or not item[key].strip():
                errors.append(f'{name}: needs "{key}", as text')
        for key in sorted(set(item) - REQUIRED - OPTIONAL, key=str):
            errors.append(f'{name}: unknown field "{key}"')
        for key, allowed in (('lane', list(LANES)), ('horizon', [*HORIZONS, DONE])):
            if isinstance(item.get(key), str) and item[key] not in allowed:
                errors.append(f'{name}: {key} "{item[key]}" must be one of: {", ".join(allowed)}')
        if 'status' in item and item['status'] not in list(STATUSES):
            errors.append(f'{name}: status "{item["status"]}" must be one of: {", ".join(STATUSES)}')
        if item.get('horizon') == DONE and item.get('status') == 'in-progress':
            errors.append(f'{name}: can\'t be both done and in-progress')
        if 'link' in item:
            page = str(item['link']).split('#')[0]
            if not page.endswith('.md') or not os.path.isfile(os.path.join(ROOT, page)):
                errors.append(f'{name}: link "{item["link"]}" isn\'t a page in the docs folder')
    return errors


def page_title(link):
    with open(os.path.join(ROOT, link.split('#')[0]), encoding='utf-8') as f:
        heading = next(line for line in f if line.startswith('# '))
    return heading[2:].lstrip('\ufe0f').split(' ', 1)[-1].strip()


def card(item):
    parts = []
    if 'status' in item:
        status = item['status']
        parts.append(f'<span class="roadmap__status roadmap__status--{status}">{STATUSES[status]}</span>')
    parts.append(f'<strong class="roadmap__title">{html.escape(item["title"].strip(), quote=False)}</strong>')
    if 'outcome' in item:
        outcome = html.escape(' '.join(item['outcome'].split()), quote=False)
        parts.append(f'<span class="roadmap__outcome">{outcome}</span>')
    if 'link' in item:
        lead = 'How to use it' if item['horizon'] == DONE or item.get('status') == 'available' else 'Until then'
        parts.append(f'<span class="roadmap__link">{lead}: [{page_title(item["link"])}]({item["link"]})</span>')
    return f'<li class="roadmap__item" markdown="span">{"".join(parts)}</li>'


def cards(items):
    return ['<ul class="roadmap__items" markdown="1">', *map(card, items), '</ul>']


def cell(items):
    """The cards for one lane and horizon: work in progress, then work not started, then available items."""
    if not items:
        return ['<p class="roadmap__empty">Nothing planned</p>']
    order = ['in-progress', None, 'available']
    return cards(sorted(items, key=lambda item: order.index(item.get('status'))))


def board(data):
    reviewed = data['reviewed']
    out = [f'**Last reviewed:** {reviewed.day} {reviewed:%B %Y}', '']
    if data.get('example'):
        out += ['> [!WARNING]', '> **These are example items, not real plans.** They show how the roadmap will look.', '']
    out += ['<div class="roadmap" markdown="1">']
    for lane, lane_name in LANES.items():
        columns = {h: [i for i in data['items'] if (i['lane'], i['horizon']) == (lane, h)] for h in HORIZONS}
        counts = ' · '.join(f'{HORIZONS[h][0]}: {len(items)}' for h, items in columns.items())
        is_open = ' open="open"' if lane in OPEN_LANES else ''
        out += [f'<details class="roadmap__lane"{is_open} markdown="1">',
                f'<summary>{lane_name} <span class="roadmap__counts">{counts}</span></summary>',
                '<div class="roadmap__columns" markdown="1">']
        for horizon, items in columns.items():
            name, period = HORIZONS[horizon]
            out += ['<div class="roadmap__column" markdown="1">',
                    f'<p class="roadmap__horizon">{name} <span class="roadmap__period">{period}</span></p>',
                    *cell(items), '</div>']
        out += ['</div>', '</details>']
    out += ['</div>']
    done = [i for i in data['items'] if i['horizon'] == DONE]
    if done:
        out += ['', '## Recently delivered', '', '<div class="roadmap-done" markdown="1">', *cards(done), '</div>']
    return '\n'.join(out)


def build():
    """Update roadmap.md, and return the number of items. Raises ValueError if roadmap.yml has a mistake."""
    with open(SOURCE, encoding='utf-8') as f:
        try:
            data = yaml.safe_load(f)
        except yaml.YAMLError as error:
            raise ValueError(f'roadmap.yml is not valid YAML: {error}') from error
    errors = check(data)
    if errors:
        raise ValueError('roadmap.yml has mistakes:\n' + '\n'.join(f'  - {error}' for error in errors))
    with open(TARGET, encoding='utf-8') as f:
        current = f.read()
    if START not in current or END not in current:
        raise ValueError('roadmap.md has lost the comments that mark where the board goes')
    before, rest = current.split(START, 1)
    after = rest.split(END, 1)[1]
    text = f'{before}{START}\n\n{board(data)}\n\n{END}{after}'
    if text != current:  # only write on a change, so the MkDocs preview doesn't rebuild in a loop
        with open(TARGET, 'w', encoding='utf-8') as f:
            f.write(text)
    return len(data['items'])


if __name__ == '__main__':
    try:
        print(f'Wrote {build()} roadmap items to docs/roadmap.md')
    except ValueError as error:
        sys.exit(str(error))

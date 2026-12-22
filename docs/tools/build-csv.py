"""Generate security/assurance-questions.csv from the tables in security/assurance-questions.md.

The page is the single source: edit the tables there, then run this, so the spreadsheet download always matches.

    python3 -I docs/tools/build-csv.py

The MkDocs preview also runs it on every build. It only writes the file when its contents change.
"""

import csv
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, 'security', 'assurance-questions.md')
TARGET = os.path.join(ROOT, 'security', 'assurance-questions.csv')


def plain(cell):
    """Turn a Markdown table cell into plain text: keep link text and email addresses, drop formatting."""
    cell = re.sub(r'\[([^\]]+)\]\(mailto:[^)]+\)', r'\1', cell)
    cell = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', cell)
    return cell.replace('**', '').replace('`', '').replace('🟦', '').replace('🟩', '').strip()


def rows():
    area = ''
    with open(SOURCE, encoding='utf-8') as f:
        for line in f:
            if line.startswith('## '):
                area = line[3:].strip()
            cells = [c.strip() for c in line.strip().strip('|').split('|')] if line.startswith('| ') else []
            # Question rows start with an ID such as H1 or D10.
            if len(cells) == 4 and re.fullmatch(r'[A-Z]\d+', cells[0]):
                yield [cells[0], area] + [plain(c) for c in cells[1:]]


def build():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['ID', 'Area', 'Question', 'Answer', 'Who answers'])
    count = 0
    for row in rows():
        writer.writerow(row)
        count += 1
    text = out.getvalue()
    # utf-8-sig adds the byte-order mark Excel needs to show non-ASCII characters correctly, and strips it on reading.
    current = open(TARGET, encoding='utf-8-sig').read() if os.path.exists(TARGET) else None
    if text != current:  # only write on a change, so the MkDocs preview doesn't rebuild in a loop
        with open(TARGET, 'w', encoding='utf-8-sig') as f:
            f.write(text)
    return count


if __name__ == '__main__':
    print(f'Wrote {build()} questions to {os.path.relpath(TARGET, os.path.dirname(ROOT))}')

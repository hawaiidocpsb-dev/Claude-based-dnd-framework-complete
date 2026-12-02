#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""srd.py - lookup tool for the local SRD 5.2.1 corpus (D&D 2024 rules).

WHY THIS EXISTS
    A rules PDF consulted by page-hunting costs a lot of context per ruling and
    invites the DM to answer from memory instead. srd/ holds the full 2024 SRD
    5.2.1 as markdown (downloaded by the user - it is not shipped with this
    framework), and this tool indexes and serves it by name, so a ruling costs
    one command and never costs the whole file in context.

    The corpus is NOT part of the object graph. It is reference. A spell or
    monster becomes a campaign object (abilities/, creatures/) the first time it
    is USED in play, carrying this table's own ruling; the corpus is where that
    object's mechanics are sourced from.

USAGE
    python3 _tools/srd.py build                  # (re)build srd/_index.json
    python3 _tools/srd.py "scorching ray"        # print the entry
    python3 _tools/srd.py --kind monster goblin
    python3 _tools/srd.py --list spell           # every spell name
    python3 _tools/srd.py --list                 # counts by kind
    python3 _tools/srd.py --search "opportunity attack"
    python3 _tools/srd.py --brief "fire bolt"    # first 12 lines only
    python3 _tools/srd.py --raw goblin            # keep the original HTML tables

LICENCE
    srd/ (supplied by the user) contains material from the System Reference Document
    5.2.1, (c) 2024 Wizards of the Coast LLC, used under CC BY 4.0. See srd/LICENSE.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRD = os.path.join(ROOT, 'srd')
INDEX = os.path.join(SRD, '_index.json')

# file -> (kind, the heading level at which an ENTITY lives in that file)
FILE_KIND = {
    'spells.md':             ('spell', 4),
    'monsters-A-Z.md':       ('monster', 3),
    'animals.md':            ('animal', 2),   # the animals file keys its entities at '## ' (at 3, nothing from it was ever indexed)
    'magic-items.md':        ('magic-item', 4),
    'equipment.md':          ('equipment', 4),
    'feats.md':              ('feat', 3),
    'classes.md':            ('class', 3),
    'character-creation.md': ('character', 3),
    'character-origins.md':  ('species', 3),
    'rules-glossary.md':     ('rule', 4),
    'playing-the-game.md':   ('rule', 3),
    'gameplay-toolbox.md':   ('rule', 3),
    'monsters.md':           ('rule', 3),
}
# headings that are structure, not entities
NOT_ENTITIES = re.compile(
    r'^(traits|actions|bonus actions|reactions|legendary actions|gear|'
    r'spellcasting|description|table|variant)s?$', re.I)


def build():
    entries = []
    for fname, (kind, level) in sorted(FILE_KIND.items()):
        path = os.path.join(SRD, fname)
        if not os.path.exists(path):
            continue
        text = open(path, encoding='utf-8').read()
        heads = [(m.start(), len(m.group(1)), m.group(2).strip())
                 for m in re.finditer(r'^(#{1,6}) (.+)$', text, re.M)]
        for i, (pos, lvl, name) in enumerate(heads):
            if lvl != level or NOT_ENTITIES.match(name):
                continue
            end = len(text)
            for pos2, lvl2, _ in heads[i + 1:]:
                if lvl2 <= lvl:
                    end = pos2
                    break
            body = text[pos:end].strip()
            if len(body) < 40:
                continue
            blurb = ''
            for ln in body.splitlines()[1:]:
                ln = ln.strip()
                if ln and not ln.startswith('#'):
                    blurb = re.sub(r'[*_`<>]|</?br/?>', '', ln)[:110]
                    break
            entries.append({'name': name, 'kind': kind, 'file': fname,
                            'start': pos, 'end': end, 'blurb': blurb})
    entries.sort(key=lambda e: (e['kind'], e['name'].lower()))
    with open(INDEX, 'w', encoding='utf-8') as f:
        json.dump({'srd': '5.2.1', 'entries': entries}, f, indent=0)
    return entries


def load():
    if not os.path.exists(INDEX):
        return build()
    return json.load(open(INDEX, encoding='utf-8'))['entries']


CELL = re.compile(r'<t[dh][^>]*>(.*?)</t[dh]>', re.S | re.I)
ROW = re.compile(r'<tr[^>]*>(.*?)</tr>', re.S | re.I)
TABLE = re.compile(r'<table[^>]*>.*?</table>', re.S | re.I)


def _clean(s):
    s = re.sub(r'<[^>]+>', '', s)
    return ' '.join(s.split())


def flatten_table(m):
    """Collapse an HTML table to compact text.

    The SRD renders every monster's six ability scores as a twelve-column HTML
    table - about forty lines of markup for six numbers, which would otherwise
    cost more context than the rest of the stat block put together. The
    ability-score layout gets a purpose-built one-liner; anything else falls
    back to pipe-separated rows.
    """
    rows = [[_clean(c) for c in CELL.findall(r)] for r in ROW.findall(m.group(0))]
    rows = [r for r in rows if any(c for c in r)]
    if not rows:
        return ''
    # ability-score layout: repeating groups of (LABEL, score, mod, save)
    abil = []
    for r in rows:
        if len(r) == 12 and all(len(r[i]) == 3 and r[i].isalpha() for i in (0, 4, 8)):
            for k in (0, 4, 8):
                abil.append('%s %s (%s, save %s)' % (r[k], r[k + 1], r[k + 2], r[k + 3]))
    if abil:
        return '**' + '  |  '.join(abil) + '**'
    return '\n'.join(' | '.join(r) for r in rows)


def body(e, raw=False):
    text = open(os.path.join(SRD, e['file']), encoding='utf-8').read()
    out = text[e['start']:e['end']].rstrip()
    if not raw:
        out = TABLE.sub(flatten_table, out)
        out = re.sub(r'\s*<br/?>', '', out)
        out = re.sub(r'\n{3,}', '\n\n', out)
    return out.rstrip()


def find(entries, query, kind=None):
    q = query.lower().strip()
    pool = [e for e in entries if not kind or e['kind'] == kind]
    exact = [e for e in pool if e['name'].lower() == q]
    if exact:
        return exact
    starts = [e for e in pool if e['name'].lower().startswith(q)]
    if starts:
        return starts
    return [e for e in pool if q in e['name'].lower()]


def main():
    argv = sys.argv[1:]
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == 'build':
        e = build()
        kinds = {}
        for x in e:
            kinds[x['kind']] = kinds.get(x['kind'], 0) + 1
        print('indexed %d entries from SRD 5.2.1:' % len(e))
        for k in sorted(kinds):
            print('   %-12s %4d' % (k, kinds[k]))
        return 0

    kind = None
    if '--kind' in argv:
        i = argv.index('--kind')
        kind = argv[i + 1]
        del argv[i:i + 2]
    brief = '--brief' in argv
    if brief:
        argv.remove('--brief')
    raw = '--raw' in argv
    if raw:
        argv.remove('--raw')

    entries = load()

    if '--list' in argv:
        i = argv.index('--list')
        want = argv[i + 1] if len(argv) > i + 1 else kind
        if not want:
            kinds = {}
            for x in entries:
                kinds[x['kind']] = kinds.get(x['kind'], 0) + 1
            print('SRD 5.2.1 - %d entries' % len(entries))
            for k in sorted(kinds):
                print('   %-12s %4d' % (k, kinds[k]))
            return 0
        names = [e['name'] for e in entries if e['kind'] == want]
        print('%s (%d):' % (want, len(names)))
        print(', '.join(names))
        return 0

    if '--search' in argv:
        i = argv.index('--search')
        needle = ' '.join(argv[i + 1:]).lower()
        hits = 0
        for fname in sorted(FILE_KIND):
            path = os.path.join(SRD, fname)
            if not os.path.exists(path):
                continue
            for n, ln in enumerate(open(path, encoding='utf-8'), 1):
                if needle in ln.lower():
                    print('%s:%d: %s' % (fname, n, ln.strip()[:160]))
                    hits += 1
                    if hits >= 40:
                        print('... (truncated at 40 hits)')
                        return 0
        if not hits:
            print('no match for %r' % needle)
        return 0

    hits = find(entries, ' '.join(argv), kind)
    if not hits:
        print('no SRD entry matching %r%s' % (' '.join(argv),
                                              ' of kind %s' % kind if kind else ''))
        return 1
    if len(hits) > 6:
        print('%d matches - narrow it, or use --kind:' % len(hits))
        for e in hits[:30]:
            print('   [%s] %s' % (e['kind'], e['name']))
        return 0
    for e in hits:
        print('=== %s  [%s | srd/%s] ===' % (e['name'], e['kind'], e['file']))
        b = body(e, raw=raw)
        if brief:
            b = '\n'.join(b.splitlines()[:12])
        print(b)
        print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
# FILE-END · S0 · 2026-11-29

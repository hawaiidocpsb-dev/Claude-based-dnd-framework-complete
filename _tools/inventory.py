#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""inventory.py - the company's item inventory as data, with the markdown and the Register rendered from it.

WHY (the player asked for "inventory management"): the CURRENT INVENTORY in items/_itemindex.md was a
three-hundred-line markdown table edited by hand at every beat; the consumable counts lived in prose; the
Register page (the player-facing list of what the company owns) was rebuilt from the table by hand. Four items and an eleven-line sale list were lost
to exactly that. Now the ONE BODY is state/inventory.json; the markdown section and the Register are RENDERED.

    python3 _tools/inventory.py import            # one-time: parse the CURRENT INVENTORY markdown into state/inventory.json
    python3 _tools/inventory.py list [--section S] [--who W] [--grep TEXT] [--gone]
    python3 _tools/inventory.py show <id|name>
    python3 _tools/inventory.py add <section> "<item>" [--who W] [--attuned yes|no] [--notes N] [--since S{N}.{M}] [--file item-x.md] [--name N] [--how H]
    python3 _tools/inventory.py move <id|name> --to <section> [--who W] [--attuned yes|no] [--note "..."] [--since S{N}.{M}]
    python3 _tools/inventory.py note <id|name> "<text appended to notes>" [--since S{N}.{M}]
    python3 _tools/inventory.py spend <id|name> <n> [--since S{N}.{M}]      # decrements the first count in the row (charges/measures/x N)
    python3 _tools/inventory.py gone <id|name> "<where it went>" --since S{N}.{M}
    python3 _tools/inventory.py stamp S{N}                              # inventory_stamp (the close re-reads and stamps)
    python3 _tools/inventory.py render                                  # rewrite items/_itemindex.md ## CURRENT INVENTORY from the JSON
    python3 _tools/inventory.py register [out.html]                     # the player-facing Register page
    python3 _tools/inventory.py how <id|name> "<how it works, one line>" [--name "<short name>"]   # the Register's two fields
    python3 _tools/inventory.py how-import <map.json>                   # {id: {name, how}} in bulk
    python3 _tools/inventory.py check                                   # JSON well-formed; rendered section current; files mapped

Every write command re-renders the markdown automatically, so the two never drift. Sections are the inventory's own
(ON THE PERSON, IN THE PACK, THE VAULT, ...); `python3 _tools/inventory.py sections` lists them. Names match by
id (r0123) or by case-insensitive substring of the item text (must be unique; quote it).
"""
import os, re, sys, json, io, html, datetime, hashlib, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, 'state', 'inventory.json')
IDX_PATH = os.path.join(ROOT, 'items', '_itemindex.md')
GONE = 'GONE'
FILES = 'FILES'
# The player-facing Register page: name it for your company's home or ship or guild hall.
REGISTER_TITLE = os.environ.get('REGISTER_TITLE', 'The Company Register')
REGISTER_FILE = 'company-register.html'


def load():
    with io.open(JSON_PATH, encoding='utf-8') as f:
        return json.load(f)


def save(L):
    L['meta']['updated'] = datetime.date.today().isoformat()
    with io.open(JSON_PATH, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(L, f, indent=1, ensure_ascii=False)
        f.write('\n')


def next_id(L):
    n = max([int(r['id'][1:]) for r in L['rows']] + [0]) + 1
    return 'r%04d' % n


# ------------------------------------------------------------------ import (one-time, from the markdown)
def cells(line):
    parts = line.strip()
    assert parts.startswith('|')
    body = parts[1:-1] if parts.endswith('|') else parts[1:]
    out, cur, esc = [], '', False
    for ch in body:
        if ch == '\\' and not esc:
            esc = True; cur += ch; continue
        if ch == '|' and not esc:
            out.append(cur.strip()); cur = ''
        else:
            cur += ch
        esc = False
    out.append(cur.strip())
    return out


def do_import():
    s = io.open(IDX_PATH, encoding='utf-8').read()
    head_i = s.index('## CURRENT INVENTORY')
    end_i = s.find('\n## ', head_i + 5)
    if end_i < 0: end_i = len(s)
    block = s[head_i:end_i]
    lines = block.split('\n')
    # preamble = everything before the first '### '
    first = next(i for i, l in enumerate(lines) if l.startswith('### '))
    preamble = '\n'.join(lines[:first]).rstrip('\n')
    m = re.search(r'inventory_stamp:\s*([^\s*`]+)', preamble)
    stamp = m.group(1) if m else 'S0'
    L = dict(meta=dict(stamp=stamp, heading=lines[0], preamble=preamble, imported=datetime.date.today().isoformat(),
                       note='ONE BODY for where every item is. Edit through _tools/inventory.py; the markdown section is rendered.'),
             sections=[], rows=[])
    cur = None; rid = 0
    for l in lines[first:]:
        if l.startswith('### '):
            title = l[4:].strip()
            key = re.sub(r'[^A-Z0-9]+', ' ', re.sub(r'\*|\(.*', '', title).upper()).strip()
            key = key.split(' —')[0].strip()
            # short keys
            short = title.split(' —')[0].split(' *(')[0].split(' (')[0].strip().strip('*').strip()
            if short.startswith('⚠ [VERIFY]'): short = 'VERIFY'
            if short.startswith('FILES'): short = FILES
            cur = dict(key=short, title=title, headers=None, pre=[], post=[])
            L['sections'].append(cur); continue
        if cur is None:
            continue
        if l.startswith('|') and set(l.replace('|', '').strip()) <= set('-: '):
            continue  # the separator row
        if l.startswith('|'):
            c = cells(l)
            if cur['headers'] is None:
                cur['headers'] = c; continue
            if cur['key'] == FILES:
                continue  # derived; regenerated from the rows' file field
            rid += 1
            row = dict(id='r%04d' % rid, section=cur['key'], cells=c, status='gone' if cur['key'] == GONE else 'current')
            L['rows'].append(row)
        else:
            (cur['pre'] if cur['headers'] is None else cur['post']).append(l)
    # a section whose rows carry more cells than its header row: widen the header (the source table was ragged)
    for cur in L['sections']:
        if cur['headers'] is None: continue
        mx = max([len(r['cells']) for r in L['rows'] if r['section'] == cur['key']] + [len(cur['headers'])])
        while len(cur['headers']) < mx: cur['headers'].append('')
    # seed the file mapping from the old FILES -> INVENTORY table by name match
    ftab = block.split('### FILES', 1)[1] if '### FILES' in block else ''
    fmap = {}
    for l in ftab.split('\n'):
        if l.startswith('| item-'):
            c = cells(l); fmap[c[0]] = (c[1], c[2] if len(c) > 2 else '')
    def words(x):
        return set(w for w in re.sub(r'[^a-z0-9 ]', ' ', x.lower()).split() if len(w) > 2 and w not in ('the', 'and', 'of', 'plus', 'item'))
    for fn, (sec, note) in fmap.items():
        fw = words(fn.replace('item-', '').replace('.md', '').replace('-', ' '))
        best, bs = None, 0
        for r in L['rows']:
            if r['status'] != 'current': continue
            rw = words(r['cells'][0] if r['section'] != 'THE VAULT' else r['cells'][1])
            sc = len(fw & rw) / max(1, len(fw))
            if sc > bs: best, bs = r, sc
        if best is not None and bs >= 0.6:
            best.setdefault('files', []).append(fn)
        else:
            L.setdefault('unmapped_files', {})[fn] = dict(section=sec, note=note)
    save(L)
    print('imported %d rows in %d sections; %d files mapped, %d unmapped (state/inventory.json "unmapped_files")' % (
        len(L['rows']), len(L['sections']), sum(len(r.get('files', [])) for r in L['rows']), len(L.get('unmapped_files', {}))))


# ------------------------------------------------------------------ helpers
def sec(L, key):
    for s in L['sections']:
        if s['key'].lower() == key.lower() or s['key'].lower().startswith(key.lower()):
            return s
    sys.exit('no such section: %r (python3 _tools/inventory.py sections)' % key)


def col(s, name):
    hs = [h.lower() for h in (s['headers'] or [])]
    for i, h in enumerate(hs):
        if h == name or h.startswith(name):
            return i
    return None


def item_text(L, r):
    s = sec(L, r['section']); i = col(s, 'item')
    return r['cells'][i if i is not None else 0]


def find(L, q, allow_gone=False):
    if re.fullmatch(r'r\d{4}', q):
        for r in L['rows']:
            if r['id'] == q: return r
        sys.exit('no row ' + q)
    ql = q.lower()
    hits = [r for r in L['rows'] if (allow_gone or r['status'] == 'current') and ql in re.sub(r'\*', '', item_text(L, r)).lower()]
    if len(hits) == 1: return hits[0]
    if not hits: sys.exit('no row matches %r' % q)
    sys.exit('%d rows match %r - be more specific or use the id:\n  ' % (len(hits), q) + '\n  '.join('%s  %s' % (r['id'], re.sub(r'\*', '', item_text(L, r))[:80]) for r in hits))


def set_cell(L, r, name, value, append=False):
    s = sec(L, r['section']); i = col(s, name)
    if i is None:
        return False
    while len(r['cells']) <= i: r['cells'].append('')
    r['cells'][i] = (r['cells'][i] + (' · ' if r['cells'][i] else '') + value) if append else value
    return True


def relocate(L, r, to_key):
    """Move a row between sections, re-shaping its cells to the target headers by name."""
    src = sec(L, r['section']); dst = sec(L, to_key)
    old = dict(zip([h.lower() for h in src['headers']], r['cells']))
    new = []
    for h in dst['headers']:
        hl = h.lower()
        v = old.get(hl, '')
        if not v:
            for k in old:
                if (hl.startswith(k[:4]) or k.startswith(hl[:4])) and k not in ('item',):
                    v = old[k]; break
        new.append(v)
    # the item text always carries over
    ii = col(dst, 'item'); si = col(src, 'item')
    new[ii if ii is not None else 0] = r['cells'][si if si is not None else 0]
    r['cells'] = new; r['section'] = dst['key']
    r['status'] = 'gone' if dst['key'] == GONE else 'current'


COUNT = re.compile(r'(\*\*)?(\d+)(\*\*)?(\s*(?:charges?|measures?|doses?|uses?|vials?|days?)\b|\s*(?:×|x)\s*)', re.I)
COUNT2 = re.compile(r'(?:×|x)\s*(\d+)\b')


def spend(L, r, n):
    for i, c in enumerate(r['cells']):
        m = COUNT.search(c)
        if m:
            v = int(m.group(2)) - n
            if v < 0: sys.exit('only %d left in %r' % (int(m.group(2)), c[:60]))
            r['cells'][i] = c[:m.start(2)] + str(v) + c[m.end(2):]
            return v
        m = COUNT2.search(c)
        if m:
            v = int(m.group(1)) - n
            if v < 0: sys.exit('only %d left' % int(m.group(1)))
            r['cells'][i] = c[:m.start(1)] + str(v) + c[m.end(1):]
            return v
    sys.exit('no count found in row %s - use `note` to record the spend' % r['id'])


# ------------------------------------------------------------------ render
def render_block(L):
    out = [L['meta']['heading']]
    pre = re.sub(r'inventory_stamp:\s*[^\s*`]+', 'inventory_stamp: %s' % L['meta']['stamp'], L['meta']['preamble'].split('\n', 1)[1])
    out.append(pre)
    out.append('')
    out.append('*⚙ RENDERED from `state/inventory.json` by `python3 _tools/inventory.py render`. **Do not hand-edit this section** — edit the JSON through the tool (`add` / `move` / `note` / `spend` / `gone`) and it re-renders itself. `inventory_check.py` fails the close if this section is stale.*')
    out.append('')
    for s in L['sections']:
        out.append('### ' + s['title'])
        out.extend(s['pre'])
        if s['key'] == FILES:
            out.append('| file | inventory section | note |'); out.append('|---|---|---|')
            rows = []
            for r in L['rows']:
                for fn in r.get('files', []):
                    who = ''
                    wi = col(sec(L, r['section']), 'who')
                    if wi is not None and wi < len(r['cells']): who = ' — ' + re.sub(r'\*', '', r['cells'][wi])
                    rows.append('| %s | %s%s | %s |' % (fn, r['section'], who, r['id'] + ('' if r['status'] == 'current' else ' (GONE)')))
            for fn, d in sorted(L.get('unmapped_files', {}).items()):
                rows.append('| %s | %s | %s |' % (fn, d['section'], (d['note'] + ' ' if d['note'] else '') + '⚠ not linked to a row — `inventory.py link`'))
            out.extend(sorted(rows))
        elif s['headers']:
            out.append('| ' + ' | '.join(s['headers']) + ' |')
            out.append('|' + '---|' * len(s['headers']))
            for r in L['rows']:
                if r['section'] == s['key']:
                    c = list(r['cells']) + [''] * (len(s['headers']) - len(r['cells']))
                    out.append('| ' + ' | '.join(c) + ' |')
        out.extend(s['post'])
        if out[-1].strip():
            out.append('')
    return '\n'.join(out).rstrip('\n') + '\n'


def render():
    L = load()
    s = io.open(IDX_PATH, encoding='utf-8').read()
    head_i = s.index('## CURRENT INVENTORY')
    end_i = s.find('\n## ', head_i + 5)
    if end_i < 0: end_i = len(s)
    new = s[:head_i] + render_block(L) + s[end_i:]
    new = re.sub(r'FILE-(START|END) · [^·]+ · \d{4}-\d{2}-\d{2}', lambda m: 'FILE-%s · %s · %s' % (m.group(1), stamp_label(L), datetime.date.today().isoformat()), new)
    with io.open(IDX_PATH, 'w', encoding='utf-8', newline='\n') as f:
        f.write(new)
    raw = open(IDX_PATH, 'rb').read()
    assert raw.count(b'\x00') == 0 and b'FILE-END' in raw.strip().splitlines()[-1]
    print('rendered items/_itemindex.md ## CURRENT INVENTORY (%d current rows, %d gone)' % (
        sum(r['status'] == 'current' for r in L['rows']), sum(r['status'] == 'gone' for r in L['rows'])))


def stamp_label(L):
    return L['meta']['stamp']


def section_hash():
    s = io.open(IDX_PATH, encoding='utf-8').read()
    head_i = s.index('## CURRENT INVENTORY'); end_i = s.find('\n## ', head_i + 5)
    return hashlib.sha1(s[head_i:end_i].encode('utf-8')).hexdigest()


def check():
    L = load()
    fails = []
    if section_hash() != hashlib.sha1(render_block(L).rstrip('\n').encode('utf-8')).hexdigest():
        # tolerate trailing-newline differences only
        s = io.open(IDX_PATH, encoding='utf-8').read(); head_i = s.index('## CURRENT INVENTORY'); end_i = s.find('\n## ', head_i + 5)
        if s[head_i:end_i].strip() != render_block(L).strip():
            fails.append('items/_itemindex.md ## CURRENT INVENTORY is STALE against state/inventory.json - run `python3 _tools/inventory.py render`')
    files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'items', '**', 'item-*.md'), recursive=True) if not p.endswith('_history.md'))  # history twins carry no row
    mapped = set(fn for r in L['rows'] for fn in r.get('files', [])) | set(L.get('unmapped_files', {}))
    missing = [f for f in files if f not in mapped]
    if missing: fails.append('item file(s) with no inventory row or unmapped entry: ' + ', '.join(missing))
    ghosts = sorted(f for f in mapped if f not in files)
    if ghosts: fails.append('inventory names file(s) that do not exist: ' + ', '.join(ghosts))
    for r in L['rows']:
        if r['status'] == 'current' and r['section'] == GONE: fails.append('row %s is in GONE but marked current' % r['id'])
    print('[INFO] inventory.json: %d rows (%d current) · stamp %s · %d files linked · %d unmapped' % (
        len(L['rows']), sum(r['status'] == 'current' for r in L['rows']), L['meta']['stamp'], len(mapped) - len(L.get('unmapped_files', {})), len(L.get('unmapped_files', {}))))
    for f in fails: print('[FAIL] ' + f)
    return 1 if fails else 0


# ------------------------------------------------------------------ the Register (player page)
def row_name(L, r):
    """The short player-facing name (row field 'name'); fallback: the item cell, cut at its first dash or paren, 80 chars."""
    if r.get('name'): return r['name']
    s = sec(L, r['section']); i = col(s, 'item'); x = re.sub(r'\*', '', r['cells'][i if i is not None else 0])
    x = re.split(r' [-—(]| \(|: ', x)[0]
    return x[:80]


def row_how(L, r):
    """How the item works, in a line (row field 'how'); fallback: the notes' first sentence, 160 chars."""
    if r.get('how'): return r['how']
    s = sec(L, r['section']); i = col(s, 'note')
    x = re.sub(r'\*', '', r['cells'][i]) if i is not None and i < len(r['cells']) else ''
    x = re.split(r'(?<=[.;])\s', x)[0]
    return x[:160] + ('…' if len(x) > 160 else '')


def register(out=None):
    L = load()
    out = out or os.path.join(ROOT, '_art', 'player', REGISTER_FILE)
    def md(x):
        x = html.escape(re.sub(r'\*', '', x))
        return x
    parts = ['<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title>' % html.escape(REGISTER_TITLE),
             '<style>:root{--bg:#f6f1e7;--ink:#2b241c;--rule:#c9b99a;--accent:#7a2e1d}@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#1e1a15;--ink:#e8dfcf;--rule:#4a4034;--accent:#e0a070}}',
             'body{background:var(--bg);color:var(--ink);font:16px/1.45 Georgia,serif;margin:0;padding:16px;max-width:1100px;margin:auto}h1{font-variant:small-caps;letter-spacing:.04em;border-bottom:2px solid var(--accent);padding-bottom:6px}h2{font-variant:small-caps;color:var(--accent);margin-top:28px}',
             'table{border-collapse:collapse;width:100%;font-size:14px}th,td{border-bottom:1px solid var(--rule);padding:6px 8px;text-align:left;vertical-align:top}th{font-weight:600}small{opacity:.7}</style></head><body>',
             '<h1>%s</h1>' % html.escape(REGISTER_TITLE) + '<p><small>Where everything the company owns is now — rendered from the inventory, stamp %s, %s. Sections in the company\'s own order.</small></p>' % (html.escape(L['meta']['stamp']), datetime.date.today().isoformat())]
    for s in L['sections']:
        if s['key'] in (FILES, 'VERIFY'): continue
        rows = [r for r in L['rows'] if r['section'] == s['key']]
        if not rows: continue
        parts.append('<h2>%s</h2>' % md(s['title'].split(' *(')[0]))
        # The player's ruling: the notes were too detailed - mostly the Register just needs how the items work:
        # the Register shows each row's short NAME and HOW (row fields), never the history in the cells.
        wi = col(s, 'who'); ai = col(s, 'attun')
        hdr = ['Item'] + (['Who'] if wi is not None else []) + (['Attuned'] if ai is not None else []) + ['How it works']
        parts.append('<table><tr>' + ''.join('<th>%s</th>' % h for h in hdr) + '</tr>')
        for r in rows:
            c = list(r['cells']) + [''] * (len(s['headers']) - len(r['cells']))
            cells = [md(row_name(L, r))]
            if wi is not None: cells.append(md(c[wi]))
            if ai is not None: cells.append(md(c[ai]))
            cells.append(md(row_how(L, r)))
            parts.append('<tr>' + ''.join('<td>%s</td>' % x for x in cells) + '</tr>')
        parts.append('</table>')
    parts.append('</body></html>')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(parts))
    print('register written:', os.path.relpath(out, ROOT), '(run firewall_check before publishing)')


# ------------------------------------------------------------------ CLI
def opt(args, name, default=None):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 0
    cmd = a.pop(0)
    if cmd == 'import': return do_import()
    if cmd == 'render': return render()
    if cmd == 'check': return check()
    if cmd == 'register': return register(a[0] if a else None)
    L = load()
    if cmd == 'sections':
        for s in L['sections']:
            print('%-16s  %s  [%s]' % (s['key'], s['title'][:70], ', '.join(s['headers'] or [])))
        return 0
    if cmd == 'list':
        section = opt(a, '--section'); who = opt(a, '--who'); g = opt(a, '--grep'); gone = '--gone' in a
        for r in L['rows']:
            if (r['status'] == 'gone') != gone: continue
            if section and not r['section'].lower().startswith(section.lower()): continue
            s = sec(L, r['section']); wi = col(s, 'who')
            w = r['cells'][wi] if wi is not None and wi < len(r['cells']) else ''
            if who and who.lower() not in w.lower(): continue
            line = re.sub(r'\*', '', ' | '.join(r['cells']))
            if g and g.lower() not in line.lower(): continue
            print('%s  [%s] %s' % (r['id'], r['section'], line[:150]))
        return 0
    if cmd == 'show':
        r = find(L, a[0], allow_gone=True); s = sec(L, r['section'])
        print(r['id'], r['section'], r['status'])
        for h, c in zip(s['headers'], r['cells']): print('  %-14s %s' % (h + ':', c))
        if r.get('files'): print('  files:', ', '.join(r['files']))
        return 0
    since = opt(a, '--since')
    if cmd == 'add':
        s = sec(L, a[0]); item = a[1]
        r = dict(id=next_id(L), section=s['key'], cells=[''] * len(s['headers']), status='gone' if s['key'] == GONE else 'current')
        r['cells'][col(s, 'item') or 0] = item
        for nm, key in (('--who', 'who'), ('--attuned', 'attun'), ('--notes', 'note'), ('--notes', 'where')):
            v = opt(a, nm)
            if v is not None: set_cell(L, r, key, ('✅' if v == 'yes' else '—') if key == 'attun' else v)
        if since: set_cell(L, r, 'since', since) or set_cell(L, r, 'last', since) or set_cell(L, r, 'when', since)
        fn = opt(a, '--file')
        if fn: r['files'] = [fn]
        for nm in ('name', 'how'):
            v = opt(a, '--' + nm)
            if v: r[nm] = v
        L['rows'].append(r); save(L); render(); print('added', r['id']); return 0
    if cmd in ('move', 'gone', 'note', 'spend', 'link'):
        r = find(L, a[0])
        if cmd == 'move':
            to = opt(a, '--to'); relocate(L, r, to)
            for nm, key in (('--who', 'who'), ('--attuned', 'attun'), ('--note', 'note')):
                v = opt(a, nm)
                if v is not None: set_cell(L, r, key, ('✅' if v == 'yes' else '—') if key == 'attun' else v, append=(key == 'note'))
        elif cmd == 'gone':
            relocate(L, r, GONE); set_cell(L, r, 'where', a[1])
        elif cmd == 'note':
            set_cell(L, r, 'note', a[1], append=True) or (r['cells'].__setitem__(0, r['cells'][0] + ' — ' + a[1]))
        elif cmd == 'spend':
            left = spend(L, r, int(a[1])); print('%s: %d left' % (r['id'], left))
        elif cmd == 'link':
            r.setdefault('files', []).append(a[1]); L.get('unmapped_files', {}).pop(a[1], None)
        if since:
            set_cell(L, r, 'since', since, append=True) or set_cell(L, r, 'last', since, append=True) or set_cell(L, r, 'when', since)
        save(L); render(); print(cmd, r['id'], 'ok'); return 0
    if cmd == 'how':
        r = find(L, a[0], allow_gone=True); nm = opt(a, '--name')
        if len(a) > 1: r['how'] = a[1]
        if nm: r['name'] = nm
        save(L); print('how', r['id'], 'ok'); return 0
    if cmd == 'how-import':
        m = json.load(io.open(a[0], encoding='utf-8')); n = 0
        for r in L['rows']:
            v = m.get(r['id'])
            if v:
                if v.get('name'): r['name'] = v['name']
                if v.get('how'): r['how'] = v['how']
                n += 1
        save(L); print('how-import: %d rows' % n); return 0
    if cmd == 'stamp':
        L['meta']['stamp'] = a[0]; save(L); render(); return 0
    print('unknown command', cmd); return 2


if __name__ == '__main__':
    sys.exit(main() or 0)
# FILE-END · S0 · 2026-11-29

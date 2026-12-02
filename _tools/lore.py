#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""lore.py - look things up in the campaign's sourcebooks by name, page or text.

The sourcebooks the owner has bought are extracted page by page into sealed archives (`_<slug>_text.md`,
under `_sources/text/` for setting books, or inside `modules/<slug>/` for an adventure). This serves ONE
section at a time, the way `_tools/srd.py` serves the 2024 SRD: never load an archive whole. The section
index is rebuilt in memory on every call (a fraction of a second), so there is no index file to go stale
and none for the firewall to police.

The books are registered in `_sources/books.json` (git-ignored with the rest of `_sources/`), one entry
per book key:

  {"GAZ":  {"file": "canon/setting-gazetteer.md", "title": "the player-safe digest", "note": null, "nopages": true},
   "BOOK1": {"file": "_sources/text/_book1_text.md", "title": "Setting book (publisher, year, edition)",
            "note": "ERA: what in this book holds at the table, and what is future history."}}

A key with "nopages": true is a distilled digest (no page marks) - typically the campaign's own gazetteer,
which is the player-safe layer over the books. "note" is printed once above the first hit from that book:
use it for the era warning or the book's rules edition, so the DM never takes a later book's present as
the campaign's present.

Usage:
  python3 _tools/lore.py <name>               every section whose heading matches, across every book
  python3 _tools/lore.py --book GAZ "<sect>"  one section of one book (the way to read a digest: never whole)
  python3 _tools/lore.py --book BOOK1 <name>  one book only
  python3 _tools/lore.py --page BOOK1 63      a whole book page (b.63; front pages i-ix too)
  python3 _tools/lore.py --search "<text>"    full text: book, page and section of every hit
  python3 _tools/lore.py --toc [KEY]          the heading tree with pages
  python3 _tools/lore.py --list               the books, their pages and section counts
Options: --all   print every match in full (default: the best matches in full, the rest listed)
         --max N lines per section (default 150; 0 = no limit)
Everything this prints is DM-side (sentinel-17): quote the book in play, never paste it to a player file.
"""
import os, re, sys, bisect, difflib, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _load_books():
    """The book registry: _sources/books.json (the owner's purchased books never ship with the framework)."""
    import json
    p = os.path.join(ROOT, '_sources', 'books.json')
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return {}


BOOKS = _load_books()
MARK = re.compile(r'^\[\[b\.([^\]]+)\]\] \*\(PDF page (\d+)\)\*')
HEAD = re.compile(r'^(#{2,6}) (.+?)\s*$')
_cache = {}

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass


def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('—', '-'), ('–', '-')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip().casefold()


def load(key):
    """Parse one archive: its pages (book page, PDF page, byte offset) and its sections."""
    if key in _cache:
        return _cache[key]
    path = os.path.join(ROOT, BOOKS[key]['file'])
    data = open(path, 'rb').read()
    stop = data.rfind(b'[DM-RESERVE-END]')
    stop = stop if stop > 0 else len(data)
    pages, secs, stack, off = [], [], [], 0
    cur = ('-', 0) if BOOKS[key].get('nopages') else None
    for raw in data.split(b'\n'):
        if off >= stop:
            break
        line = raw.decode('utf-8', 'replace')
        m = MARK.match(line)
        if m:
            cur = (m.group(1), int(m.group(2)))
            pages.append((m.group(1), int(m.group(2)), off))
        else:
            h = HEAD.match(line)
            if h and cur:
                lvl = len(h.group(1))
                while stack and stack[-1]['level'] >= lvl:
                    stack.pop()['end'] = off
                sec = {'book': key, 'title': h.group(2), 'level': lvl,
                       'path': [s['title'] for s in stack], 'b': cur[0], 'pdf': cur[1], 'start': off}
                secs.append(sec)
                stack.append(sec)
        off += len(raw) + 1
    for s in stack:
        s['end'] = stop
    offs = [p[2] for p in pages]
    for s in secs:
        s['b_end'] = pages[max(0, bisect.bisect_right(offs, s['end'] - 1) - 1)][0] if pages else '-'
    _cache[key] = {'data': data, 'pages': pages, 'offs': offs, 'secs': secs, 'stop': stop}
    return _cache[key]


def body(key, a, z, max_lines):
    text = load(key)['data'][a:z].decode('utf-8', 'replace')
    out = []
    for ln in text.split('\n'):
        m = MARK.match(ln)
        if m:
            ln = '  -- b.%s --' % m.group(1)
        if not ln.strip() and out and not out[-1].strip():
            continue
        out.append(ln)
    while out and not out[-1].strip():
        out.pop()
    if max_lines and len(out) > max_lines:
        more = len(out) - max_lines
        out = out[:max_lines] + ['  ... %d more lines (--max 0 prints all; --page for a whole page)' % more]
    return '\n'.join(out)


def score(q, title):
    nq, nt = norm(q), norm(title)
    strip = lambda s: re.sub(r'^the ', '', s)
    if nt == nq:
        return 100
    if strip(nt) == strip(nq):
        return 96
    if re.match(re.escape(strip(nq)) + r"(?![a-z0-9])", strip(nt)):
        return 85
    if re.search(r'(?<![a-z0-9])' + re.escape(nq) + r'(?![a-z0-9])', nt):
        return 75
    r = difflib.SequenceMatcher(None, nq, nt).ratio()
    return int(r * 70) if r >= 0.82 else 0


def find(name, books=None):
    """[(score, section)] best first. A section too thin to stand alone takes in the one after it."""
    hits = []
    for key in (books or BOOKS):
        for s in load(key)['secs']:
            sc = score(name, s['title'])
            if sc:
                hits.append((sc, s))
    hits.sort(key=lambda h: (-h[0], list(BOOKS).index(h[1]['book']), h[1]['start']))
    return hits


def head(s):
    if s['b'] == '-':
        return '== %s · ' % s['book'] + ' > '.join(s['path'] + [s['title']])
    pages = 'b.%s' % s['b'] if s['b'] == s['b_end'] else 'b.%s-%s' % (s['b'], s['b_end'])
    path = ' > '.join(s['path'] + [s['title']])
    return '== %s %s · %s' % (s['book'], pages, path)


def show(name, books=None, full_all=False, max_lines=150):
    hits = find(name, books)
    if not hits:
        print('no section heading matches "%s" - try --search "%s"' % (name, name))
        return 1
    best = hits[0][0]
    full = [h for h in hits if full_all or (h[0] >= min(best, 96))][:6 if not full_all else None]
    noted = set()
    for sc, s in full:
        note = BOOKS[s['book']]['note']
        if note and s['book'] not in noted:
            print('[%s]' % note)
            noted.add(s['book'])
        end = s['end']
        if len(body(s['book'], s['start'], end, 0).split('\n')) < 3:   # a bare heading: take in what follows
            nxt = [t for t in load(s['book'])['secs'] if t['start'] >= end]
            if nxt:
                end = nxt[0]['end']
        print(head(s))
        print(body(s['book'], s['start'], end, max_lines))
        print()
    rest = [h for h in hits if h not in full]
    if rest:
        print('-- %d more: ' % len(rest) + ' · '.join('%s%s "%s"' % (s['book'], '' if s['b'] == '-' else ' b.' + s['b'], s['title'])
                                                     for _, s in rest[:20]))
    return 0


def page(key, n):
    bk = load(key)
    for i, (b, pdf, off) in enumerate(bk['pages']):
        if b == str(n):
            end = bk['pages'][i + 1][2] if i + 1 < len(bk['pages']) else bk['stop']
            if BOOKS[key]['note']:
                print('[%s]' % BOOKS[key]['note'])
            print('== %s b.%s (PDF page %d)' % (key, b, pdf))
            print(body(key, off, end, 0))
            return 0
    print('%s has no page b.%s' % (key, n))
    return 1


def search(text, books=None, limit=40):
    q = norm(text)
    shown = 0
    for key in (books or BOOKS):
        bk = load(key)
        lines = bk['data'][:bk['stop']].decode('utf-8', 'replace').split('\n')
        offs, o = [], 0
        for ln in lines:
            offs.append(o)
            o += len(ln.encode('utf-8')) + 1
        starts = [s['start'] for s in bk['secs']]
        for i, ln in enumerate(lines):
            nxt = lines[i + 1] if i + 1 < len(lines) else ''
            joined = (ln[:-1] + nxt) if ln.endswith('-') and nxt[:1].islower() else (ln + ' ' + nxt)
            nj, nl = norm(joined), norm(ln)
            at = nj.find(q)
            if at < 0 or at > len(nl):
                continue
            pi = max(0, bisect.bisect_right(bk['offs'], offs[i]) - 1)
            si = bisect.bisect_right(starts, offs[i]) - 1
            sec = bk['secs'][si]['title'] if si >= 0 else '-'
            print('%s %s [%s]  %s' % (key, ('b.' + bk['pages'][pi][0]) if bk['pages'] else '', sec,
                                        joined.strip()[:170]))
            shown += 1
            if shown >= limit:
                print('... more hits; narrow the search')
                return 0
    if not shown:
        print('no hits for "%s"' % text)
    return 0


def toc(books=None):
    for key in (books or BOOKS):
        print('#### %s - %s' % (key, BOOKS[key]['title']))
        for s in load(key)['secs']:
            print('%s%s%s' % ('  ' * (s['level'] - 2), s['title'], '' if s['b'] == '-' else '  (b.%s)' % s['b']))


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    if not BOOKS:
        print('no books registered - add your purchased sourcebooks to _sources/books.json (see --help)')
        return 1
    books, full_all, max_lines = None, False, 150
    if '--book' in argv:
        i = argv.index('--book')
        books = [argv[i + 1].upper()]
        del argv[i:i + 2]
    if '--all' in argv:
        full_all = True
        argv.remove('--all')
    if '--max' in argv:
        i = argv.index('--max')
        max_lines = int(argv[i + 1])
        del argv[i:i + 2]
    if argv[0] == '--list':
        for key, b in BOOKS.items():
            bk = load(key)
            print('%s  %-28s %4d pages  %4d sections  %7d bytes  - %s'
                  % (key, b['file'], len(bk['pages']), len(bk['secs']), len(bk['data']), b['title']))
        return 0
    if argv[0] == '--toc':
        toc([argv[1].upper()] if len(argv) > 1 else books)
        return 0
    if argv[0] == '--page':
        return page(argv[1].upper(), argv[2])
    if argv[0] == '--search':
        return search(' '.join(argv[1:]), books)
    return show(' '.join(argv), books, full_all, max_lines)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
# FILE-END · S0 · 2026-11-29

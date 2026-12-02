#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""explore.py - one beat-write for a room: the module graph's status AND the keyed file's STATUS line, then the player map.

WHY (the player asked for "location data"): a room's status changed in two places by hand - the graph JSON and
the keyed file - and the player map existed only for level ten, hand-tabled. Now one command does all three.

    python3 _tools/explore.py <module> <area-id> seen|explored --beat S{N}.{M} --label "<what the party calls it>" [--note "..."]
    python3 _tools/explore.py <module> status                 # every non-unseen node, with labels
    python3 _tools/explore.py <module> map [--title "..."]    # regenerate the player page (+ PNG when the graph carries bboxes)
    python3 _tools/explore.py <module> exits <area-id>        # the node's edges, for the EXITS line (reads the graph, never memory)

<module> is the folder slug under modules/ (e.g. my-module, a-ruined-keep ...); the graph is the one *-graph.json in it.
The player page uses ONLY `player_label` / `player_note` (set at the moment of marking - what the party would say),
never the graph's own labels, which may be the book's sealed names. A node marked without --label keeps its last
player_label or falls back to its key (a number) - never the book's name.
"""
import os, re, sys, json, io, glob, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def module_paths(slug):
    d = os.path.join(ROOT, 'modules', slug)
    if not os.path.isdir(d):
        cands = [p for p in glob.glob(os.path.join(ROOT, 'modules', '*')) if os.path.basename(p).startswith(slug)]
        if len(cands) == 1: d = cands[0]
        else: sys.exit('no module folder for %r' % slug)
    gs = glob.glob(os.path.join(d, '*-graph.json'))
    ks = glob.glob(os.path.join(d, '*-keyed.md'))
    if not gs: sys.exit('no *-graph.json in ' + d)
    return d, gs[0], (ks[0] if ks else None)


def load_graph(gp):
    return json.load(io.open(gp, encoding='utf-8'))


def save_graph(gp, g):
    with io.open(gp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(g, f, indent=1, ensure_ascii=False); f.write('\n')


def node(g, aid):
    for n in g['nodes']:
        if n['id'] == aid: return n
    hits = [n for n in g['nodes'] if n['id'].endswith('/' + aid) or n['id'].endswith('-' + aid) or n.get('key') == aid]
    if len(hits) == 1: return hits[0]
    sys.exit('no node %r%s' % (aid, ('; %d candidates: %s' % (len(hits), ', '.join(h['id'] for h in hits[:8]))) if hits else ''))


_INV = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E', 'NE': 'SW', 'SW': 'NE', 'NW': 'SE', 'SE': 'NW', 'up': 'down', 'down': 'up'}


def _back(e):
    """An edge read from its TARGET: its direction_back if the graph gives one, else the source's compass direction
    inverted (N/S, E/W, NE/SW, NW/SE, up/down; 'S/E' -> 'N/W'). Anything else is shown as stored.
    (Before this, a far-side EXITS line printed the near side's direction - mirrored.)"""
    if e.get('direction_back'): return e['direction_back']
    d = e.get('direction')
    if not d: return d
    parts = [p.strip() for p in d.split('/')]
    if all(p in _INV for p in parts): return '/'.join(_INV[p] for p in parts)
    return d


def edges_of(g, aid):
    """Every way out of aid. An edge stored from the far side is read with its direction inverted (_back) - unless
    the graph ALSO stores the same kind of way (same 'how') from this side, in which case the near-side edge governs
    and the far-side copy is skipped (graphs that store edges both ways
    otherwise printed every such exit twice, the copy's compass wrong where a passage bends).
    Distinct ways between the same two rooms (a door and a gap) still both show."""
    near = {(e.get('target'), e.get('how')) for e in g['edges'] if e.get('source') == aid}
    out = []
    for e in g['edges']:
        if e.get('source') == aid: out.append((e, e.get('target'), e.get('target_label')))
        elif e.get('target') == aid:
            if (e.get('source'), e.get('how')) in near: continue
            out.append((dict(e, direction=_back(e)), e.get('source'), None))
    return out


def annotate_keyed(kp, aid, status, beat, note):
    """Set the area's **STATUS:** line in the keyed file; append a dated note. Best effort - warns if the id is not found."""
    if not kp: return False
    t = io.open(kp, encoding='utf-8').read()
    m = re.search(r'^#{3,5} .*`' + re.escape(aid) + r'`.*$', t, re.M)
    if not m:
        print('  ! keyed file has no heading carrying `%s` - annotate it by hand' % aid); return False
    start = m.end()
    nxt = re.search(r'^#{3,5} ', t[start:], re.M)
    end = start + (nxt.start() if nxt else len(t) - start)
    block = t[start:end]
    line = '**STATUS:** %s — %s%s' % (status.upper(), beat, (' — ' + note) if note else '')
    if re.search(r'^\*\*STATUS:\*\*.*$', block, re.M):
        block2 = re.sub(r'^\*\*STATUS:\*\*.*$', lambda mm: line + ('\n' + mm.group(0).replace('**STATUS:**', '*earlier:*') if 'unexplored' not in mm.group(0) and 'unvisited' not in mm.group(0) else ''), block, count=1, flags=re.M)
    else:
        block2 = '\n' + line + block
    t = t[:start] + block2 + t[end:]
    t = re.sub(r'FILE-(START|END) · [^·]+ · \d{4}-\d{2}-\d{2}', lambda mm: 'FILE-%s · %s · %s' % (mm.group(1), beat.split('.')[0], datetime.date.today().isoformat()), t)
    with io.open(kp, 'w', encoding='utf-8', newline='\n') as f: f.write(t)
    raw = open(kp, 'rb').read(); assert raw.count(b'\x00') == 0 and b'FILE-END' in raw.strip().splitlines()[-1]
    return True


RANK = {'unseen': 0, 'unvisited': 0, 'seen': 1, 'entered': 2, 'explored': 3}

def released_art(slug, n):
    """A node's `art` list ({file, shows, spoiler, release}): every plate whose release (seen | explored) the node's
    status has reached is copied to _art/player/<slug>/ and shown on the page; `never` = DM-only (the maps of record)."""
    out = []
    for a in n.get('art') or []:
        rel = a.get('release', 'never')
        if rel == 'never' or RANK.get(n.get('status'), 0) < RANK.get(rel, 9): continue
        src = os.path.join(ROOT, a['file'])
        if not os.path.exists(src): continue
        pdir = os.path.join(ROOT, '_art', 'player', slug); os.makedirs(pdir, exist_ok=True)
        dst = os.path.join(pdir, os.path.basename(a['file']))
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            with open(src, 'rb') as fi, open(dst, 'wb') as fo: fo.write(fi.read())
        out.append('<div class="x"><img src="%s/%s" alt="" style="max-width:100%%;height:auto;border-radius:6px"></div>' % (html.escape(slug), html.escape(os.path.basename(a['file']))))
    return ''.join(out)

def player_page(slug, g, title=None):
    out = os.path.join(ROOT, '_art', 'player', '%s-known.html' % slug)
    known = [n for n in g['nodes'] if n.get('status') not in (None, 'unseen', 'unvisited')]
    by_site = {}
    for n in known:
        by_site.setdefault(n.get('site') or n.get('parent') or (n['id'] if n.get('kind') == 'site' else '—'), []).append(n)
    def lab(n):
        return n.get('player_label') or (('area ' + str(n['key'])) if n.get('key') else n['id'].split('/')[-1])
    ids = {n['id']: n for n in g['nodes']}
    parts = ['<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title>' % html.escape(title or ('Known ground — ' + slug)),
             '<style>:root{--bg:#f6f1e7;--ink:#2b241c;--rule:#c9b99a;--accent:#7a2e1d}@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#1e1a15;--ink:#e8dfcf;--rule:#4a4034;--accent:#e0a070}}',
             'body{background:var(--bg);color:var(--ink);font:16px/1.45 Georgia,serif;margin:0;padding:16px;max-width:900px;margin:auto}h1{font-variant:small-caps;border-bottom:2px solid var(--accent);padding-bottom:6px}h2{font-variant:small-caps;color:var(--accent)}',
             'li{margin:6px 0}.s{opacity:.7;font-size:14px}.x{font-size:14px;margin-left:1em}</style></head><body>',
             '<h1>%s</h1><p class="s">Only what the company has seen or entered. Rendered %s from the module graph.</p>' % (html.escape(title or 'Known ground'), datetime.date.today().isoformat())]
    for site, ns in by_site.items():
        sn = ids.get(site)
        parts.append('<h2>%s</h2><ul>' % html.escape(lab(sn) if sn else site))
        for n in ns:
            if n.get('kind') == 'site' and n['id'] == site: continue
            ex = []
            for e, other, olabel in edges_of(g, n['id']):
                if 'secret' in (e.get('how') or '') and not e.get('found'):
                    continue  # a hidden way shows only once the company has found it (edge 'found': true)
                o = ids.get(other)
                if o and o.get('status') not in (None, 'unseen', 'unvisited'):
                    ex.append('%s %s → %s' % (e.get('direction') or '', e.get('how') or 'way', lab(o)))
                else:
                    ex.append('%s %s → unexplored' % (e.get('direction') or '', e.get('how') or 'way'))
            parts.append('<li><b>%s</b> <span class="s">(%s)</span>%s%s%s</li>' % (
                html.escape(lab(n)), html.escape(n.get('status', '')), (' — ' + html.escape(n['player_note'])) if n.get('player_note') else '',
                ('<div class="x">exits: ' + html.escape('; '.join(ex)) + '</div>') if ex else '',
                released_art(slug, n)))
        parts.append('</ul>')
    parts.append('</body></html>')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(parts))
    print('player page:', os.path.relpath(out, ROOT), '(%d known places)' % len(known))
    if any(n.get('bbox') for n in known):
        try:
            png = draw_png(slug, g, known, title)
            print('player map PNG:', os.path.relpath(png, ROOT))
        except Exception as ex:
            print('  ! PNG not drawn:', ex)
    try:
        import site_maps
        site_maps.render(slug, g)   # drawn maps with a scale bar, only what is SEEN (modules/<slug>/PLAYER_MAPS.json)
    except Exception as ex:
        print('  ! drawn maps not rendered:', ex)
    return out


def draw_png(slug, g, known, title):
    from PIL import Image, ImageDraw, ImageFont
    ids = {n['id']: n for n in g['nodes']}
    boxed = [n for n in known if n.get('bbox')]
    xs0 = min(n['bbox'][0] for n in boxed); ys0 = min(n['bbox'][1] for n in boxed)
    xs1 = max(n['bbox'][2] for n in boxed); ys1 = max(n['bbox'][3] for n in boxed)
    SC = min(1800 / max(1, xs1 - xs0), 1800 / max(1, ys1 - ys0), 3.0); PAD = 40
    W = int((xs1 - xs0) * SC) + 2 * PAD; H = int((ys1 - ys0) * SC) + 2 * PAD + 60
    im = Image.new('RGB', (W, H), (246, 241, 231)); d = ImageDraw.Draw(im)
    def P(x, y): return (PAD + (x - xs0) * SC, PAD + 50 + (y - ys0) * SC)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14); fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    except Exception: f = ImageFont.load_default(); fb = f
    d.text((PAD, 14), title or ('Known ground — ' + slug), fill=(43, 36, 28), font=fb)
    for n in boxed:
        x0, y0, x1, y1 = n['bbox']; a = P(x0, y0); b = P(x1, y1)
        fill = (225, 214, 190) if n['status'] == 'explored' else (205, 196, 176)
        d.rectangle([a, b], fill=fill, outline=(90, 70, 50), width=2)
        lab = n.get('player_label') or (('area ' + str(n['key'])) if n.get('key') else n['id'].split('/')[-1])
        d.text((a[0] + 4, a[1] + 3), lab[:28], fill=(43, 36, 28), font=f)
    for e in g['edges']:
        s = ids.get(e.get('source')); t = ids.get(e.get('target'))
        if s in boxed and t in boxed:
            c1 = P((s['bbox'][0] + s['bbox'][2]) / 2, (s['bbox'][1] + s['bbox'][3]) / 2); c2 = P((t['bbox'][0] + t['bbox'][2]) / 2, (t['bbox'][1] + t['bbox'][3]) / 2)
            d.line([c1, c2], fill=(122, 46, 29), width=2)
    out = os.path.join(ROOT, '_art', 'player', '%s-known.png' % slug); im.save(out); return out


def main():
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); return 0
    slug = a.pop(0); d, gp, kp = module_paths(slug); g = load_graph(gp); mslug = os.path.basename(d)
    cmd = a.pop(0)
    if cmd == 'status':
        for n in g['nodes']:
            if n.get('status') not in (None, 'unseen', 'unvisited'):
                print('%-10s %-40s %s' % (n['status'], n['id'], n.get('player_label') or ''))
        return 0
    if cmd == 'map':
        title = a[a.index('--title') + 1] if '--title' in a else None
        player_page(mslug, g, title); return 0
    if cmd == 'exits':
        n = node(g, a[0])
        print(n['id'], '—', n.get('label'))
        for e, other, olabel in edges_of(g, n['id']):
            o = next((x for x in g['nodes'] if x['id'] == other), None)
            print('  %-4s %-12s → %-40s %s [%s]%s' % (e.get('direction') or '—', e.get('how') or '', other or ('(%s)' % olabel), (o or {}).get('status', ''), e.get('confidence'), (' — ' + e['note']) if e.get('note') else ''))
        return 0
    # mark
    aid = cmd; status = a.pop(0)
    if status not in ('seen', 'explored', 'visited'): sys.exit('status must be seen | explored (sites: visited)')
    beat = a[a.index('--beat') + 1] if '--beat' in a else None
    if not beat: sys.exit('--beat S{N}.{M} is required (the write is beat-triggered)')
    label = a[a.index('--label') + 1] if '--label' in a else None
    note = a[a.index('--note') + 1] if '--note' in a else None
    n = node(g, aid)
    order = {'unseen': 0, 'unvisited': 0, 'seen': 1, 'visited': 2, 'explored': 2}
    if order.get(status, 0) < order.get(n.get('status'), 0): print('  (status not lowered: %s stays %s)' % (n['id'], n['status']))
    else: n['status'] = status
    if label: n['player_label'] = label
    if note: n['player_note'] = note
    n.setdefault('history', []).append(dict(beat=beat, status=status, note=note))
    save_graph(gp, g)
    print('%s → %s (%s)%s' % (n['id'], n['status'], beat, (' "' + label + '"') if label else ''))
    annotate_keyed(kp, n['id'], status, beat, note)
    player_page(mslug, g)
    return 0


if __name__ == '__main__':
    sys.exit(main() or 0)
# FILE-END · S0 · 2026-11-29

#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""site_maps.py - drawn player maps with a scale bar, revealed only as SEEN (_workshop/SPEC.md section 3, Places).

A module that carries `modules/<slug>/PLAYER_MAPS.json` gets one PNG per map in `_art/player/`, drawn ONLY from
shapes whose graph node has been seen or explored. Nothing unseen is drawn, measured or hinted at: the canvas is
sized from the known shapes alone, and a map with no known shape writes no file.

    python3 _tools/site_maps.py <module>                 # render from the live graph statuses
    python3 _tools/site_maps.py <module> --all <outdir>  # DM-ONLY proof: everything drawn, into <outdir> (never _art/player)

`explore.py <module> map` (and every seen/explored write) calls render() itself.

PLAYER_MAPS.json:  {"maps": [ {id, file, title, unit ("ft"|"mi"), px_per_unit, grid, scale_bar, north_deg, note,
                               shapes: [ {node, need, type, ...} ]} ]}
  node  - a graph node id, or a list (drawn when ANY is known); "always" draws once the map has any other shape.
  need  - "seen" (default) or "explored".
  type  - rect [x0,y0,x1,y1] · circle [cx,cy,r] · poly [[x,y]...] · line [[x,y]...] · stair [[x,y]...] ·
          link [[x,y],[x,y]] with nodes [a,b] (drawn when BOTH are known) · dot [x,y] · label [x,y].
  style - room | outline | feature | water | path | wall.   text - a short player-safe label.   at - [x,y] label anchor.
Coordinates: x east (right), y down, in the map's unit. Every label is written player-safe at build.
"""
import os, sys, json, math, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = (43, 36, 28); PAPER = (246, 241, 231); RULE = (201, 185, 154); ACC = (122, 46, 29)
FILLS = {'room': ((225, 214, 190), (236, 228, 210)), 'outline': (None, None), 'feature': ((214, 205, 186), (224, 216, 198)),
         'water': ((176, 200, 214), (190, 210, 222))}


def _font(sz, bold=False):
    from PIL import ImageFont
    try:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else ''), sz)
    except Exception:
        return ImageFont.load_default()


def _known(status, need):
    if need == 'explored': return status == 'explored'
    return status in ('seen', 'explored')


def _pts(s):
    t = s['type']; v = s.get('xy')
    if t == 'rect': return [(v[0], v[1]), (v[2], v[3])]
    if t == 'circle': return [(v[0] - v[2], v[1] - v[2]), (v[0] + v[2], v[1] + v[2])]
    if t in ('dot', 'label'): return [(v[0], v[1])]
    return [tuple(p) for p in v]


def render(slug, g, all_to=None):
    cfgp = os.path.join(ROOT, 'modules', slug, 'PLAYER_MAPS.json')
    if not os.path.exists(cfgp): return []
    from PIL import Image, ImageDraw
    cfg = json.load(open(cfgp, encoding='utf-8'))
    st = {n['id']: (n.get('status') or 'unseen') for n in g['nodes']}
    lab = {n['id']: (n.get('player_label') or '') for n in g['nodes']}
    made = []
    for m in cfg['maps']:
        def ok(s):
            if all_to: return True
            need = s.get('need', 'seen')
            if s['type'] == 'link': return all(_known(st.get(i), need) for i in s['nodes'])
            nd = s.get('node')
            if nd == 'always': return None
            ids = nd if isinstance(nd, list) else [nd]
            return any(_known(st.get(i), need) for i in ids)
        shapes = [s for s in m['shapes'] if ok(s)]
        if not shapes: continue
        shapes += [s for s in m['shapes'] if ok(s) is None]
        def explored(s):
            nd = s.get('node'); ids = nd if isinstance(nd, list) else [nd]
            return all_to or any(st.get(i) == 'explored' for i in ids)
        P = [p for s in shapes for p in _pts(s)] + [tuple(s['at']) for s in shapes if s.get('at')]
        x0 = min(p[0] for p in P); x1 = max(p[0] for p in P); y0 = min(p[1] for p in P); y1 = max(p[1] for p in P)
        grid = m.get('grid') or 10
        x0 = math.floor(x0 / grid - 1) * grid; y0 = math.floor(y0 / grid - 1) * grid
        x1 = math.ceil(x1 / grid + 1) * grid; y1 = math.ceil(y1 / grid + 1) * grid
        SC = float(m.get('px_per_unit') or 4)
        SC = min(SC, 2200.0 / max(1, x1 - x0), 1700.0 / max(1, y1 - y0))
        mw = max((x1 - x0) * SC, 560)
        PADL, PADT, PADB = 50, 76, 96
        W = int(mw) + 2 * PADL; H = int((y1 - y0) * SC) + PADT + PADB
        im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)
        f = _font(14); fs = _font(12); fb = _font(21, True); fi = _font(13)
        unit = m.get('unit', 'ft')
        def X(p): return (PADL + (p[0] - x0) * SC, PADT + (p[1] - y0) * SC)
        # the grid
        k = int(round(x0 / grid))
        while k * grid <= x1:
            a = X((k * grid, y0)); b = X((k * grid, y1)); d.line([a, b], fill=RULE if k % 5 else (176, 158, 124), width=1); k += 1
        k = int(round(y0 / grid))
        while k * grid <= y1:
            a = X((x0, k * grid)); b = X((x1, k * grid)); d.line([a, b], fill=RULE if k % 5 else (176, 158, 124), width=1); k += 1
        d.text((PADL, 14), m['title'], fill=INK, font=fb)
        d.text((PADL, 44), 'Only what the company has seen or entered.  One square = %g %s.' % (grid, unit), fill=(110, 96, 78), font=fi)
        texts = []
        def put(s, anchor):
            t = s.get('text')
            if t is None and isinstance(s.get('node'), str) and s.get('label_node'): t = lab.get(s['node'])
            if t: texts.append((X(tuple(s['at'])) if s.get('at') else anchor, t, s.get('small')))
        order = {'outline': 0, 'room': 1, 'feature': 2, 'water': 3}
        for s in sorted(shapes, key=lambda s: order.get(s.get('style', 'room'), 4)):
            t = s['type']; sty = s.get('style', 'room'); v = s.get('xy')
            fl = FILLS.get(sty, (None, None)); fill = fl[0] if explored(s) else fl[1]
            if t == 'rect':
                a = X((v[0], v[1])); b = X((v[2], v[3]))
                d.rectangle([a, b], fill=fill, outline=(90, 70, 50), width=3 if sty != 'feature' else 2)
                put(s, (a[0] + 5, a[1] + 4))
            elif t == 'circle':
                a = X((v[0] - v[2], v[1] - v[2])); b = X((v[0] + v[2], v[1] + v[2]))
                d.ellipse([a, b], fill=fill, outline=(90, 70, 50), width=3 if sty != 'feature' else 2)
                put(s, (a[0] + 5, (a[1] + b[1]) / 2 - 8))
            elif t == 'poly':
                pp = [X(tuple(p)) for p in v]
                d.polygon(pp, fill=fill, outline=(90, 70, 50))
                d.line(pp + [pp[0]], fill=(90, 70, 50), width=3)
                put(s, (pp[0][0] + 5, pp[0][1] + 4))
            elif t in ('line', 'stair', 'link'):
                pp = [X(tuple(p)) for p in v]
                if sty == 'wall': d.line(pp, fill=(60, 46, 32), width=6)
                elif sty == 'path' or t == 'link': d.line(pp, fill=ACC, width=3)
                elif sty == 'dash':
                    for i in range(len(pp) - 1):
                        (ax, ay), (bx, by) = pp[i], pp[i + 1]; L = math.hypot(bx - ax, by - ay); n = max(1, int(L / 14))
                        for j in range(0, n, 2):
                            d.line([(ax + (bx - ax) * j / n, ay + (by - ay) * j / n), (ax + (bx - ax) * (j + 1) / n, ay + (by - ay) * (j + 1) / n)], fill=(120, 130, 140), width=2)
                else: d.line(pp, fill=(90, 70, 50), width=3)
                if t == 'stair':
                    for i in range(len(pp) - 1):
                        (ax, ay), (bx, by) = pp[i], pp[i + 1]; L = math.hypot(bx - ax, by - ay)
                        if L < 1: continue
                        nx, ny = -(by - ay) / L * 6, (bx - ax) / L * 6; n = max(2, int(L / 9))
                        for j in range(1, n):
                            cx, cy = ax + (bx - ax) * j / n, ay + (by - ay) * j / n
                            d.line([(cx - nx, cy - ny), (cx + nx, cy + ny)], fill=(90, 70, 50), width=2)
                put(s, (pp[0][0] + 6, pp[0][1] + 4))
            elif t == 'dot':
                c = X(tuple(v)); d.ellipse([c[0] - 5, c[1] - 5, c[0] + 5, c[1] + 5], fill=ACC)
                put(s, (c[0] + 8, c[1] - 8))
            elif t == 'label':
                texts.append((X(tuple(v)), s.get('text') or lab.get(s.get('node') if isinstance(s.get('node'), str) else '', ''), s.get('small')))
        for (px, py), t, small in texts:
            ft = fs if small else f
            for i, line in enumerate(str(t).split('\n')):
                yy = py + i * (15 if small else 17)
                bb = d.textbbox((px, yy), line, font=ft)
                d.rectangle([bb[0] - 2, bb[1] - 1, bb[2] + 2, bb[3] + 1], fill=PAPER if not small else None)
                d.text((px, yy), line, fill=INK, font=ft)
        # the scale bar
        sb = m.get('scale_bar') or grid * 5; by = H - PADB + 34; bx = PADL
        d.rectangle([bx, by, bx + sb * SC, by + 10], outline=INK, width=2)
        n = int(m.get('scale_parts') or 5)
        for i in range(n):
            if i % 2 == 0: d.rectangle([bx + sb * SC * i / n, by, bx + sb * SC * (i + 1) / n, by + 10], fill=INK)
        d.text((bx, by + 14), '0', fill=INK, font=f); d.text((bx + sb * SC - 8, by + 14), '%g %s' % (sb, unit), fill=INK, font=f)
        if m.get('note'): d.text((bx + sb * SC + 90, by - 4), m['note'], fill=(110, 96, 78), font=fi)
        # north
        ang = math.radians(m.get('north_deg') or 0); cx, cy = W - 60, 44; L = 26
        tip = (cx + math.sin(ang) * L, cy - math.cos(ang) * L); tail = (cx - math.sin(ang) * L, cy + math.cos(ang) * L)
        d.line([tail, tip], fill=INK, width=3)
        for da in (2.6, -2.6):
            d.line([tip, (tip[0] + math.sin(ang + da) * 11, tip[1] - math.cos(ang + da) * 11)], fill=INK, width=3)
        d.text((tip[0] + 8, tip[1] - 8), 'N', fill=INK, font=_font(15, True))
        outdir = all_to or os.path.join(ROOT, '_art', 'player')
        os.makedirs(outdir, exist_ok=True)
        out = os.path.join(outdir, m['file']); im.save(out); made.append(out)
        print('player map:', os.path.relpath(out, ROOT), '(%d shapes)' % len(shapes))
    return made


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 0
    slug = a[0]; gs = glob.glob(os.path.join(ROOT, 'modules', slug, '*-graph.json'))
    if not gs: sys.exit('no graph for ' + slug)
    g = json.load(open(sorted(gs, key=len)[0], encoding='utf-8'))
    all_to = a[a.index('--all') + 1] if '--all' in a else None
    if all_to and os.path.abspath(all_to).startswith(os.path.join(ROOT, '_art', 'player')): sys.exit('--all never writes into _art/player')
    made = render(slug, g, all_to)
    if not made: print('no map has a known shape yet - nothing drawn')
    return 0


if __name__ == '__main__':
    sys.exit(main())
# FILE-END · S0 · 2026-11-29

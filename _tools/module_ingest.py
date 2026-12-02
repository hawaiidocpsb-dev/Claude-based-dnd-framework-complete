#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""module_ingest.py - a purchased adventure PDF -> the campaign's playable module kit.

The ADVENTURE pipeline of canon/sourcebook-ingest.md, as a tool, written while keying the first purchased
adventure; the procedure it drives is skills/module-ingest/SKILL.md.

    python3 _tools/module_ingest.py <stage> --cfg <ingest.json> [--work DIR]

Stages, in order (each writes into the WORK dir, default _tools/ingest/<slug>/work/):
  render    the PDF -> one PNG per page (pages/page-NNN.png; NNN = PDF page, 1-based).
            Always `pdftoppm` at cfg["render_dpi"] (default 300): it renders the PAGE, correctly
            numbered, watermark and all, and on a low-dpi scan the resample OCRs better than the
            native raster. The `scan` flag is DIAGNOSTIC ONLY - nothing branches on it.
  ocr       tesseract on every page -> ocr/page-NNN.txt (skipped for pages that already have text
            from `pdftotext -layout`, written to the same place).
  brief     writes the READER BRIEF (brief/BRIEF.md) and the reader assignments (brief/ASSIGNMENTS.md)
            from cfg["readers"]. The readers are Claude subagents: each opens every page image in its
            range, corrects the OCR into clean/page-NNN.md and writes digests/digest-R<N>.json.
            THE READING IS NOT AUTOMATED - this stage only prepares it.
  assemble  clean/page-NNN.md -> the page-marked archive (cfg["archive"], else _<slug>_text.md at the repo root)
            (`[[b.N]] *(PDF page M)*` markers; register it in _tools/lore.py BOOKS by hand).
  crop      cuts every art bbox the readers recorded out of the page PNGs -> art/{dm,player}/... and
            art/rows.json (dm/ = every map, plan, diagram, and any plate marked spoiler "hard").
  merge     the digests -> merged.json: ids de-duplicated across readers (cfg["aliases"],
            cfg["id_rewrites"]), exits resolved to node ids, an unresolved-targets report.
  compose   merged.json + conv/out-*.json (the 2024 conversions, also done by subagents from
            brief/CONVERSION_BRIEF.md) -> out/<folder>/{<slug>-keyed.md, <slug>.yaml, <slug>-graph.json,
            DM_BRIEF.md, watchlist_terms.txt} and out/_art/<slug>/INDEX.md.
  check     parses every output, verifies FILE-START/END + zero nulls, counts nodes/edges/unresolved.

Config (ingest.json) keys: slug, folder, title, source, pdf, page_offset (PDF page = book page +
offset), front_pages {"1": "cover"}, back_pages {"98": "back"}, stamp, keyed_for, base_year,
readers [{"id": "R1", "pdf_pages": [1, 16], "covers": "..."}], parts {"PART ONE ...": [site ids]},
aliases {old id: new id}, id_rewrites [[from, to]], spine (markdown), open_questions [markdown],
how_keyed_extra [markdown bullets], watchlist_header, campaign_context (markdown for the brief), setting (one line: the world and the campaign's year),
campaign_ids (list), art_credits.
Everything this writes under out/ is DM-reserve (sentinel-17) until play releases it.
"""
import sys, os, re, json, glob, subprocess, collections, difflib, argparse, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sh(cmd, **kw):
    print('+', ' '.join(cmd))
    return subprocess.run(cmd, check=True, **kw)


def load_cfg(path):
    cfg = json.load(open(path, encoding='utf-8'))
    cfg.setdefault('page_offset', 1)
    cfg.setdefault('front_pages', {'1': 'cover'})
    cfg.setdefault('back_pages', {})
    cfg.setdefault('aliases', {})
    cfg.setdefault('id_rewrites', [])
    cfg.setdefault('how_keyed_extra', [])
    cfg.setdefault('open_questions', [])
    cfg.setdefault('edition', '3e')
    cfg.setdefault('id_plan', '')
    cfg.setdefault('stamp', 'S? · ' + datetime.date.today().isoformat())
    return cfg


def book_page(cfg, pdf_page):
    s = str(pdf_page)
    if s in cfg['front_pages']:
        return cfg['front_pages'][s]
    if s in cfg['back_pages']:
        return cfg['back_pages'][s]
    return str(pdf_page - cfg['page_offset'])


# ----------------------------------------------------------------------------- render / ocr
def stage_render(cfg, work):
    pdf = os.path.join(ROOT, cfg['pdf'])
    pages = os.path.join(work, 'pages'); os.makedirs(pages, exist_ok=True)
    n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
    # A storefront watermark breaks both naive probes: an online store's
    # stamp adds a 1x1 image per page (so one-image-per-page fails) AND a
    # line of text per page (so any text at all read as a text layer, and `ocr` then
    # wrote 38 watermark-only pages). Count only page-sized images; measure text PER PAGE.
    imgs = [l.split() for l in subprocess.run(['pdfimages', '-list', pdf], capture_output=True, text=True).stdout.splitlines()[2:]]
    big = [c for c in imgs if len(c) > 4 and c[3].isdigit() and int(c[3]) > 800]
    scan = len(big) == n and len({c[0] for c in big}) == n
    # AUDIT FIX: this sampled pages 1-5 only - cover, credits, contents, i.e. the SPARSEST
    # pages in any adventure, and a mean, so one dense page carried four empty ones. Sample through
    # the whole book and take the MEDIAN.
    picks = sorted({max(1, min(n, 1 + (n - 1) * k // 6)) for k in range(1, 6)}) or [1]
    counts = []
    for pg in picks:
        pr = subprocess.run(['pdftotext', '-f', str(pg), '-l', str(pg), pdf, '-'], capture_output=True, text=True).stdout
        counts.append(len(re.sub(r'\s+', ' ', pr).strip()))
    counts.sort()
    per_page = counts[len(counts) // 2]
    text_layer = per_page > 300          # a watermark-only scan gives about 35 chars a page
    dpi = str(cfg.get('render_dpi', 300))
    print('pages:', n, '| pure scan:', scan, '| chars/page:', round(per_page),
          '| text layer:', text_layer, '| render dpi:', dpi)
    # pdftoppm for every book, scan or not: it renders the PAGE (correctly numbered, watermark
    # and all), and on a 144-dpi scan the 300-dpi resample OCRs BETTER than the native raster
    # pdfimages pulls out (tested on a 144-dpi scan: 'unicorn'/'amulet' vs 'unicom'/'amuler').
    sh(['pdftoppm', '-r', dpi, '-png', pdf, os.path.join(pages, 'page')])
    for f in sorted(glob.glob(os.path.join(pages, 'page-*.png'))):
        i = int(re.search(r'page-(\d+)\.png', f).group(1))
        os.replace(f, os.path.join(pages, 'page-%03d.png' % i))
    json.dump(dict(pages=n, scan=scan, text_layer=text_layer, render_dpi=int(dpi)),
              open(os.path.join(work, 'render.json'), 'w'))


def stage_ocr(cfg, work):
    pdf = os.path.join(ROOT, cfg['pdf'])
    info = json.load(open(os.path.join(work, 'render.json')))
    ocr = os.path.join(work, 'ocr'); os.makedirs(ocr, exist_ok=True)
    for i in range(1, info['pages'] + 1):
        out = os.path.join(ocr, 'page-%03d.txt' % i)
        if os.path.exists(out):
            continue
        if info['text_layer']:
            t = subprocess.run(['pdftotext', '-layout', '-f', str(i), '-l', str(i), pdf, '-'], capture_output=True, text=True).stdout
            # AUDIT FIX: do not trust the whole-book verdict page by page. A page whose text
            # layer yields almost nothing (a watermark stamp, an image-only plate inside a text book,
            # a failed extraction) falls back to OCR here. This is the backstop that would have caught
            # the watermark bug on its own, and it is what makes a MIXED pdf work.
            if len(re.sub(r'\s+', ' ', t).strip()) < 300:
                print('  page %d: text layer gave %d chars, falling back to OCR' % (i, len(t.strip())))
                subprocess.run(['tesseract', os.path.join(work, 'pages', 'page-%03d.png' % i), out[:-4], '--psm', '1', '-l', 'eng'],
                               capture_output=True)
                continue
            open(out, 'w', encoding='utf-8').write(t)
        else:
            subprocess.run(['tesseract', os.path.join(work, 'pages', 'page-%03d.png' % i), out[:-4], '--psm', '1', '-l', 'eng'],
                           capture_output=True)
        print('ocr', i, end='\r')
    print()


# ----------------------------------------------------------------------------- brief
BRIEF_TEMPLATE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ingest', '_templates', 'READER_BRIEF.md'), encoding='utf-8').read() \
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ingest', '_templates', 'READER_BRIEF.md')) else None


def stage_brief(cfg, work):
    b = os.path.join(work, 'brief'); os.makedirs(b, exist_ok=True)
    if BRIEF_TEMPLATE is None:
        sys.exit('no template at _tools/ingest/_templates/READER_BRIEF.md')
    text = BRIEF_TEMPLATE
    for k in ('title', 'source', 'campaign_context', 'campaign_ids', 'edition', 'setting'):
        v = cfg.get(k, '')
        text = text.replace('{{' + k + '}}', ', '.join(v) if isinstance(v, list) else str(v))
    text = text.replace('{{work}}', work).replace('{{page_offset}}', str(cfg['page_offset']))
    # The ID PLAN lives in the config, not in a hand-edit after generation. An earlier
    # run proved the plan is what makes six readers merge with zero aliases; a hand-appended
    # plan is not regenerable from ingest.json, which is the whole point of _tools/ingest/<slug>/.
    if cfg.get('id_plan'):
        plan = cfg['id_plan']
        plan = '\n'.join(plan) if isinstance(plan, list) else str(plan)
        end = '<!-- FILE-END'
        body, _, tail = text.rpartition(end)
        text = body + '\n## ID PLAN — BINDING (use these ids exactly; do not coin a site id)\n\n' + plan + '\n\n' + end + tail
    open(os.path.join(b, 'BRIEF.md'), 'w', encoding='utf-8').write(text)
    A = ['# Reader assignments — ' + cfg['title'], '']
    for r in cfg['readers']:
        a, z = r['pdf_pages']
        A.append(f"- **{r['id']}**: PDF {a:03d}–{z:03d} — {r.get('covers', '')}. Clean pages -> {work}/clean/page-NNN.md; digest -> {work}/digests/digest-{r['id']}.json")
    open(os.path.join(b, 'ASSIGNMENTS.md'), 'w', encoding='utf-8').write('\n'.join(A) + '\n')
    for d in ('clean', 'digests', 'conv'):
        os.makedirs(os.path.join(work, d), exist_ok=True)
    print('brief written:', os.path.join(b, 'BRIEF.md'))


# ----------------------------------------------------------------------------- assemble
def archive_path(cfg):
    # modules keep their archive inside the module folder (CLAUDE.md ## 6.7 layout); cfg["archive"] names it.
    return cfg.get('archive') or f"_{cfg['slug']}_text.md"


def stage_assemble(cfg, work):
    slug = cfg['slug']
    out = [f"<!-- FILE-START · {cfg['stamp']} -->",
           f"# _{slug}_text — *{cfg['title']}* ({cfg['source']}), the page-marked text archive",
           f"*DM-RESERVE WHOLE (sentinel-17): this is the unredacted book. Built {cfg['stamp']} from `{cfg['pdf']}` by `_tools/module_ingest.py`: "
           f"every page rendered, OCR'd, then read against its image by the readers named in `_tools/ingest/{slug}/`, who corrected names, numbers and tables and marked the headings. "
           f"Page markers are `[[b.N]] *(PDF page M)*` — PDF page = book page + {cfg['page_offset']}. Served one section at a time by `python3 _tools/lore.py --book {slug.upper()} <name>`; never load whole. "
           f"The keyed authority for play is `{cfg['folder']}/{slug}-keyed.md`; this archive is what it cites.*", '', '[DM-RESERVE-START]']
    for f in sorted(glob.glob(os.path.join(work, 'clean', 'page-*.md'))):
        p = int(re.search(r'page-(\d+)\.md', f).group(1))
        out += ['', f'[[b.{book_page(cfg, p)}]] *(PDF page {p})*', '', open(f, encoding='utf-8').read().strip('\n')]
    out += ['', '[DM-RESERVE-END]', f"<!-- FILE-END · {cfg['stamp']} -->"]
    path = os.path.join(work, 'out', archive_path(cfg)); os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('archive:', path, os.path.getsize(path), 'bytes')


# ----------------------------------------------------------------------------- crop
def mask_text(crop, allow=True):
    """Body text wraps tightly around most in-column illustrations, so a rectangular bbox drags
    lines of the book into a player plate. Keep the drawing's ink (its largest connected component and every component
    at least 60 px tall or 1,500 px in area, each grown by 10 px) and whiten everything else; then trim to the kept ink.
    Returns (PIL image, (x0, y0, x1, y1) offsets inside the crop) or None when OpenCV is missing or nothing is found.

    THE MASKER ASSUMES A MONOCHROME LINE DRAWING AND IT MUST SAY SO. Its ink test is `grey < 110`,
    so on a full-page COLOUR plate - pale sky, washed grass, mid-grey rock - almost nothing passes, the kept zone
    collapses, and the painting is whitened to a ghost. That is what it did to one book's painted bird's-eye view.
    Two measured guards now refuse the mask, and an art row may also set `mask_text: false` to refuse it outright.
    Measured on this book's thirteen illustrations, the two populations do not overlap and are nowhere near each other:
    line drawings ran 3.3-10.9% coloured pixels and kept 91.8-99.5% of their ink; the colour plate ran 47.1% and 24.2%."""
    if not allow:
        return None
    try:
        import numpy as np, cv2
        from PIL import Image
    except ImportError:
        return None
    # AUDIT FIX: the old guard measured the COLOURED-PIXEL FRACTION of the whole crop,
    # which is mostly paper - so it measured PAPER TONE, not picture colour. A blue shift of 25/255
    # (an ordinary cream stock, or a warm scanner white balance) flipped 12 of this book's 13 line
    # drawings from 'mask' to 'refuse'; yellowing flipped all 13, silently, and the earlier defect it
    # guards against came straight back. Measuring saturation over ink pixels only did NOT fix it:
    # a cast tints the ink too, so hue cannot discriminate at all.
    # What does: TONAL STRUCTURE. Normalise luminance by the crop's own 2nd/98th percentiles - which
    # absorbs any monotone shift - and measure how much of it sits in the middle. A line drawing is
    # bimodal (paper and ink) and nearly empty between; a painting fills it. Measured on this book's
    # 13 samples across 8 perturbations (cream, yellowed, cool cast, greyscaled, JPEG q40, contrast
    # -30%): line art 9.3-19.8%, the colour plate 71.5-72.2%, EVERY scenario, no overlap. It also
    # catches a GREYSCALED colour plate, which the hue guard could never see.
    g = np.array(crop.convert('L')).astype(np.float32)
    lo, hi = np.percentile(g, 2), np.percentile(g, 98)
    if hi - lo >= 1 and float((((np.clip((g - lo) / (hi - lo), 0, 1) > 0.25) &
                               (np.clip((g - lo) / (hi - lo), 0, 1) < 0.75))).mean()) > 0.40:
        return None                       # a painting, not a line drawing with text wrapped round it
    g = np.array(crop.convert('L'))
    binv = (g < 110).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(binv, connectivity=8)
    if n <= 1:
        return None
    main = 1 + int(np.argmax(stats[1:, 4]))
    keep = np.zeros_like(binv)
    for i in range(1, n):
        if i == main or stats[i][3] >= 60 or stats[i][4] >= 1500:
            keep[lab == i] = 1
    zone = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))).astype(bool)
    ink = g < 230
    if int(ink.sum()) and float((ink & zone).sum()) / int(ink.sum()) < 0.70:
        return None                       # the mask is eating the picture, not the text around it
    ys, xs = np.where(zone)
    if len(ys) == 0:
        return None
    rgb = np.array(crop.convert('RGB')); rgb[~zone] = 255
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1
    return Image.fromarray(rgb[y0:y1, x0:x1]), (x0, y0, x1, y1)


def stage_crop(cfg, work):
    from PIL import Image
    art = os.path.join(work, 'art')
    os.makedirs(os.path.join(art, 'dm'), exist_ok=True); os.makedirs(os.path.join(art, 'player'), exist_ok=True)
    rows = []
    for f in sorted(glob.glob(os.path.join(work, 'digests', 'digest-R*.json'))):
        for a in json.load(open(f, encoding='utf-8')).get('art', []):
            p = a['pdf_page']; x0, y0, x1, y1 = a['bbox']
            im = Image.open(os.path.join(work, 'pages', 'page-%03d.png' % p)); W, H = im.size
            pad = 0.005
            box = (int(max(0, x0 - pad) * W), int(max(0, y0 - pad) * H), int(min(1, x1 + pad) * W), int(min(1, y1 + pad) * H))
            crop = im.crop(box)
            masked = False
            if a['kind'] == 'illustration':
                m = mask_text(crop, a.get('mask_text', True))   # whiten the body text a rectangular bbox drags in around a wrapped illustration
                if m is not None:
                    crop, (mx0, my0, mx1, my1) = m
                    box = (box[0] + mx0, box[1] + my0, box[0] + mx1, box[1] + my1); masked = True
            s = re.sub(r'[^a-z0-9]+', '-', a['depicts'].lower())[:40].strip('-')
            side = 'dm' if (a['kind'] in ('map', 'plan', 'diagram') or a.get('spoiler') == 'hard') else 'player'
            name = f"{side}/p{p:03d}-{a['kind']}-{s}.png"
            crop.save(os.path.join(art, name))
            rows.append(dict(file=name, pdf_page=p, book_page=book_page(cfg, p), kind=a['kind'], depicts=a['depicts'],
                             spoiler=a.get('spoiler'), why=a.get('why'), trigger=a.get('trigger'), caption=a.get('caption'), size=crop.size,
                             bbox=[round(v / d, 4) for v, d in zip(box, (W, H, W, H))], text_masked=masked))
    json.dump(rows, open(os.path.join(art, 'rows.json'), 'w'), indent=1)
    print(len(rows), 'crops ->', art, '(look at every one before trusting a bbox: a contact sheet is cheap)')


# ----------------------------------------------------------------------------- merge
def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', (s or '').lower()).strip('-')


def stage_merge(cfg, work):
    digs = [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(work, 'digests', 'digest-R*.json')))]
    ALIAS = cfg['aliases']; RW = cfg['id_rewrites']

    def aid(x):
        if not isinstance(x, str):
            return x
        for a, b in RW:
            x = x.replace(a, b)
        return ALIAS.get(x, x)

    def merge_records(kind, key):
        out = collections.OrderedDict()
        for d in digs:
            for r in d.get(kind, []):
                k = aid(r.get(key)) if key == 'id' else r.get(key)
                if k is None:
                    k = slugify(r.get('name', '') or json.dumps(r)[:40])
                if key == 'id':
                    r['id'] = k
                if kind == 'areas':
                    r['site'] = aid(r.get('site'))
                if kind in ('npcs', 'encounters'):
                    r['where'] = aid(r.get('where'))          # encounters' `where` drives PLACEMENT and was unreached
                if kind == 'sites':
                    r['parent'] = aid(r.get('parent'))        # an aliased parent gave a dangling link that `check` cannot see
                if kind in ('areas', 'encounters') and isinstance(r.get('npcs'), list):
                    r['npcs'] = [aid(x) for x in r['npcs']]
                if kind == 'creatures' and isinstance(r.get('used_at'), list):
                    r['used_at'] = [aid(x) for x in r['used_at']]  # creatures merge on name, so aid() never touched them
                r.setdefault('_readers', []); r['_readers'].append(d['reader'])
                if k in out:
                    base = out[k]; base['_readers'] += r['_readers']
                    for f, v in r.items():
                        if f == '_readers':
                            continue
                        bv = base.get(f)
                        # AUDIT FIX: 'where' holds an id and was NOT protected, so two readers
                        # disagreeing produced 'site-a ‖ site-b' - an id field the alias
                        # pass had just corrected, corrupted by the merge one step later. Any id-bearing
                        # field belongs in this tuple.
                        if f in ('name', 'kind', 'key', 'site', 'where', 'book_page', 'map_pdf_page') and bv not in (None, '', [], {}):
                            continue
                        if bv in (None, '', [], {}) and v not in (None, '', [], {}):
                            base[f] = v
                        elif isinstance(bv, list) and isinstance(v, list):
                            for item in v:
                                if item not in bv:
                                    bv.append(item)
                        elif isinstance(bv, str) and isinstance(v, str) and v != bv and v not in bv:
                            base[f] = bv + ' ‖ ' + v
                else:
                    out[k] = r
        return out

    M = {}
    for kind in ('sites', 'areas', 'encounters', 'npcs'):
        M[kind] = merge_records(kind, 'id')
    M['creatures'] = merge_records('creatures', 'name')
    for kind in ('items', 'tables', 'rules_new', 'dm_instructions', 'timeline', 'era_notes', 'art', 'sealed_terms', 'campaign_conflicts', 'sections'):
        M[kind] = []
        for d in digs:
            for r in d.get(kind, []):
                # a running rule's trigger carries an id too ("on-arrival-at:<area id>"), and it was the one
                # id the alias pass never touched - so an aliased area left its own arrival rule pointing at a dead id,
                # and the rule would simply never fire. Rewrite the trigger with everything else.
                if kind == 'dm_instructions' and isinstance(r.get('when'), str) and ':' in r['when']:
                    head, _, tail = r['when'].partition(':')
                    if head in ('on-arrival-at', 'on-leaving', 'on-entering'):
                        r['when'] = head + ':' + aid(tail)
                r['_reader'] = d['reader']; M[kind].append(r)
    M['notes'] = {d['reader']: d.get('notes') for d in digs}
    all_ids = list(M['areas']) + list(M['sites'])
    names = {}
    for a in M['areas'].values():
        names.setdefault(slugify(a.get('name')), a['id']); names.setdefault(slugify(a.get('key')), a['id'])
    for s in M['sites'].values():
        names.setdefault(slugify(s.get('name')), s['id'])
    unresolved = collections.Counter(); edges = []
    for a in M['areas'].values():
        for e in a.get('exits', []):
            to = aid(e.get('to') or ''); tid = None
            if to in all_ids:
                tid = to
            else:
                s = slugify(to)
                if s in names:
                    tid = names[s]
                else:
                    site = a.get('site') or ''
                    cand = [x for x in all_ids if x.endswith('/' + s) or x == site + '/' + s]
                    if len(cand) == 1:
                        tid = cand[0]
                    else:
                        m = difflib.get_close_matches(s, [slugify(x.split('/')[-1]) for x in all_ids], n=1, cutoff=0.9)
                        if m:
                            for x in all_ids:
                                if slugify(x.split('/')[-1]) == m[0] and (site in x or x in site):
                                    tid = x; break
            e['to_id'] = tid
            if tid is None:
                unresolved[to] += 1
            edges.append(dict(source=a['id'], target=tid, target_label=e.get('to'), how=e.get('how'), direction=e.get('direction'),
                              locked=e.get('locked'), dc=e.get('dc'), note=e.get('note'), confidence=e.get('confidence')))
    M['edges'] = edges
    json.dump(M, open(os.path.join(work, 'merged.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print({k: len(v) for k, v in M.items() if isinstance(v, (list, dict))})
    print('unresolved exit targets:', len(unresolved), '(generic or off-map targets are expected; a keyed room here is a reader id mismatch -> cfg aliases)')
    for k, v in unresolved.most_common(40):
        print(' ', v, k)


# ----------------------------------------------------------------------------- compose
def stage_compose(cfg, work):
    import yaml
    slug, folder, STAMP = cfg['slug'], cfg['folder'], cfg['stamp']
    ARCH = archive_path(cfg)
    OUT = os.path.join(work, 'out')
    M = json.load(open(os.path.join(work, 'merged.json'), encoding='utf-8'))
    conv = {}
    for f in sorted(glob.glob(os.path.join(work, 'conv', 'out-*.json'))):
        for r in json.load(open(f, encoding='utf-8')):
            conv[r['id']] = r
    art_rows = json.load(open(os.path.join(work, 'art', 'rows.json'))) if os.path.exists(os.path.join(work, 'art', 'rows.json')) else []
    art_by_page = collections.defaultdict(list)
    for r in art_rows:
        art_by_page[r['pdf_page']].append(r)
    PART = collections.OrderedDict(cfg['parts'])
    listed = {s for v in PART.values() for s in v}
    missing = [s for s in M['sites'] if s not in listed]
    if missing:
        sys.exit('sites not placed in cfg["parts"]: %s' % missing)

    def art_file(r): return f"_art/{slug}/{r['file']}"

    def area_art(a):
        p = a.get('map_pdf_page')
        return [art_file(r) for r in art_by_page.get(p, []) if r['kind'] in ('map', 'plan', 'diagram', 'handout')] if p else []

    def site_art(s):
        return list(dict.fromkeys(art_file(r) for m in (s.get('maps') or []) for r in art_by_page.get(m.get('pdf_page'), []) if r['kind'] in ('map', 'plan', 'handout', 'diagram')))

    def cites(x):
        c = x.get('cites') or []
        if not c and x.get('book_page'):
            c = [f"b.{x['book_page']}"]
        return ', '.join(c)

    def bq(t): return '\n'.join('> ' + l for l in t.strip().splitlines())

    def render_block_2024(cv):
        b = cv.get('block_2024')
        if not b:
            return f"*2024: no block — {cv.get('notes') or 'see notes'}*"
        L = [f"**2024 BLOCK** *(from {cv.get('srd_base') or 'the printed numbers'}; CR {b.get('cr')} · {b.get('xp')} XP · prof +{b.get('prof')})* — {b.get('size_type_alignment', '')}",
             f"**AC** {b.get('ac')} ({b.get('ac_note', '')}) · **HP** {b.get('hp')} ({b.get('hp_note', '')}) · **Speed** {b.get('speed')}"]
        ab = b.get('abilities') or {}
        if isinstance(ab, dict):
            L.append('**STR** %s **DEX** %s **CON** %s **INT** %s **WIS** %s **CHA** %s' % tuple(ab.get(k, '?') for k in ('str', 'dex', 'con', 'int', 'wis', 'cha')))
        elif ab:
            L.append(f'**Abilities** {ab}')
        for k, lab in (('saves', 'Saves'), ('skills', 'Skills'), ('senses', 'Senses'), ('languages', 'Languages')):
            if b.get(k): L.append(f"**{lab}** {b[k]}")
        for k, lab in (('traits', 'Traits'), ('actions', 'Actions'), ('bonus_actions', 'Bonus Actions'), ('reactions', 'Reactions')):
            if b.get(k): L.append(f"**{lab}.** " + ' · '.join(b[k]))
        sp = b.get('spellcasting')
        if sp:
            parts = [f"{lvl}: {', '.join(names)}" for lvl, names in (sp.get('spells') or {}).items() if names]
            L.append(f"**Spellcasting** ({sp.get('ability')}; DC {sp.get('dc')}, +{sp.get('attack')} to hit; slots {sp.get('slots')}) — " + '; '.join(parts))
            if sp.get('notes'): L.append(f"*Spell notes:* {sp['notes']}")
        if b.get('gear'): L.append('**Gear** ' + '; '.join(b['gear']))
        if b.get('tactics_as_printed'): L.append(f"**Tactics (as printed)** {b['tactics_as_printed']}")
        if cv.get('cr_reasoning'): L.append(f"*CR:* {cv['cr_reasoning']}")
        if cv.get('notes'): L.append(f"*Conversion notes:* {cv['notes']}")
        return '\n'.join(L)

    enc_by_where = collections.defaultdict(list)
    for e in M['encounters'].values():
        enc_by_where[(e.get('where') or '').split(' ')[0]].append(e)
    npc_by_id = M['npcs']

    def render_encounter(e):
        L = [f"**◆ ENCOUNTER — {e['name']}** *({e.get('kind')}; {cites(e)}{'; ' + (str(e['el']) if str(e['el']).upper().startswith('EL') else 'EL ' + str(e['el'])) if e.get('el') else ''})*"]
        if e.get('trigger'): L.append(f"- **Trigger:** {e['trigger']}")
        if e.get('creatures'): L.append('- **Creatures:** ' + '; '.join(f"{c.get('name')} ×{c.get('count')} (stats: {c.get('stats_where')})" for c in e['creatures']))
        if e.get('npcs'): L.append('- **NPCs:** ' + ', '.join(e['npcs']))
        if e.get('tactics'): L.append(f"- **Tactics:** {e['tactics']}")
        if e.get('development'): L.append(f"- **Development:** {e['development']}")
        if e.get('nonviolent_paths'): L.append(f"- **Nonviolent path:** {e['nonviolent_paths']}")
        return '\n'.join(L)

    def render_area(a):
        art = area_art(a)
        head = f"##### {a.get('key') or ''} — {a['name']}".replace('##### None — ', '##### ').replace('#####  — ', '##### ')
        head += f" *(b.{a.get('book_page')}{' · map: ' + ', '.join('`' + x + '`' for x in art) if art else ''})*  `{a['id']}`"
        L = [head]
        if a.get('read_aloud'): L.append(bq(a['read_aloud']))
        if a.get('description'): L.append(a['description'])
        if a.get('dimensions_light'): L.append(f"**Dimensions / light:** {a['dimensions_light']}")
        ex = a.get('exits') or []
        if ex:
            L.append('**EXITS:**')
            for e in ex:
                bits = [f"{e.get('direction') or '—'}", f"{e.get('how') or 'way'}", f"→ `{e.get('to_id') or e.get('to')}`"]
                if e.get('locked'): bits.append('LOCKED')
                if e.get('dc'): bits.append(f"DC {e['dc']}")
                if e.get('note'): bits.append(f"— {e['note']}")
                bits.append(f"[{e.get('confidence')}]")
                L.append('- ' + ' '.join(str(b) for b in bits))
        else:
            L.append('**EXITS:** none printed — a scene, not a room.')
        if a.get('creatures'):
            cc = []
            for c in a['creatures']:
                cv = conv.get(c.get('name')); tag = ''
                if cv and cv.get('block_2024'):
                    tag = f" → 2024: {cv.get('srd_base') or 'custom'} CR {cv['block_2024'].get('cr')}"
                cc.append(f"{c.get('name')} ×{c.get('count')} (stats: {c.get('stats_where')}){tag}")
            L.append('**Creatures:** ' + '; '.join(cc))
        if a.get('npcs'): L.append('**NPCs:** ' + ', '.join(f"{n} ({npc_by_id[n]['name']})" if n in npc_by_id else n for n in a['npcs']))
        if a.get('treasure'):
            L.append('**Treasure:** ' + '; '.join(
                f"{t.get('item')}{' ×' + str(t['qty']) if t.get('qty') not in (None, 1) else ''}{' (' + str(t['value_gp']) + ' gp)' if t.get('value_gp') else ''}{' — ' + t['where'] if t.get('where') else ''}{' — ' + t['note'] if t.get('note') else ''}"
                for t in a['treasure']))
        if a.get('traps_hazards'): L.append('**Traps / hazards:** ' + '; '.join(f"{t.get('name')}: {t.get('mechanics')} ({t.get('cite')})" for t in a['traps_hazards']))
        if a.get('events'): L.append(f"**Events:** {a['events']}")
        if a.get('dm_options'): L.append(f"**DM options:** {a['dm_options']}")
        if a.get('el_or_cr'): L.append(f"**EL (printed):** {a['el_or_cr']}")
        L.append('**STATUS:** unexplored')
        for e in enc_by_where.get(a['id'], []):
            L.append(''); L.append(render_encounter(e))
        return '\n'.join(L)

    # ---- keyed
    K = [f'<!-- FILE-START · {STAMP} -->', '', f"# {cfg['title'].upper()} — keyed for this campaign (D&D 5e 2024)",
         f"*{cfg['source']}. Keyed {STAMP} from the owner's PDF `{cfg['pdf']}` by `_tools/module_ingest.py` (`_tools/ingest/{slug}/`). **STATUS: KEYED, UNPLAYED.***", '',
         '## How this is keyed',
         f"- **THE GRAPH (binding): `{folder}/{slug}-graph.json`** — every site and keyed area is a node with a `status` (unseen | seen | explored), every exit an edge with its door type and a confidence tag (`text` = the book says so; `map` = read off the map; `inferred` = the reader's inference — a question, not a fact). **Read the node's edges before writing any EXITS line. Update `status` in the same write as the annotation here.** The machine index of everything is `{slug}.yaml`.",
         f"- **Source of record:** the PDF + `{ARCH}` (the page-marked archive: every page OCR'd, then read against its image). Cites are `b.N` = **book page; PDF page = book page + {cfg['page_offset']}.** Serve it by section: `python3 _tools/lore.py --book {slug.upper()} \"<section>\"` / `--page {slug.upper()} N` / `--search \"<text>\"`. THIS file is the corrected authority for names and numbers. **Load this file by section (grep the node id or the `###` heading), never whole.**",
         f"- **`DM_BRIEF.md` is read at the start of EVERY session this module runs** (the player's standing instruction): the running rules, the fixed timetables, the era notes, and every 'if the PCs do X' the book gives, indexed by when it fires.",
         "- **SENTINEL-17 — SPOILER FIREWALL applies to this entire file** (one reserve block, open to close). Distinctive names are registered in `_reserve_watchlist.md` and release only by play, with a row in `DM_GUIDE.md ## release log`.",
         "- **NO EMBELLISHMENT (the table's standing ruling: *no made-up friction, just follow the module*):** the module text of each keyed area is sole authority. Nothing authored at contact. Where the book says 'at the DM's option', the option is recorded and the choice is made at the table.",
         f"- **Conversion doctrine (→ 2024), applied here and in `{slug}.yaml`:** a same-name monster is the 2024 SRD entry of that name; a classed NPC is the nearest SRD NPC block re-tuned to the printed level; **hit points stay as the book keys them**; ability scores carry straight across; printed spells are mapped to their 2024 names (a spell with no 2024 equivalent is dropped and named as dropped); DCs are 2024 (8 + proficiency + modifier). Every converted block carries its printed block beside it and its conversion notes. **Nothing is inflated**; the scaling doctrine only ever scales DOWN, and that is the player's call at the table.",
         "- **XP and EL/CR:** the book's own difficulty ratings are printed in each area's line for reference (never read aloud — sentinel-14); XP is awarded from the 2024 CR of what is actually fought and SHOWN per the table's rule (`canon/world-rules.md`).",
         f"- **Art:** `_art/{slug}/INDEX.md` — every plate and map cut from the book, DM-side maps under `dm/`, player plates under `player/` with the moment in play to show each. A keyed area's map is linked in its heading line.",
         "- ⚠ **Printed inconsistencies are kept as printed and listed in `DM_BRIEF.md ## printed errors`;** the DM rules each at the table."]
    K += [f"- {x}" for x in cfg['how_keyed_extra']]
    K += ['', '---', '', '[DM-RESERVE-START]', '', '## THE SPINE — what this module is', cfg.get('spine', ''), '', "### The book's chapters"]
    for s in M['sections']:
        if s.get('level') in (2, 3) and s.get('book_page'):
            K.append(f"- b.{s['book_page']} · {'  ' * (s['level'] - 2)}**{s['heading']}** — {s['summary']}")
    K.append('')
    areas_by_site = collections.defaultdict(list)
    for a in M['areas'].values():
        areas_by_site[a.get('site')].append(a)
    orphan = [a for s, v in areas_by_site.items() for a in v if s not in M['sites']]
    used = set()
    for part, sites in PART.items():
        K += [f'## {part}', '']
        for sid in sites:
            s = M['sites'][sid]
            K.append(f"{'###' if sid.count('/') == 0 else '####'} {s['name']} *({s.get('kind')}; b.{', '.join(str(p) for p in s.get('book_pages') or [])}{'; campaign file: ' + s['campaign_id'] if s.get('campaign_id') else ''})*  `{sid}`")
            sa = site_art(s)
            if sa: K.append('**Maps:** ' + ', '.join(f'`{x}`' for x in sa))
            if s.get('public'): K.append(f"**What a traveller could know:** {s['public']}")
            if s.get('dm'): K.append(f"**What the DM knows:** {s['dm']}")
            K += ['**STATUS:** unvisited', '']
            for e in enc_by_where.get(sid, []):
                K += [render_encounter(e), '']; used.add(e['id'])
            for a in areas_by_site.get(sid, []):
                K += [render_area(a), '']
                for e in enc_by_where.get(a['id'], []): used.add(e['id'])
        K.append('')
    if orphan:
        K.append('### Areas whose site has no header (reader-assigned site ids — fix cfg aliases)')
        for a in orphan: K += [render_area(a), '']
    rest = [e for e in M['encounters'].values() if e['id'] not in used]
    if rest:
        K += ['## ENCOUNTERS NOT TIED TO ONE KEYED PLACE (random and roaming)', '']
        for e in rest: K += [f"*where: {e.get('where')}*", render_encounter(e), '']
    K.append('## RANDOM-ENCOUNTER AND OTHER TABLES (transcribed)')
    for t in M['tables']:
        K.append(f"### {t['name']} *(b.{t.get('book_page')}; {t.get('die')})*")
        K += [f"- **{r.get('roll')}** — {r.get('result')}" for r in t.get('rows') or []] + ['']
    K += ['## THE PEOPLE — every named NPC (printed block beside its 2024 block)', '']
    for nid, n in M['npcs'].items():
        K.append(f"### {n['name']} `{nid}` *({n.get('line_3e') or 'no stats printed'}; {cites(n)}{'; campaign file: ' + n['campaign_id'] if n.get('campaign_id') else ''})*")
        if n.get('role'): K.append(f"**Role:** {n['role']}")
        if n.get('where'): K.append(f"**Where:** {n['where']}")
        for k, lab in (('wants', 'Wants'), ('knows', 'Knows'), ('secret', 'Secret')):
            if n.get(k): K.append(f"**{lab}:** {n[k]}")
        if n.get('voice'): K.append(f"**Voice (printed lines):** {n['voice']}")
        if n.get('relations'): K.append('**Relations:** ' + '; '.join(f"{r.get('to')} — {r.get('how')}" for r in n['relations']))
        if n.get('stats_3e'): K += ['```text', n['stats_3e'].strip(), '```']
        if nid in conv: K.append(render_block_2024(conv[nid]))
        K.append('')
    K += ['## THE CREATURES — every block the book prints or names (printed beside 2024)', '']
    for cid, c in M['creatures'].items():
        K.append(f"### {cid} *(b.{c.get('book_page')}; used at: {', '.join(c.get('used_at') or []) or '—'})*")
        if c.get('notes'): K.append(f"*{c['notes']}*")
        if c.get('stats_3e'): K += ['```text', c['stats_3e'].strip(), '```']
        if cid in conv: K.append(render_block_2024(conv[cid]))
        K.append('')
    K += ['## THE ITEMS — every treasure line and magic item (as printed)', '']
    for it in M['items']:
        K.append(f"- **{it.get('name')}** ({it.get('kind')}{', magic' if it.get('magic') else ''}; b.{it.get('book_page')}) — where: {it.get('where')}{'; value ' + str(it['value_gp']) + ' gp' if it.get('value_gp') else ''}. {it.get('description') or ''}")
    K += ['', '## NEW RULES THE BOOK INTRODUCES — printed mechanics; convert at first use', '']
    for r in M['rules_new']:
        K += [f"### {r.get('name')} *({r.get('kind')}; b.{r.get('book_page')})*", r.get('summary') or '', '']
    K += ['[DM-RESERVE-END]', '', f'<!-- FILE-END · {STAMP} -->']
    od = os.path.join(OUT, folder); os.makedirs(od, exist_ok=True)
    open(os.path.join(od, f'{slug}-keyed.md'), 'w', encoding='utf-8').write('\n'.join(K) + '\n')

    # ---- DM brief
    B = [f'<!-- FILE-START · {STAMP} -->', '', f"# DM_BRIEF — *{cfg['title']}*: READ THIS AT THE START OF EVERY SESSION THE MODULE RUNS",
         f"*The player's standing instruction: a module's instructions to the DM are re-read every session it runs. This file is those instructions, indexed by when they fire, plus the open table questions. DM-reserve whole. The key is `{slug}-keyed.md`; the graph `{slug}-graph.json`; the art `_art/{slug}/INDEX.md`.*",
         '', '[DM-RESERVE-START]', '']
    if cfg['open_questions']:
        B.append('## the open table questions — put ONE per turn, itemised, with a recommendation')
        B += [f"{i + 1}. {q}" for i, q in enumerate(cfg['open_questions'])] + ['']
    B.append('## the timeline — the history, the fixed timetables, and the clocks (binding)')
    B += [f"- **{t.get('when')}** — {t.get('event')} *(b.{t.get('book_page')})*" for t in M['timeline']] + ['']
    B.append('## the running rules, by when they fire')
    groups = collections.OrderedDict()
    for d in M['dm_instructions']:
        groups.setdefault(d.get('when') or 'always', []).append(d)
    for w in sorted(groups, key=lambda w: (0 if w == 'session-start' else 1 if w == 'always' else 2 if w.startswith('on-arrival') else 3, w)):
        B.append(f'### {w}')
        B += [f"- **{d.get('topic')}** — {d.get('text')} *(b.{d.get('book_page')})*" for d in groups[w]] + ['']
    B.append('## era notes — every date-bound fact the readers flagged (decide once)')
    B += [f"- {e.get('text')} *(b.{e.get('book_page')})*" for e in M['era_notes']] + ['']
    B.append('## conflicts with the campaign record (the record is senior)')
    B += [f"- **Campaign:** {c.get('campaign_says')} **Book:** {c.get('book_says')} *(b.{c.get('book_page')})*" for c in M['campaign_conflicts']] + ['']
    B.append('## printed errors and reader notes (kept as printed; rule at the table)')
    B += [f"- **{r}:** {n}" for r, n in M['notes'].items() if n] + ['', '[DM-RESERVE-END]', '', f'<!-- FILE-END · {STAMP} -->']
    open(os.path.join(od, 'DM_BRIEF.md'), 'w', encoding='utf-8').write('\n'.join(B) + '\n')

    # ---- graph
    nodes = []
    for sid, s in M['sites'].items():
        nodes.append(dict(id=sid, label=s['name'], kind='site', site_kind=s.get('kind'), parent=s.get('parent'), book_pages=s.get('book_pages'),
                          campaign_id=s.get('campaign_id'), maps=site_art(s), art=[], status='unvisited', summary_public=s.get('public'), summary_dm=s.get('dm')))
    for aid_, a in M['areas'].items():
        nodes.append(dict(id=aid_, label=a['name'], kind='area', site=a.get('site'), key=a.get('key'), book_page=a.get('book_page'), maps=area_art(a), art=[],
                          status='unseen', read_aloud=a.get('read_aloud'), summary=a.get('description'), dimensions_light=a.get('dimensions_light'),
                          creatures=a.get('creatures'), npcs=a.get('npcs'), treasure=a.get('treasure'), traps_hazards=a.get('traps_hazards'),
                          events=a.get('events'), dm_options=a.get('dm_options'), el=a.get('el_or_cr')))
    for r in art_rows:
        if r['kind'] in ('illustration', 'cover', 'handout'):
            for n in nodes:
                if n['kind'] == 'site' and n['label'].lower() in ((r.get('trigger') or '') + ' ' + (r.get('depicts') or '')).lower():
                    n['art'].append(art_file(r))
    G = dict(meta=dict(module=f"{cfg['title']} ({cfg['source']}) — keyed for 5e 2024", companion_doc=f'{folder}/{slug}-keyed.md', index=f'{folder}/{slug}.yaml',
                       brief=f'{folder}/DM_BRIEF.md', archive=f'{ARCH} (lore.py book key {slug.upper()})', art=f'_art/{slug}/INDEX.md',
                       built=f"{STAMP} — composed by _tools/module_ingest.py from the readers' digests (_tools/ingest/{slug}/)",
                       status_vocab='sites: unvisited | visited; areas: unseen | seen (by eye or from a doorway) | explored (entered)',
                       edge_confidence="text = the book states it; map = read off the printed map; inferred = a reader's inference (verify at contact)",
                       rule="Before any EXITS line, read this node's edges. Update status in the same write as the keyed-file annotation. Unresolved targets (target null) are off-map or generic — name them from target_label.",
                       counts=dict(sites=len(M['sites']), areas=len(M['areas']), edges=len(M['edges']))), nodes=nodes, edges=M['edges'])
    json.dump(G, open(os.path.join(od, f'{slug}-graph.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    # ---- yaml
    def strip(d):
        if isinstance(d, dict): return {k: strip(v) for k, v in d.items() if k not in ('_readers', '_reader')}
        if isinstance(d, list): return [strip(x) for x in d]
        return d
    Y = collections.OrderedDict()
    Y['adventure'] = cfg['title']; Y['source'] = cfg['source']; Y['keyed_for'] = cfg.get('keyed_for'); Y['built'] = STAMP
    Y['status'] = 'KEYED, UNPLAYED'; Y['base_year'] = cfg.get('base_year')
    Y['files'] = dict(keyed=f'{slug}-keyed.md', graph=f'{slug}-graph.json', brief='DM_BRIEF.md', archive=ARCH, art=f'_art/{slug}/INDEX.md')
    Y['sites'] = [strip(s) for s in M['sites'].values()]
    Y['areas'] = [dict(strip(a), status='unexplored', maps=area_art(a)) for a in M['areas'].values()]
    Y['encounters'] = [strip(e) for e in M['encounters'].values()]
    def with_conv(coll):
        out = []
        for k, v in coll.items():
            d = strip(v)
            if k in conv:
                d['block_2024'] = conv[k].get('block_2024'); d['srd_base'] = conv[k].get('srd_base')
                d['conversion_notes'] = conv[k].get('notes'); d['cr_reasoning'] = conv[k].get('cr_reasoning')
            out.append(d)
        return out
    Y['npcs'] = with_conv(M['npcs']); Y['creatures'] = with_conv(M['creatures'])
    for k in ('items', 'tables', 'rules_new', 'dm_instructions', 'timeline', 'era_notes', 'campaign_conflicts'):
        Y[k] = [strip(x) for x in M[k]]
    Y['art'] = art_rows
    yaml.add_representer(collections.OrderedDict, lambda d, data: d.represent_dict(data.items()))
    open(os.path.join(od, f'{slug}.yaml'), 'w', encoding='utf-8').write(f'# FILE-START · {STAMP}\n' + yaml.dump(Y, allow_unicode=True, sort_keys=False, width=110) + f'# FILE-END · {STAMP}\n')

    # ---- art index
    A = [f'<!-- FILE-START · {STAMP} -->', '', f"# _art/{slug} — plate index & show-triggers (DM-side)",
         f"Player plates live in `player/` and are SHOWN to the player (as an image in chat) when the fiction reaches their trigger — the DM holding up the illustration. DM images (`dm/`: every map, plan and diagram, and any plate that spoils) are NEVER shown; a player map, when one is needed, is generated from `{slug}-graph.json` status. Mark each plate's `shown:` field when fired. Source: *{cfg['title']}* ({cfg['source']}); {cfg.get('art_credits', '')}. Cut from the PDF {STAMP} by `_tools/module_ingest.py crop`; every illustration, map and plan the readers recorded is here. Decorative page borders are the frame, not art, and were not cut.",
         '', '[DM-RESERVE-START]', '', '## player plates (`player/`)', '| file | PDF p. | book p. | depicts | spoiler | trigger (show when) | shown |', '|---|---|---|---|---|---|---|']
    A += [f"| {r['file'][7:]} | {r['pdf_page']} | {r['book_page']} | {r['depicts']}{' — *' + r['caption'] + '*' if r.get('caption') else ''} | {r['spoiler']}{' — ' + r['why'] if r.get('why') else ''} | {r.get('trigger')} | no |"
          for r in art_rows if r['file'].startswith('player/')]
    A += ['', '## DM maps, plans and diagrams (`dm/`) — never shown', '| file | PDF p. | book p. | kind | depicts | note |', '|---|---|---|---|---|---|']
    A += [f"| {r['file'][3:]} | {r['pdf_page']} | {r['book_page']} | {r['kind']} | {r['depicts']} | {r.get('why') or ''} {('— ' + r['trigger']) if r.get('trigger') and r['trigger'] != 'never' else ''} |"
          for r in art_rows if r['file'].startswith('dm/')]
    A += ['', '[DM-RESERVE-END]', '', f'<!-- FILE-END · {STAMP} -->']
    ad = os.path.join(OUT, '_art', slug); os.makedirs(ad, exist_ok=True)
    open(os.path.join(ad, 'INDEX.md'), 'w', encoding='utf-8').write('\n'.join(A) + '\n')

    # ---- watchlist
    wl = os.path.join(od, 'watchlist_terms.txt')
    if not os.path.exists(wl):
        seen = collections.OrderedDict()
        for t in M['sealed_terms']:
            seen.setdefault(t['term'].strip(), t.get('why'))
        open(wl, 'w', encoding='utf-8').write(cfg.get('watchlist_header', f"# --- {cfg['title']}, staged {STAMP}, unplayed ---") + '\n' +
                                             '\n'.join(f"{k}    # {v}" for k, v in seen.items()) + '\n')
        print('watchlist_terms.txt written RAW from the readers - CURATE IT BY HAND (distinctive proper nouns only; strip the # comments) before it goes into _reserve_watchlist.md')
    for f in (f'{slug}-keyed.md', f'{slug}.yaml', f'{slug}-graph.json', 'DM_BRIEF.md'):
        print(f, os.path.getsize(os.path.join(od, f)), 'bytes')
    if orphan: print('ORPHAN AREAS (site id has no site record):', [a['id'] for a in orphan])
    if rest: print('encounters not tied to a keyed place:', [e['id'] for e in rest])


# ----------------------------------------------------------------------------- check
def stage_check(cfg, work):
    import yaml
    slug, folder = cfg['slug'], cfg['folder']
    od = os.path.join(work, 'out', folder)
    ok = True
    for f in glob.glob(os.path.join(work, 'out', '**', '*.md'), recursive=True) + glob.glob(os.path.join(work, 'out', '**', '*.py'), recursive=True):
        if f.endswith('SKILL.md'):
            continue    # YAML-frontmatter skill files are marker-exempt (CLAUDE.md ## 6)
        raw = open(f, 'rb').read()
        lines = [l for l in raw.decode('utf-8', 'replace').splitlines() if l.strip()]
        head = lines[1] if f.endswith('.py') and lines[0].startswith('#!') else lines[0]
        good = raw.count(b'\x00') == 0 and 'FILE-START' in head and 'FILE-END' in lines[-1]
        depth = raw.count(b'[DM-RESERVE-START]') - raw.count(b'[DM-RESERVE-END]')
        print(('ok  ' if good and depth == 0 else 'BAD ') + os.path.relpath(f, work), len(raw), 'bytes', '' if depth == 0 else f'RESERVE DEPTH {depth:+d}')
        ok &= good and depth == 0
    G = json.load(open(os.path.join(od, f'{slug}-graph.json'), encoding='utf-8'))
    Y = yaml.safe_load(open(os.path.join(od, f'{slug}.yaml'), encoding='utf-8'))
    ids = {n['id'] for n in G['nodes']}
    bad = [e for e in G['edges'] if e['target'] and e['target'] not in ids]
    unres = sum(1 for e in G['edges'] if not e['target'])
    print(f"graph: {len(G['nodes'])} nodes, {len(G['edges'])} edges, {unres} unresolved targets, {len(bad)} dangling ids")
    print(f"yaml: {len(Y['sites'])} sites, {len(Y['areas'])} areas, {len(Y['encounters'])} encounters, {len(Y['npcs'])} npcs, {len(Y['creatures'])} creatures, {len(Y['items'])} items")

    # AUDIT FIX: the only id this stage validated was an edge target, so EVERY other
    # id-bearing field was invisible to the pipeline's own gate - an aliased site parent, an
    # encounter's `where` (which drives placement), an npc id in an area's list, a creature's
    # `used_at`, a running rule's trigger tail. Five of those were unreached by the alias pass
    # for the whole of this build and nothing could have told us. This turns "which fields did
    # we remember to alias?" into a test that fails loudly.
    every = {s['id'] for s in Y['sites']} | {a['id'] for a in Y['areas']}
    def idish(v):
        return isinstance(v, str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*(?:/[a-z0-9-]+)?', v or '')
    stale = []
    for s in Y['sites']:
        if idish(s.get('parent')) and s['parent'] not in every: stale.append(('site.parent', s['id'], s['parent']))
    for a in Y['areas']:
        if idish(a.get('site')) and a['site'] not in every: stale.append(('area.site', a['id'], a['site']))
    for e in Y['encounters']:
        w = (e.get('where') or '').split(' ')[0]
        if idish(w) and w not in every: stale.append(('encounter.where', e.get('id'), w))
    npc_ids = {n['id'] for n in Y['npcs']}
    for coll, key in ((Y['areas'], 'npcs'), (Y['encounters'], 'npcs')):
        for r in coll:
            for n in (r.get(key) or []):
                if idish(n) and n not in npc_ids: stale.append((key, r.get('id'), n))
    # a tactical-encounter book (3.5 'tactical encounter format') files its monsters
    # under the ENCOUNTER that carries the block (enc-t2), not the keyed area; an encounter id is a valid used_at.
    enc_ids = {e.get('id') for e in Y['encounters']}
    for c in Y['creatures']:
        for u in (c.get('used_at') or []):
            if idish(u) and u not in every and u not in enc_ids: stale.append(('creature.used_at', c.get('name'), u))
    for d in (Y.get('dm_instructions') or []):
        w = d.get('when') or ''
        if ':' in w:
            head, _, tail = w.partition(':')
            # only the heads that actually carry an id - an `on-event:` tail is an event slug
            # and is legitimately id-shaped. Keep this list in step with the alias pass above.
            if head in ('on-arrival-at', 'on-leaving', 'on-entering') and idish(tail) and tail not in every:
                stale.append(('dm_instruction.when', d.get('topic'), w))
    if stale:
        print('STALE IDS (%d) - a field the alias pass did not reach, or a typo:' % len(stale))
        for kind, owner, v in stale[:25]: print('   %-22s %-28s -> %s' % (kind, str(owner)[:28], v))
    else:
        print('id fields: clean (parents, area sites, encounter placements, npc lists, used_at, triggers)')
    ok &= not stale

    print('CHECK', 'OK' if ok and not bad else 'FAILED')
    return 0 if ok and not bad else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage', choices=['render', 'ocr', 'brief', 'assemble', 'crop', 'merge', 'compose', 'check'])
    ap.add_argument('--cfg', required=True); ap.add_argument('--work')
    a = ap.parse_args()
    cfg = load_cfg(a.cfg)
    work = a.work or os.path.join(ROOT, '_tools', 'ingest', cfg['slug'], 'work')
    os.makedirs(work, exist_ok=True)
    rc = globals()['stage_' + a.stage](cfg, work)
    sys.exit(rc or 0)


if __name__ == '__main__':
    main()
# FILE-END · S0 · 2026-11-29

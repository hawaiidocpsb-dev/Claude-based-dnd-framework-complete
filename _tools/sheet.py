#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""sheet.py - each character's mechanics as data (state/sheets/sheet-<slug>.json), with the views rendered from it.

WHY (the player asked for "character data"): hit points, slots, XP, attunements and the prepared list lived in
prose on four sheets, each with several dated lines that disagreed; `_RESUME.md` and every summary shown at the table
re-read that prose. Now the ONE BODY for the numbers is the JSON; the markdown sheet keeps the prose and gets a rendered
numbers block; `_RESUME.md`'s mechanics block and the stat card are rendered from the same JSON.

    python3 _tools/sheet.py show <who>                        # the whole record, readable
    python3 _tools/sheet.py resume                            # the "MECHANICS AT THE OPEN" block for _RESUME.md (every sheet)
    python3 _tools/sheet.py hp <who> <+n|-n|=n> [--temp n]
    python3 _tools/sheet.py slot <who> <level> [-n|+n]        # a cast: `slot hero 3 -1`
    python3 _tools/sheet.py xp <who> <+n>                     # awards; warns when a threshold is crossed
    python3 _tools/sheet.py use <who> "<resource>" [-n|+n]    # Arcane Recovery, Overchannel, Lay on Hands, Action Surge ...
    python3 _tools/sheet.py rest <who> long|short             # long: hp, slots, long-rest resources, hit dice half; short: short-rest resources
    python3 _tools/sheet.py prepare <who> <loadout-name|list> # switch the prepared list to a named loadout, or set it: "Fireball, Fly, ..."
    python3 _tools/sheet.py effect <who> add "Contingency" --until "dawn of the next day" [--note ...] | remove "Contingency"
    python3 _tools/sheet.py set <who> <dot.path> <value>      # anything else: `set hero ac.value 21`, `set companion resources.0.left 2`
    python3 _tools/sheet.py stamp <who|all> "<as-of text>"    # e.g. "S12 beat 7, late afternoon, the third day of the month"
    python3 _tools/sheet.py render [who|all]                  # rewrite the numbers block in the markdown sheet(s)
    python3 _tools/sheet.py card <who> [out.html]             # the stat card page (player-safe)
    python3 _tools/sheet.py lint                              # every JSON well-formed and self-consistent

<who> = any slug with a state/sheets/sheet-<slug>.json (e.g. `hero` for sheet-hero.json); short names go in ALIAS. Every write re-renders the
markdown block, so the sheet never disagrees with the JSON. Slots: `slots_left` never exceeds `slots_max`; a cast
below zero is refused. The XP thresholds are the 2024 table.
"""
import os, re, sys, json, io, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'state', 'sheets')
XP_TABLE = [0, 300, 900, 2700, 6500, 14000, 23000, 34000, 48000, 64000, 85000, 100000, 120000, 140000, 165000, 195000, 225000, 265000, 305000, 355000]
ALIAS = {}   # optional short names -> sheet slug, e.g. {'hero': 'hero-of-the-tale'}


class _MdFiles(dict):
    """slug -> the markdown sheet that carries the rendered numbers block.
    A sheet JSON may name its own file in an 'md_file' field; otherwise pc/pc-<slug>.md,
    then npc/npc-<slug>.md (a companion the DM runs), whichever exists."""
    def get(self, s, default=None):
        try:
            d = json.load(io.open(os.path.join(DIR, 'sheet-%s.json' % s), encoding='utf-8'))
            if d.get('md_file'): return d['md_file']
        except Exception:
            pass
        for cand in ('pc/pc-%s.md' % s, 'npc/npc-%s.md' % s):
            if os.path.exists(os.path.join(ROOT, cand)): return cand
        return default


MD_FILE = _MdFiles()
START, END = '<!-- SHEET-NUMBERS-START (rendered by _tools/sheet.py from state/sheets/ — do not hand-edit) -->', '<!-- SHEET-NUMBERS-END -->'


def slug(who):
    w = who.lower().strip()
    return ALIAS.get(w, w)


def path(who):
    return os.path.join(DIR, 'sheet-%s.json' % slug(who))


def load(who):
    with io.open(path(who), encoding='utf-8') as f:
        return json.load(f)


def save(who, d):
    with io.open(path(who), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, indent=1, ensure_ascii=False); f.write('\n')
    render(who)


def all_slugs():
    return [f[6:-5] for f in sorted(os.listdir(DIR)) if f.startswith('sheet-') and f.endswith('.json')]


def fmt_slots(sp, compact=False):
    if not sp or not sp.get('slots_max'): return ''
    lv = sorted(sp['slots_max'], key=int)
    if compact and all(sp['slots_left'].get(l, 0) == sp['slots_max'][l] for l in lv): return 'all full (' + '/'.join(str(sp['slots_max'][l]) for l in lv) + ')'
    return '/'.join(str(sp['slots_left'].get(l, 0)) for l in lv) + ' of ' + '/'.join(str(sp['slots_max'][l]) for l in lv)


def level_for(xp):
    lvl = 1
    for i, t in enumerate(XP_TABLE):
        if xp >= t: lvl = i + 1
    return lvl


# ------------------------------------------------------------------ views
def one_line(d):
    sp = d.get('spellcasting') or {}
    bits = ['**%s** — %s' % (d['name'].upper(), ' / '.join('%s %s%s' % (c['class'], c['level'], ' (' + c['subclass'] + ')' if c.get('subclass') else '') for c in d['classes'])),
            'HP %s/%s%s' % (d['hp']['current'], d['hp']['max'], (' +%s temp' % d['hp']['temp']) if d['hp'].get('temp') else ''),
            'AC %s' % d['ac']['value']]
    if sp.get('dc'): bits.append('DC %s / %s' % (sp['dc'], sp['attack']))
    if sp.get('slots_max'): bits.append('slots LEFT %s' % fmt_slots(sp))
    res = [r for r in d.get('resources', []) if r.get('max') is not None]
    if res: bits.append(' · '.join('%s %s/%s' % (r['name'], r['left'], r['max']) for r in res))
    if d.get('xp') is not None: bits.append('XP %s (%s)' % (format(d['xp'], ','), ('next ' + format(d['xp_next'] or XP_TABLE[min(len(XP_TABLE) - 1, level_for(d['xp']))], ',')) if (d.get('xp_next') or level_for(d['xp']) < len(XP_TABLE)) else 'the top of the table'))  
    return ' · '.join(bits)


def resume_block_classic():
    out = ['**MECHANICS AT THE OPEN** *(rendered by `python3 _tools/sheet.py resume` from `state/sheets/`; the JSON wins on any conflict)*']
    for s in all_slugs():
        d = load(s)
        line = '- ' + one_line(d)
        sp = d.get('spellcasting') or {}
        extras = []
        for e in sp.get('running_effects', []) or []:
            extras.append('%s to %s%s' % (e['spell'], e.get('until', '?'), (' (' + e['note'] + ')') if e.get('note') else ''))
        for c in d.get('consumables_on_person', []) or []:
            if c.get('count') is not None: extras.append('%s %s%s' % (c['item'], c['count'], (' ' + c['unit']) if c.get('unit') else ''))
        for c in d.get('clocks', []) or []:
            extras.append('%s %s' % (c['what'], c['when']))
        if d.get('attunement', {}).get('items'): extras.append('attuned: ' + ', '.join(d['attunement']['items']))
        if extras: line += '. ' + ' · '.join(extras) + '.'
        line += ' *(as of %s)*' % d.get('as_of', '?')
        out.append(line)
    return '\n'.join(out)


_CODE_PAREN = re.compile(r'\s*\((?:C-)?S\d+(?:[.-]\d+)*(?:\s*[,;]\s*(?:C-)?S\d+(?:[.-]\d+)*)*\)')
_CODE_TAIL = re.compile(r'\s*[;,]\s*(?:C-)?S\d+(?:[.-]\d+)+(?=\s*[;,)]|\s*$)')


def clean(t):
    """Resume view only: drop bare audit codes such as (C-S{N}-03) and (S{N} beat 40); the JSON keeps every one."""
    return _CODE_TAIL.sub('', _CODE_PAREN.sub('', str(t)))


def xp_bit(d):
    if d.get('xp') is None: return ''
    nxt = d.get('xp_next') or (XP_TABLE[level_for(d['xp'])] if level_for(d['xp']) < len(XP_TABLE) else None)
    return 'XP %s (%s)' % (format(d['xp'], ','), ('next ' + format(nxt, ',')) if nxt else 'the top of the table')


def resume_entry(d):
    """One character, as a headline plus short labelled sub-lines ."""
    sp = d.get('spellcasting') or {}
    head = ['**%s** — %s' % (d['name'].upper(), ' / '.join('%s %s%s' % (c['class'], c['level'], ' (' + c['subclass'] + ')' if c.get('subclass') else '') for c in d['classes'])),
            'HP %s/%s%s' % (d['hp']['current'], d['hp']['max'], (' +%s temp' % d['hp']['temp']) if d['hp'].get('temp') else ''),
            'AC %s' % d['ac']['value']]
    if sp.get('dc'): head.append('DC %s / %s' % (sp['dc'], sp['attack']))
    if xp_bit(d): head.append(xp_bit(d))
    rows = ['- ' + ' · '.join(head)]
    def sub(label, text):
        if text: rows.append('  - %s: %s' % (label, clean(text)))
    if sp.get('slots_max'): sub('Slots', fmt_slots(sp, compact=True))
    sub('Resources', ' · '.join('%s %s/%s' % (r['name'], r['left'], r['max']) for r in d.get('resources', []) if r.get('max') is not None))
    effects = sp.get('running_effects', []) or []
    sub('Running', ' · '.join('%s to %s%s' % (e['spell'], e.get('until', '?'), (' (' + e['note'] + ')') if e.get('note') else '') for e in effects))
    sub('Carried', ' · '.join('%s %s%s' % (c['item'], c['count'], (' ' + c['unit']) if c.get('unit') else '') for c in d.get('consumables_on_person', []) or [] if c.get('count') is not None))
    heads = set((e['spell'].lower().split() or [''])[0] for e in effects)
    sub('Notes', ' · '.join('%s — %s' % (c['what'], c['when']) for c in d.get('clocks', []) or [] if (c['what'].lower().split() or [''])[0] not in heads))
    if d.get('attunement', {}).get('items'): sub('Attuned', ', '.join(d['attunement']['items']))
    rows.append('  - *As of %s*' % d.get('as_of', '?'))
    return '\n'.join(rows)


def resume_block(classic=False):
    """`sheet.py resume` = readable layout; `sheet.py resume --classic` = the old one-line-per-character layout."""
    if classic: return resume_block_classic()
    out = ['**MECHANICS AT THE OPEN** *(rendered by `python3 _tools/sheet.py resume` from `state/sheets/`; the JSON wins on any conflict)*']
    for s in all_slugs(): out.append(resume_entry(load(s)))
    return '\n'.join(out)


def numbers_block(d):
    sp = d.get('spellcasting') or {}
    L = [START, '',
         '**%s** · %s · %s' % (d['name'], ', '.join('%s %s%s' % (c['class'], c['level'], (' (' + c['subclass'] + ')') if c.get('subclass') else '') for c in d['classes']), d.get('species') or ''),
         '**HP** %s/%s (hit dice %s, %s left) · **AC** %s (%s) · **Speed** %s · **Initiative** %s · **Prof** +%s' % (
             d['hp']['current'], d['hp']['max'], d['hp'].get('hit_dice'), d['hp'].get('hit_dice_left'), d['ac']['value'], d['ac'].get('how', ''), d.get('speed'), d.get('initiative'), d.get('proficiency')),
         '**STR** %s **DEX** %s **CON** %s **INT** %s **WIS** %s **CHA** %s' % tuple(d['abilities'].get(k) for k in ('str', 'dex', 'con', 'int', 'wis', 'cha')),
         '**Saves** ' + ' '.join('%s %s' % (k.upper(), v) for k, v in d['saves'].items() if k != 'notes') + ((' — ' + d['saves']['notes']) if d['saves'].get('notes') else ''),
         '**Skills** ' + ', '.join('%s %s' % (k, v) for k, v in (d.get('skills') or {}).items()) + ' · passive Perception %s' % d.get('passive_perception')]
    if d.get('xp') is not None:
        L.append('**XP** %s (%s)' % (format(d['xp'], ','), ('next level at ' + format(d['xp_next'], ',')) if d.get('xp_next') else 'the top of the level table'))  # no 0 at level 20
    if sp.get('slots_max'):
        L.append('**Spellcasting** (%s) DC %s, %s to hit · **slots LEFT %s** · prepared: %s%s' % (
            sp.get('ability', '').upper(), sp.get('dc'), sp.get('attack'), fmt_slots(sp), sp.get('prepared_list_name') or '', ''))
        L.append('  - prepared now (%d): %s' % (len(sp.get('prepared_now') or []), ', '.join(sp.get('prepared_now') or [])))
        if sp.get('cantrips'): L.append('  - cantrips: ' + ', '.join(sp['cantrips']))
        if sp.get('always_prepared'): L.append('  - always: ' + ', '.join(sp['always_prepared']))
        if sp.get('free_castings'): L.append('  - free castings: ' + '; '.join('%s (%s, %s, %s left)' % (f['spell'], f.get('source'), f.get('uses'), f.get('left')) for f in sp['free_castings']))
        if sp.get('rituals_free'): L.append('  - free rituals: ' + ', '.join(sp['rituals_free']))
        if sp.get('running_effects'): L.append('  - running: ' + '; '.join('%s to %s%s' % (e['spell'], e.get('until'), (' — ' + e['note']) if e.get('note') else '') for e in sp['running_effects']))
    if d.get('resources'):
        L.append('**Resources** ' + ' · '.join('%s %s/%s (%s)' % (r['name'], r.get('left'), r.get('max'), r.get('recharge', '')) for r in d['resources']))
    if d.get('attacks'):
        L.append('**Attacks** ' + ' · '.join('%s %s, %s%s' % (a['name'], a.get('bonus'), a.get('damage'), (' — ' + a['note']) if a.get('note') else '') for a in d['attacks']))
    if d.get('weapon_masteries'): L.append('**Masteries** ' + ', '.join(x if isinstance(x, str) else '%s (%s)' % (x.get('weapon', x.get('name', '?')), x.get('mastery', x.get('property', ''))) for x in d['weapon_masteries']))
    if d.get('attunement'): L.append('**Attuned (%s of %s)** %s' % (len(d['attunement'].get('items') or []), d['attunement'].get('max'), ', '.join(d['attunement'].get('items') or [])))
    if d.get('consumables_on_person'): L.append('**On the person, counted** ' + ' · '.join('%s %s %s' % (c['item'], c.get('count'), c.get('unit') or '') for c in d['consumables_on_person']))
    if d.get('conditions'): L.append('**Conditions** ' + ', '.join(d['conditions']))
    if d.get('clocks'): L.append('**Clocks** ' + ' · '.join('%s — %s' % (c['what'], c['when']) for c in d['clocks']))
    L.append('*As of %s. Edit with `_tools/sheet.py`; never by hand.*' % d.get('as_of'))
    L += ['', END]
    return '\n'.join(L)


def render(who=None):
    for s in ([slug(who)] if who and who != 'all' else all_slugs()):
        md = MD_FILE.get(s)
        if not md or not os.path.exists(os.path.join(ROOT, md)): continue
        p = os.path.join(ROOT, md)
        t = io.open(p, encoding='utf-8').read()
        block = numbers_block(load(s))
        if START in t and END in t:
            a = t.index(START); b = t.index(END) + len(END)
            t = t[:a] + block + t[b:]
        else:
            m = re.search(r'^## (Sheet|Stat block)[^\n]*\n', t, re.M)
            if not m: print('no ## Sheet / ## Stat block heading in', md); continue
            t = t[:m.end()] + '\n' + block + '\n' + t[m.end():]
        # stamp the session from the sheet's own as_of (e.g. 'S12 beat 21 ...' -> S12), not a fixed stamp;
        # the date from STAMP_DATE if set (the table's local date), else today; and skip the write when only the stamp would change.
        sm = re.match(r'\s*(S\d+)', str(load(s).get('as_of') or ''))
        sess = sm.group(1) if sm else 'S0'
        stamp_date = os.environ.get('STAMP_DATE') or datetime.date.today().isoformat()
        t = re.sub(r'FILE-(START|END) · [^·]+ · \d{4}-\d{2}-\d{2}', lambda m: 'FILE-%s · %s · %s' % (m.group(1), sess, stamp_date), t)
        if t == io.open(p, encoding='utf-8').read(): print('unchanged', md); continue
        before_body = re.sub(r'FILE-(START|END) · [^·]+ · \d{4}-\d{2}-\d{2}', '', io.open(p, encoding='utf-8').read())
        if before_body == re.sub(r'FILE-(START|END) · [^·]+ · \d{4}-\d{2}-\d{2}', '', t): print('unchanged (stamp only)', md); continue
        with io.open(p, 'w', encoding='utf-8', newline='\n') as f: f.write(t)
        raw = open(p, 'rb').read(); assert raw.count(b'\x00') == 0 and b'FILE-END' in raw.strip().splitlines()[-1]
        print('rendered', md)


def card(who, out=None):
    d = load(who); sp = d.get('spellcasting') or {}
    out = out or os.path.join(ROOT, '_art', 'player', 'statcard-%s.html' % slug(who))
    def e(x): return html.escape(str(x))
    rows = []
    def row(k, v): rows.append('<tr><th>%s</th><td>%s</td></tr>' % (e(k), v))
    row('Class', ', '.join('%s %s%s' % (c['class'], c['level'], (' (' + c['subclass'] + ')') if c.get('subclass') else '') for c in d['classes']))
    row('Hit points', '<b>%s</b> / %s%s' % (d['hp']['current'], d['hp']['max'], (' +%s temp' % d['hp']['temp']) if d['hp'].get('temp') else ''))
    row('Armour class', '%s <small>%s</small>' % (d['ac']['value'], e(d['ac'].get('how', ''))))
    row('Abilities', ' · '.join('%s %s' % (k.upper(), v) for k, v in d['abilities'].items()))
    row('Saves', ' · '.join('%s %s' % (k.upper(), v) for k, v in d['saves'].items() if k != 'notes'))
    if sp.get('slots_max'):
        cells = ''.join('<div class="slot"><div class="lv">%s</div><div class="n">%s<small>/%s</small></div></div>' % (l, sp['slots_left'].get(l, 0), sp['slots_max'][l]) for l in sorted(sp['slots_max'], key=int))
        row('Spell slots left', '<div class="slots">%s</div>' % cells)
        row('Spell DC / attack', '%s / %s' % (sp.get('dc'), sp.get('attack')))
        row('Prepared now', e(', '.join(sp.get('prepared_now') or [])))
        if sp.get('cantrips'): row('Cantrips', e(', '.join(sp['cantrips'])))
        if sp.get('running_effects'): row('Running', e('; '.join('%s to %s' % (x['spell'], x.get('until')) for x in sp['running_effects'])))
    if d.get('resources'): row('Resources', e(' · '.join('%s %s/%s' % (r['name'], r.get('left'), r.get('max')) for r in d['resources'])))
    if d.get('attacks'): row('Attacks', e(' · '.join('%s %s, %s' % (a['name'], a.get('bonus'), a.get('damage')) for a in d['attacks'])))
    if d.get('attunement'): row('Attuned', e(', '.join(d['attunement'].get('items') or [])))
    if d.get('consumables_on_person'): row('Counted', e(' · '.join('%s %s %s' % (c['item'], c.get('count'), c.get('unit') or '') for c in d['consumables_on_person'])))
    if d.get('xp') is not None: row('Experience', '%s <small>%s</small>' % (format(d['xp'], ','), ('next at ' + format(d['xp_next'], ',')) if d.get('xp_next') else 'the top of the table'))  
    page = ('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s — stat card</title>'
            '<style>:root{--bg:#f6f1e7;--ink:#2b241c;--rule:#c9b99a;--accent:#7a2e1d}@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#1e1a15;--ink:#e8dfcf;--rule:#4a4034;--accent:#e0a070}}'
            'body{background:var(--bg);color:var(--ink);font:16px/1.45 Georgia,serif;margin:0;padding:16px;max-width:720px;margin:auto}h1{font-variant:small-caps;border-bottom:2px solid var(--accent);padding-bottom:6px}'
            'table{border-collapse:collapse;width:100%%}th,td{border-bottom:1px solid var(--rule);padding:8px 6px;text-align:left;vertical-align:top}th{width:32%%;font-weight:600;color:var(--accent)}'
            '.slots{display:flex;gap:6px;flex-wrap:wrap}.slot{border:1px solid var(--rule);border-radius:6px;padding:4px 8px;text-align:center;min-width:44px}.slot .lv{font-size:11px;opacity:.7}.slot .n{font-size:20px;font-weight:600}small{opacity:.7}</style></head>'
            '<body><h1>%s</h1><p><small>As of %s · rendered from the sheet data by <code>sheet.py card</code></small></p><table>%s</table></body></html>') % (e(d['name']), e(d['name']), e(d.get('as_of')), ''.join(rows))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, 'w', encoding='utf-8', newline='\n') as f: f.write(page)
    print('card written:', os.path.relpath(out, ROOT))


def lint():
    fails = []
    for s in all_slugs():
        try: d = load(s)
        except Exception as ex: fails.append('%s: bad JSON (%s)' % (s, ex)); continue
        if d['hp']['current'] > d['hp']['max']: fails.append('%s: hp current > max' % s)
        if d['hp']['current'] < 0: fails.append('%s: hp below 0' % s)
        sp = d.get('spellcasting') or {}
        for l, mx in (sp.get('slots_max') or {}).items():
            left = (sp.get('slots_left') or {}).get(l, 0)
            if left > mx or left < 0: fails.append('%s: slots level %s left %s of max %s' % (s, l, left, mx))
        for r in d.get('resources', []) or []:
            if r.get('max') is not None and r.get('left') is not None and (r['left'] > r['max'] or r['left'] < 0): fails.append('%s: resource %s %s/%s' % (s, r['name'], r['left'], r['max']))
        if d.get('attunement') and len(d['attunement'].get('items') or []) > (d['attunement'].get('max') or 3): fails.append('%s: over-attuned' % s)
        if d.get('xp') is not None:
            lvl = level_for(d['xp']) - int(d.get('xp_level_offset') or 0)  # a sheet may run its level track behind the XP table by a fixed offset (a house ruling)
            pend = d.get('level_up_pending')  # a level crossed by XP, taken at the next long rest (a table convention)
            if lvl != d['level_total'] and not (pend and str(pend).split()[0] == str(lvl)): fails.append('%s: xp %s is level %s by the table, sheet says %s' % (s, d['xp'], lvl, d['level_total']))
        md = MD_FILE.get(s)
        if md and os.path.exists(os.path.join(ROOT, md)):
            t = io.open(os.path.join(ROOT, md), encoding='utf-8').read()
            if START not in t: fails.append('%s: %s has no rendered numbers block - run `sheet.py render`' % (s, md))
            elif numbers_block(d) not in t: fails.append('%s: %s numbers block is STALE - run `sheet.py render`' % (s, md))
    print('[INFO] sheets: ' + ', '.join(all_slugs()))
    for f in fails: print('[FAIL] ' + f)
    print('sheet lint:', 'FAIL' if fails else 'PASS')
    return 1 if fails else 0


# ------------------------------------------------------------------ writes
def setpath(d, dotted, value):
    keys = dotted.split('.'); cur = d
    for k in keys[:-1]:
        cur = cur[int(k)] if isinstance(cur, list) else cur.setdefault(k, {})
    k = keys[-1]
    try: v = json.loads(value)
    except Exception: v = value
    if isinstance(cur, list): cur[int(k)] = v
    else: cur[k] = v


def delta(cur, arg):
    if arg.startswith('='): return int(arg[1:])
    return cur + int(arg)


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return 0
    cmd = a.pop(0)
    if cmd == 'lint': return lint()
    if cmd == 'resume': print(resume_block(classic='--classic' in a)); return 0
    if cmd == 'render': render(a[0] if a else 'all'); return 0
    who = a.pop(0) if a else None
    if cmd == 'show':
        d = load(who); print(json.dumps(d, indent=1, ensure_ascii=False)); return 0
    if cmd == 'card': card(who, a[0] if a else None); return 0
    if cmd == 'stamp':
        for s in (all_slugs() if who == 'all' else [slug(who)]):
            d = load(s); d['as_of'] = a[0]; save(s, d)
        return 0
    d = load(who)
    if cmd == 'hp':
        d['hp']['current'] = min(d['hp']['max'], delta(d['hp']['current'], a[0]))
        if '--temp' in a: d['hp']['temp'] = int(a[a.index('--temp') + 1])
        print('%s hp %s/%s' % (d['name'], d['hp']['current'], d['hp']['max']))
    elif cmd == 'slot':
        lv = a[0]; n = a[1] if len(a) > 1 else '-1'; sp = d['spellcasting']
        new = delta(sp['slots_left'].get(lv, 0), n)
        if new < 0: sys.exit('no level-%s slot left' % lv)
        sp['slots_left'][lv] = min(sp['slots_max'][lv], new)
        print('%s slots left %s' % (d['name'], fmt_slots(sp)))
    elif cmd == 'xp':
        before = level_for(d['xp']); d['xp'] = delta(d['xp'], a[0]); after = level_for(d['xp'])
        d['xp_next'] = XP_TABLE[after] if after < len(XP_TABLE) else None
        print('%s XP %s (next %s)' % (d['name'], format(d['xp'], ','), d['xp_next']))
        if after > before: print('*** %s CROSSED INTO LEVEL %d - the level-up is played and the sheet updated by hand (features, hp max, slots_max) ***' % (d['name'], after))
    elif cmd == 'use':
        name = a[0]; n = a[1] if len(a) > 1 else '-1'
        for r in d['resources']:
            if r['name'].lower().startswith(name.lower()):
                r['left'] = max(0, min(r['max'], delta(r['left'], n))); print('%s %s %s/%s' % (d['name'], r['name'], r['left'], r['max'])); break
        else:
            # fall back to the free castings (Magic Initiate and the like) - 'use <who> "Detect Magic"' spends one
            for f in (d.get('spellcasting') or {}).get('free_castings', []) or []:
                if f['spell'].lower().startswith(name.lower()):
                    f['left'] = max(0, min(1, delta(f.get('left', 1), n))); print('%s free casting %s %s/1' % (d['name'], f['spell'], f['left'])); break
            else: sys.exit('no resource or free casting %r' % name)
    elif cmd == 'rest':
        kind = a[0]; sp = d.get('spellcasting') or {}
        for r in d.get('resources', []):
            rc = (r.get('recharge') or '').lower()
            if (kind == 'long' or ('short' in rc)) and r.get('max') is not None: r['left'] = r['max']  # a resource with no max (an item's own pool) is not reset by a rest
        if kind == 'long':
            d['hp']['current'] = d['hp']['max']; d['hp']['temp'] = 0
            if sp.get('slots_max'): sp['slots_left'] = dict(sp['slots_max'])
            for f in sp.get('free_castings', []) or []: f['left'] = 1
            # 2024 rules - a Long Rest restores ALL spent Hit Point Dice (srd/rules-glossary.md, Long Rest);
            # the old half-recovery was the 2014 rule, and it threw a TypeError on a mixed pool such as '13d8 + 9d6'.
            if d['hp'].get('hit_dice_left') is not None:
                hd_all = d['hp'].get('hit_dice', '0')
                m = re.fullmatch(r'\s*(\d+)d\d+\s*', str(hd_all))
                d['hp']['hit_dice_left'] = int(m.group(1)) if (m and isinstance(d['hp']['hit_dice_left'], int)) else hd_all
        print('%s: %s rest applied' % (d['name'], kind))
    elif cmd == 'prepare':
        sp = d['spellcasting']; arg = ' '.join(a)
        if arg.upper() in (sp.get('loadouts') or {}):
            sp['prepared_now'] = list(sp['loadouts'][arg.upper()]); sp['prepared_list_name'] = arg.upper()
        else:
            sp['prepared_now'] = [x.strip() for x in arg.split(',') if x.strip()]; sp['prepared_list_name'] = 'set by hand'
        print('%s prepared (%d): %s' % (d['name'], len(sp['prepared_now']), ', '.join(sp['prepared_now'])))
    elif cmd == 'effect':
        sp = d['spellcasting']; sp.setdefault('running_effects', [])
        if a[0] == 'add':
            e = dict(spell=a[1]);
            if '--until' in a: e['until'] = a[a.index('--until') + 1]
            if '--note' in a: e['note'] = a[a.index('--note') + 1]
            sp['running_effects'].append(e)
        else:
            sp['running_effects'] = [x for x in sp['running_effects'] if x['spell'].lower() != a[1].lower()]
    elif cmd == 'set':
        setpath(d, a[0], ' '.join(a[1:]))
    else:
        print('unknown command', cmd); return 2
    save(who, d)
    return 0


if __name__ == '__main__':
    sys.exit(main() or 0)
# FILE-END · S0 · 2026-11-29

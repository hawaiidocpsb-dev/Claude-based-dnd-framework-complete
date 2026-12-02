#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""rotate_logs.py - keep the live NPC files thin: per-session log sections go to the _history twin.

    python3 _tools/rotate_logs.py            # dry run: report what would move, per file
    python3 _tools/rotate_logs.py --apply    # do it (byte-safe; verifies markers + 0 nulls after every write)
    python3 _tools/rotate_logs.py --only companion-a,companion-b
    python3 _tools/rotate_logs.py --dir locations [--apply]   # same for locations/ (location-<x>_history.md beside the file)
    python3 _tools/rotate_logs.py --all --calls --apply       # THE CLOSE STEP: every object folder, plus open_calls DONE rows older than two sessions

What it does to each live npc/npc-<slug>.md:
  1. every H2 section whose heading starts with a session stamp (S{N} ..., S{N} (close notes), S{N}.{M}-{K} ...)
     moves VERBATIM to npc/npc-<slug>_history.md, in session order, under a dated rotation banner;
  2. in a Stat block section that carries a rendered SHEET-NUMBERS block, the superseded hand-kept numbers history
     (dated bullets, stale ability lines, old 'Kit at the S{N} close' subsections) moves too; the rendered block, its
     note line and the class-feature subsections ('### ... features ...') stay;
  3. several [DM-RESERVE] blocks are merged into ONE '## DM Reserve' section, always last;
  4. known template sections are put back in template order; unknown headings travel with the known section they followed;
  5. 'Relationship with the Party (S10)' loses its stamp; FILE-START/FILE-END stamps are bumped on both files.
The history twin is never loaded at boot (CLAUDE.md §1). Nothing is deleted: git + the twin hold every word.
The stamp is this run's own (--stamp "S12 · 2026-01-31", else the session _RESUME.md names · today) - run it BEFORE the close rewrites _RESUME.md; a file is written only if its content changes; a Stat block's rulings list stays.
"""
import re, sys, os, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _stamp():
    """this run's stamp: --stamp "S12 · 2026-01-31", else S<the session _RESUME.md names> · today (never a fixed stamp)."""
    import datetime
    if '--stamp' in sys.argv: return sys.argv[sys.argv.index('--stamp')+1]
    m = re.search(r'## S(\d+) STARTS HERE', open(os.path.join(ROOT, '_RESUME.md'), 'rb').read().decode('utf-8'))
    return 'S%s · %s' % (m.group(1) if m else '?', datetime.date.today().isoformat())
STAMP = _stamp()
ORDERS = {
 'npc': ['Data', 'Location', 'Description', 'Personality and Voice', 'Voice', 'Relationship with the Party',
         'Background', 'Canon', 'Abilities', 'Items', 'Related Locations', 'Stat block', 'Notes',
         'Unknown to the Party', 'DM Reserve'],
 'locations': ['Data', 'Overview', 'Geography & Layout', 'Sites', 'Districts', 'People', 'Native Creatures',
         'Travel & Connections', 'History & Canon', 'Hooks & Points of Interest', 'Active Flags', 'Notes',
         'Unknown to the Party', 'DM Reserve'],
 'factions': ['Data', 'Overview', 'Leadership & Key Members', 'Goals & Agenda', 'Doctrine / Methods / Culture',
         'Resources & Reach', 'Relationship with the Party', 'Inter-Faction Relations', 'Active Quests', 'Canon',
         'Notes', 'Unknown to the Party', 'DM Reserve'],
 'creatures': ['Data', 'Description', 'Threat & Behavior', 'Stat block', 'Abilities', 'Habitat / Locations Found',
         'Known Specimens', 'Canon / Notes', 'Notes', 'DM Reserve'],
 'items': ['Data', 'Description', 'Origin', 'Properties', 'Significance', 'Status', 'Canon', 'Related NPCs',
         'Related Locations', 'Active Flags', 'Notes', 'Unknown to the Party', 'DM Reserve'],
}
ORDER = ORDERS['npc']
DIR = 'npc'
LOG_RE = re.compile(r'^S\d+')
RS, RE_ = '[DM-RESERVE-START]', '[DM-RESERVE-END]'
SN_START, SN_END = '<!-- SHEET-NUMBERS-START', '<!-- SHEET-NUMBERS-END -->'

def key_of(h):
    """template key for a heading, or None"""
    base = re.split(r'\s[—–-]\s|\s\(', h, 1)[0].strip().rstrip(':')
    base = re.sub(r'\s*\(S\d+\)\s*$', '', base)
    if base.lower() == 'relationship with the party': return 'Relationship with the Party' if 'Relationship with the Party' in ORDER else None
    if DIR == 'creatures' and base in ('Canon', 'Canon / Notes', 'Canon & Notes'): return 'Canon / Notes'
    if base in ('Geography', 'Layout', 'Geography and Layout'): return 'Geography & Layout'
    if base in ('History', 'Canon', 'History and Canon') and DIR == 'locations': return 'History & Canon'
    if base in ('Travel', 'Connections', 'Travel and Connections'): return 'Travel & Connections'
    if base in ('Hooks', 'Points of Interest'): return 'Hooks & Points of Interest'
    if base.startswith('Stat block'): return 'Stat block'
    if base == 'DM Reserve': return 'DM Reserve'
    return base if base in ORDER else None

def session_sort(h):
    m = re.match(r'S(\d+)(?:\.(\d+))?', h)
    return (int(m.group(1)), int(m.group(2) or 0))

def parse(text):
    lines = text.split('\n')
    idx = [i for i, l in enumerate(lines) if l.startswith('## ')]
    pre = lines[:idx[0]] if idx else lines
    secs = []
    for k, i in enumerate(idx):
        end = idx[k+1] if k+1 < len(idx) else len(lines)
        body = lines[i+1:end]
        secs.append([lines[i][3:].strip(), body])
    # strip FILE-END out of the last body
    tail = []
    if secs:
        b = secs[-1][1]
        while b and (b[-1].strip() == '' or b[-1].startswith('<!-- FILE-END')):
            tail.insert(0, b.pop())
    return pre, secs, tail

def trim(body):
    while body and body[0].strip() == '': body = body[1:]
    while body and body[-1].strip() == '': body = body[:-1]
    return body

def split_stat_block(body):
    """returns (keep, moved) for a Stat block body that has a rendered numbers block"""
    txt = '\n'.join(body)
    if SN_START not in txt: return body, []
    i_end = next(i for i, l in enumerate(body) if l.startswith(SN_END))
    keep = body[:i_end+1]
    rest = body[i_end+1:]
    # the note line right after the rendered block stays
    j = 0
    while j < len(rest) and rest[j].strip() == '': j += 1
    note_has_rulings = False
    if j < len(rest) and rest[j].startswith('*'):
        note_has_rulings = 'ruling' in rest[j].lower()
        keep += ['', rest[j]]; rest = rest[j+1:]
    # split rest into ### subsections; keep the feature subsections, move everything else
    moved, cur, cur_is_feat = [], [], False
    chunks = []
    head = []
    for l in rest:
        if l.startswith('### '):
            chunks.append(head); head = [l]
        else:
            head.append(l)
    chunks.append(head)
    for n_ch, ch in enumerate(chunks):
        if ch and ch[0].startswith('### ') and ('feature' in ch[0].lower() or 'ruling' in ch[0].lower()):
            keep += [''] + trim(ch)
        elif n_ch == 0 and note_has_rulings and trim(ch):
            keep += trim(ch)   # the rulings list its own note line announces stays in the Stat block
        else:
            moved += trim(ch) + ['']
    return keep, trim(moved)

def process(path, apply):
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8')
    pre, secs, tail = parse(text)
    moved = []           # (heading, body)
    reserve_bodies = []  # inner texts of every reserve block
    had_reserve_section = False
    out = []
    for h, body in secs:
        bt = '\n'.join(body)
        if bt.count(RS) != bt.count(RE_):
            return '%-40s SKIPPED - a [DM-RESERVE] block spans H2 headings; fix by hand' % os.path.relpath(path, ROOT)[-40:], []
    LIVING = {'npc': ['Relationship with the Party', 'Notes'], 'locations': ['Active Flags', 'Notes'],
              'factions': ['Relationship with the Party', 'Notes'], 'creatures': ['Canon / Notes', 'Notes'], 'items': ['Status', 'Notes']}[DIR]
    small_beats = []   # a dated section of one or two lines is a beat, not a diary: it goes back as a bullet in the living field
    for h, body in secs:
        if LOG_RE.match(h):
            b = trim(body)
            if len([l for l in b if l.strip()]) <= 2:
                txt = ' '.join(l.strip() for l in b if l.strip()); txt = re.sub(r'^- ', '', txt)
                small_beats.append('- **%s:** %s' % (h, txt) if not txt.startswith('**') else '- ' + txt)
                continue
            moved.append((h, b)); continue
        if key_of(h) == 'Stat block':
            keep, mv = split_stat_block(body)
            if mv: moved.append(('Stat block — superseded hand-kept numbers history (rotated ' + STAMP + ')', mv))
            body = keep
        # pull every reserve block out of this section's body
        txt = '\n'.join(body)
        if RS in txt:
            parts = re.split(re.escape(RS) + r'(.*?)' + re.escape(RE_), txt, flags=re.S)
            # parts: [before, inner, between, inner, after]
            inner = parts[1::2]; outer = parts[0::2]
            label = '' if key_of(h) == 'DM Reserve' else '**(from `## %s`)**\n' % h.split(' — ')[0]
            for x in inner:
                x = x.strip()
                if x and x != '*(to be populated)*': reserve_bodies.append((label + x).strip())
            remainder = '\n'.join(o for o in outer)
            remainder = re.sub(r'\n{3,}', '\n\n', remainder)
            # drop an orphaned '### DM Reserve' sub-heading / 'The DM reads' note left behind
            remainder = re.sub(r'\n### DM Reserve[^\n]*\n(\*The DM reads[^\n]*\n)?', '\n', remainder)
            remainder = re.sub(r'\*The DM reads; the players do not\.\*', '', remainder)
            body = remainder.split('\n')
        if key_of(h) == 'DM Reserve':
            had_reserve_section = True
            extra = trim([l for l in body if l.strip() and l.strip() != '*The DM reads; the players do not.*'])
            if extra: reserve_bodies.insert(0, '\n'.join(extra))  # prose that sat outside the markers
            continue  # rebuilt at the end
        if key_of(h) == 'Relationship with the Party':
            h = re.sub(r'\s*\(S\d+\)\s*$', '', h)
            if h.lower() == 'relationship with the party': h = 'Relationship with the Party'
        body = trim(body)
        out.append([h, body])
    if small_beats:
        target = next((k for k in LIVING if any(key_of(h) == k or h == k for h, _ in out)), None)
        if target is None:
            out.append(['Notes', []]); target = 'Notes'
        for s in out:
            if key_of(s[0]) == target or s[0] == target:
                s[1] = trim(s[1]) + small_beats; break
    # order: known sections by template index; unknown ones travel with the known section before them
    groups = []; cur = None
    for h, body in out:
        k = key_of(h)
        if k:
            cur = [ORDER.index(k), [(h, body)]]; groups.append(cur)
        elif cur is None:
            cur = [ORDER.index('Canon' if 'Canon' in ORDER else ('Canon / Notes' if 'Canon / Notes' in ORDER else 'History & Canon')), [(h, body)]]; groups.append(cur)
        else:
            cur[1].append((h, body))
    groups.sort(key=lambda g: g[0])  # stable
    ordered = [s for g in groups for s in g[1]]
    if reserve_bodies or had_reserve_section:
        rbody = ['*The DM reads; the players do not.*', '', RS] + ('\n\n'.join(reserve_bodies) if reserve_bodies else '*(to be populated)*').split('\n') + [RE_]
        ordered.append(('DM Reserve', rbody))
    # rebuild
    new_pre = [re.sub(r'<!-- FILE-START ·.*?-->', '<!-- FILE-START · %s -->' % STAMP, l) if l.startswith('<!-- FILE-START') else l for l in pre]
    new = '\n'.join(trim(new_pre)) + '\n\n'
    for h, body in ordered:
        new += '## ' + h + '\n' + '\n'.join(body) + '\n\n'
    new += '<!-- FILE-END · %s -->\n' % STAMP
    # history
    hist_path = path[:-3] + '_history.md'
    hist_new = None
    if moved:
        moved.sort(key=lambda m: session_sort(m[0]) if LOG_RE.match(m[0]) else (0, 0))
        block = '\n## Rotated from the live file at the %s\n*Verbatim, in session order. Never loaded at boot.*\n\n' % STAMP
        for h, body in moved:
            block += '## ' + h + '\n' + '\n'.join(body) + '\n\n'
        if os.path.exists(hist_path):
            ht = open(hist_path, 'rb').read().decode('utf-8')
            i = ht.rfind('<!-- FILE-END')
            assert i > 0, hist_path
            head = re.sub(r'<!-- FILE-START ·.*?-->', '<!-- FILE-START · %s -->' % STAMP, ht[:i].rstrip('\n'), count=1)
            hist_new = head + '\n' + block + '<!-- FILE-END · %s -->\n' % STAMP
        else:
            slug = os.path.basename(path)[:-3]
            rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
            hist_new = ('<!-- FILE-START · %s -->\n\n# %s_history — rotated per-session logs (never loaded at boot)\n'
                        '*Rotated verbatim from `%s` by `_tools/rotate_logs.py`. The live file keeps the current state; this keeps the beats.*\n'
                        % (STAMP, slug, rel)) + block + '<!-- FILE-END · %s -->\n' % STAMP
    def _sig(s): return [l.strip() for l in s.split('\n') if l.strip() and not l.startswith('<!-- FILE-')]
    changed = (_sig(new) != _sig(text))   # was new != text, which re-stamped every file
    report = '%-40s %6d -> %6d  moved=%d  reserve-blocks=%d%s' % (os.path.relpath(path, ROOT)[-40:], len(raw), len(new.encode('utf-8')),
             len(moved), len(reserve_bodies), '' if changed else '  (unchanged)')
    # sanity: nothing lost — every non-blank line of the old file is in new or hist
    old_lines = set(l.strip() for l in text.split('\n') if l.strip() and not l.startswith('<!-- FILE') and not l.startswith('### DM Reserve') and l.strip() != '*The DM reads; the players do not.*')
    pool = set(l.strip() for l in (new + (hist_new or '')).split('\n'))
    pool_flat = ' '.join(pool)
    lost = [l for l in old_lines if l not in pool and not l.startswith('**(from') and not re.match(r'## Relationship with the [Pp]arty', l)
            and not (re.sub(r'^- ', '', l) in pool_flat) and not LOG_RE.match(l[3:] if l.startswith('## ') else '')]
    if lost:
        report += '\n      !! LOST %d lines, e.g. %r' % (len(lost), lost[0][:100])
    assert new.count(RS) <= 1 and new.count(RE_) <= 1, path
    if apply and changed:
        assert not lost, (path, lost[:5])
        for p, t in ((path, new), (hist_path, hist_new)):
            if t is None: continue
            b = t.encode('utf-8'); assert b.count(b'\x00') == 0
            with open(p, 'wb') as f: f.write(b)
            chk = open(p, 'rb').read().decode('utf-8').split('\n')
            assert chk[0].startswith('<!-- FILE-START') and [l for l in chk if l.strip()][-1].startswith('<!-- FILE-END'), p
    return report, moved

def current_session():
    m = re.search(r'## S(\d+) STARTS HERE', open(os.path.join(ROOT, '_RESUME.md'), 'rb').read().decode('utf-8'))
    return int(m.group(1)) if m else None

def rotate_calls(apply):
    """state/open_calls.md: DONE rows resolved before the two most recent sessions -> state/open_calls_history.md (rule 6)."""
    n = current_session()
    if not n: print('open_calls: no session number in _RESUME.md'); return
    keep_re = re.compile(r'S(%d|%d)\b|S(%d|%d)\.' % (n, n-1, n, n-1))
    p = os.path.join(ROOT, 'state', 'open_calls.md'); hp = os.path.join(ROOT, 'state', 'open_calls_history.md')
    t = open(p, 'rb').read().decode('utf-8')
    head, done = t.split('## DONE', 1); i = done.rfind('<!-- FILE-END'); body, tail = done[:i], done[i:]
    rows = [l for l in body.split('\n') if l.startswith('| C-')]
    import datetime
    today = datetime.date.today()
    def recent(cell):
        if keep_re.search(cell): return True
        for d in re.findall(r'20\d\d-\d\d-\d\d', cell):   # a prep-day stamp inside the last three days counts as this session's
            try:
                if (today - datetime.date.fromisoformat(d)).days <= 3: return True
            except ValueError: pass
        return False
    old = [l for l in rows if not recent(l.rsplit('|', 2)[-2])]
    print('open_calls: %d DONE rows, %d older than S%d -> history' % (len(rows), len(old), n-1))
    if not apply or not old: return
    for l in old: body = body.replace(l + '\n', '', 1)
    new = head + '## DONE' + body + tail
    ht = open(hp, 'rb').read().decode('utf-8'); j = ht.rfind('<!-- FILE-END')
    ht2 = ht[:j].rstrip('\n') + '\n\n## Rotated at the S%d close\n| id | logged | the call | owner | resolved by |\n|---|---|---|---|---|\n' % n + '\n'.join(old) + '\n\n' + ht[j:]
    for q, x in ((p, new), (hp, ht2)):
        assert x.startswith('<!-- FILE-START') and '\x00' not in x and x.rstrip().endswith('-->')
        with open(q, 'wb') as f: f.write(x.encode('utf-8'))

def main():
    global DIR, ORDER
    apply = '--apply' in sys.argv
    if '--calls' in sys.argv: rotate_calls(apply)
    if '--all' in sys.argv:
        for d in ('npc', 'locations', 'factions', 'creatures', 'items'):
            sys.argv += ['--dir', d]; main_dir(apply); sys.argv = sys.argv[:-2]
        return
    if '--dir' in sys.argv or '--only' in sys.argv or not ('--calls' in sys.argv): main_dir(apply)

def main_dir(apply):
    global DIR, ORDER
    only = None
    if '--only' in sys.argv: only = sys.argv[sys.argv.index('--only')+1].split(',')
    if '--dir' in sys.argv: DIR = sys.argv[sys.argv.index('--dir')+1]
    ORDER = ORDERS[DIR]
    prefix = {'npc': 'npc-', 'locations': 'location-', 'factions': 'faction-', 'creatures': 'creature-', 'items': 'item-'}[DIR]
    files = sorted(glob.glob(os.path.join(ROOT, DIR, '**', prefix + '*.md'), recursive=True))
    for f in files:
        if f.endswith('_history.md') or os.path.basename(f).startswith('_'): continue
        slug = os.path.basename(f).split('-', 1)[1][:-3]
        if only and slug not in only: continue
        rep, moved = process(f, apply)
        print(rep)
        if '--verbose' in sys.argv:
            for h, b in moved: print('      ->', h[:90], '(%d lines)' % len(b))

if __name__ == '__main__':
    main()
# FILE-END · S0 · 2026-11-29

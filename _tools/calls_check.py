#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""calls_check.py - the open-calls gate.

WHY: the player once ordered some captured books taken to a workroom for copying.
The order lived only as prose inside a list of treasure, and the copying scene
that followed never opened the books. state/open_calls.md is the
list of every order, owed act and unanswered question until it is stamped DONE.

GATES (exit 1 on any):
  1. state/open_calls.md exists with '## OPEN' and '## DONE' sections.
  2. Every OPEN row has an id, a 'logged' value, an owner of Player or DM, and a
     non-empty 'resolved by'.
  3. Every DONE row carries a DONE stamp (a session reference) in its last column.
  4. No id appears twice (across the ledger AND state/standing_orders.md).
  5. Every OPEN row carries a 'touched' session
     (sixth column) and THE AGE GATE: a row untouched for AGE sessions or more
     (the current session = the newest sessions/s{N}_brief.md + 1) FAILS - it must be
     acted on, settled in the background, or put to the player one at a time,
     and its touched stamp updated. `--boot` reports aged rows without failing.
  6. state/standing_orders.md exists; every line there carries a call id.
REPORTS: every OPEN call, grouped by owner - the close brief carries the Player
ones; the DM ones are acted on or carried with a reason.

Usage:  python3 _tools/calls_check.py [--boot]
"""
import io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'state', 'open_calls.md')
SO = os.path.join(ROOT, 'state', 'standing_orders.md')
AGE = 5
PLAYER = 'Player'   # the owner label for the player's own decisions; rename here if your table prefers a name

def current_session():
    n = [int(m.group(1)) for f in os.listdir(os.path.join(ROOT, 'sessions')) for m in [re.match(r's(\d+)_brief\.md$', f)] if m]
    return (max(n) + 1) if n else 0

def rows(section):
    out = []
    for ln in section.split('\n'):
        if ln.startswith('| ') and not ln.startswith('| id ') and not ln.startswith('|---'):
            cells = [c.strip() for c in ln.strip().strip('|').split('|')]
            out.append(cells)
    return out

def main():
    if not os.path.exists(P):
        print('[FAIL] state/open_calls.md is missing'); sys.exit(1)
    s = io.open(P, encoding='utf-8').read()
    if '## OPEN' not in s or '## DONE' not in s:
        print('[FAIL] state/open_calls.md needs "## OPEN" and "## DONE" sections'); sys.exit(1)
    open_sec = s.split('## OPEN', 1)[1].split('## DONE', 1)[0]
    done_sec = s.split('## DONE', 1)[1]
    fails, ids, aged = [], [], []
    cur = current_session()
    op = rows(open_sec); dn = rows(done_sec)
    if not os.path.exists(SO): fails.append('state/standing_orders.md is missing')
    else:
        for ln in io.open(SO, encoding='utf-8').read().split('\n'):
            if ln.startswith('- **'):
                m = re.match(r'- \*\*(C-[A-Z0-9]+-\d+) ', ln)
                if not m: fails.append('standing order without an id: %s' % ln[:70])
                else: ids.append(m.group(1))
    for c in op:
        if len(c) < 5: fails.append('OPEN row malformed: %s' % ' | '.join(c)[:80]); continue
        cid, logged, call, owner, res = c[0], c[1], c[2], c[3], c[4]
        ids.append(cid)
        if not re.match(r'^C-[A-Z0-9]+-\d+$', cid): fails.append('bad id "%s"' % cid)
        if not logged: fails.append('%s has no "logged" value' % cid)
        if re.sub(r'\*', '', owner).strip() not in (PLAYER, 'DM'): fails.append('%s owner must be Player or DM, is "%s"' % (cid, owner))
        if not res: fails.append('%s has no "resolved by"' % cid)
        m = re.search(r'S(\d+)', c[5]) if len(c) >= 6 else None
        if not m: fails.append('%s has no "touched" session (sixth column)' % cid)
        elif cur and cur - int(m.group(1)) >= AGE: aged.append((cid, c[5]))
    for c in dn:
        if len(c) < 4: fails.append('DONE row malformed: %s' % ' | '.join(c)[:80]); continue
        ids.append(c[0])
        if not re.search(r'S\d+|20\d\d-\d\d-\d\d', c[-1]): fails.append('%s is DONE without a session stamp' % c[0])
    dup = sorted(set(i for i in ids if ids.count(i) > 1))
    if dup: fails.append('duplicate id(s): %s' % ', '.join(dup))

    for who in (PLAYER, 'DM'):
        mine = [c for c in op if len(c) >= 5 and re.sub(r'\*', '', c[3]).strip() == who]
        print('[INFO] OPEN, owner %s: %d' % (who, len(mine)))
        for c in mine:
            print('         %s  %s' % (c[0], re.sub(r'\*\*|\*', '', c[2])[:95]))
    print('[INFO] DONE: %d' % len(dn))
    if aged:
        print('[AGED] %d row(s) untouched for %d+ sessions (current S%d) - act, settle in the background, or put to the player one at a time:' % (len(aged), AGE, cur))
        for cid, tch in aged: print('         %s  touched %s' % (cid, tch))
        if '--boot' not in sys.argv: fails.append('%d aged row(s)' % len(aged))
    if fails:
        for f in fails: print('[FAIL] ' + f)
        print('calls_check: FAIL'); sys.exit(1)
    print('calls_check: PASS'); sys.exit(0)

if __name__ == '__main__':
    main()
# FILE-END · S0 · 2026-11-29

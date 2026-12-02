#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""close_sweep.py - bundles the session-close step-13 consolidated sweep.

Usage: python3 _tools/close_sweep.py --session 6 --git [--manifest] [--backup]

Runs, in order:
  0. FIREWALL CHECK (firewall_check.py) - repo-scope sentinel-17 scan: sealed
     terms outside reserve blocks, unbalanced [DM-RESERVE] markers, staged
     objects in player-facing indexes. Also enforced as a git pre-commit hook.
  1. SENTINEL GREPS on the close artifacts (deferral phrases; reserve-tag leaks).
     Scope: the s{N} brief, _RESUME.md, state/scene.md, state/standing_flags.md
     whole; sessions/_index.md ONLY its **Current:** line; DM_GUIDE.md is
     DM-only and exempt from the leak grep.
  2. MARKER + NULL SWEEP across **/*.md + **/*.py (exempt: binaries, _archive/,
     _backups/, _archive/last_turns/archive/, frontmatter SKILL.md files).
  3. --git:      stage + commit the close through _tools/git_safe.py (only if
     1-2 were clean). THE PRIMARY SNAPSHOT - git is the backup and the
     truncation tripwire. Message: --message "..." or an auto "S{N} close".
     ALWAYS via git_safe.py: the device bridge cannot unlink, so bare git
     strands its .lock files and the NEXT git command fails.
  4. --manifest: manifest_check.py write     (every-5th audit close only)
  5. --bundle:  git bundle --all -> _backups/campaign_S{N}.bundle. A SINGLE
     file carrying the entire repository and every commit, ~3 MB against the
     33 MB the old zip cost, restorable with 'git clone <file>'. Copy it off
     the machine and you have a real backup; leaving a zip beside the repo on
     the same disk never was one. (--backup still runs the legacy zip.)
Exits nonzero on any finding. Spec-of-record: canon/session-close.md step 13.
"""
import os, re, sys, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFER = ['admin pass', 'next admin pass', 'deferred to next admin', 'next craft-pass', 'future craft-pass']
LEAK = ['[DM-RESERVE', 'RELEASED-S', '## ADDENDUM SESSION']
# srd/ is third-party CC-BY reference (SRD 5.2.1), not campaign source: no
# Data blocks, no FILE markers, never edited by hand. filestodelete/ is the
# agent's write-only bin (the device bridge cannot unlink).
EXEMPT_DIRS = {'_archive', '_backups', 'archive', 'srd', 'filestodelete'}

def read(p):
    with open(p, encoding='utf-8') as f: return f.read()

def grep_artifacts(n):
    finds = []
    arts = [f'sessions/s{n}_brief.md', '_RESUME.md', 'state/scene.md', 'state/standing_flags.md']
    for a in arts:
        p = os.path.join(ROOT, a)
        if not os.path.exists(p): finds.append((a, 'MISSING ARTIFACT')); continue
        t = read(p); low = t.lower()
        for pat in DEFER:
            if pat in low: finds.append((a, f'sentinel-15 deferral: {pat!r}'))
        for pat in LEAK:
            if pat in t: finds.append((a, f'sentinel-13 leak-string: {pat!r}'))
    idx = os.path.join(ROOT, 'sessions/_index.md')
    if os.path.exists(idx):
        t = read(idx)
        i = t.find('**Current:**')
        cur = t[i:t.find('\n', i)] if i >= 0 else ''
        for pat in DEFER + LEAK:
            if pat.lower() in cur.lower(): finds.append(('sessions/_index.md **Current:**', pat))
    return finds

def marker_sweep():
    bad = []; n = 0
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in EXEMPT_DIRS]
        for fn in fns:
            if not (fn.endswith('.md') or fn.endswith('.py')) or fn == 'SKILL.md': continue
            p = os.path.join(dp, fn); raw = open(p, 'rb').read(); n += 1
            if raw.count(b'\x00'): bad.append((p, 'null bytes')); continue
            try: t = raw.decode('utf-8')
            except UnicodeDecodeError: bad.append((p, 'decode')); continue
            ls = [l for l in t.split('\n') if l.strip()]
            if not ls: bad.append((p, 'empty')); continue
            if fn.endswith('.py'):
                oks = 'FILE-START' in ls[0] or (len(ls) > 1 and 'FILE-START' in ls[1])
                oke = 'FILE-END' in ls[-1]
            else:
                oks = 'FILE-START' in ls[0] and ls[0].rstrip().endswith('-->')
                oke = 'FILE-END' in ls[-1] and ls[-1].rstrip().endswith('-->')
            if not oks: bad.append((p, 'FILE-START missing/cut'))
            if not oke: bad.append((p, 'FILE-END missing/cut'))
    return n, bad

def main():
    args = sys.argv[1:]
    n = None
    if '--session' in args: n = args[args.index('--session') + 1]
    if not n:
        print('usage: close_sweep.py --session {N} --git [--message "..."] [--bundle] [--manifest]'); sys.exit(2)
    fails = 0

    fw = subprocess.run([sys.executable, os.path.join(ROOT, '_tools', 'firewall_check.py'), '--quiet'],
                        capture_output=True, text=True, cwd=ROOT)
    print(f"[{'PASS' if fw.returncode == 0 else 'FAIL'}] firewall (repo-scope sentinel-17)")
    if fw.returncode != 0:
        for ln in (fw.stdout or '').strip().splitlines():
            print('  ', ln)
        fails += 1

    finds = grep_artifacts(n)
    print(f"[{'PASS' if not finds else 'FAIL'}] sentinel greps (close artifacts)")
    for a, d in finds: print('   -', a, '->', d)
    fails += len(finds)

    count, bad = marker_sweep()
    print(f"[{'PASS' if not bad else 'FAIL'}] marker + null sweep ({count} files)")
    for p, d in bad: print('   -', p, '->', d)
    fails += len(bad)

    # size gate: the live ledger and the sheets are boot files; a diary grows them past use.
    # The rotation rule is in state/char.md's header and session-close.md step 6.
    SIZE_CAPS = {'state/char.md': 80_000, 'state/scene.md': 20_000,
                 'state/standing_flags.md': 30_000, '_RESUME.md': 16_000}
    # every player-character sheet and every DM-run companion sheet is a boot file too
    import glob as _g
    for _p in _g.glob(os.path.join(ROOT, 'pc', 'pc-*.md')):
        if not _p.endswith('_history.md'): SIZE_CAPS[os.path.relpath(_p, ROOT).replace(os.sep, '/')] = 70_000
    for _p in _g.glob(os.path.join(ROOT, 'state', 'sheets', 'sheet-*.json')):
        _s = os.path.basename(_p)[6:-5]
        if os.path.exists(os.path.join(ROOT, 'npc', 'npc-%s.md' % _s)): SIZE_CAPS['npc/npc-%s.md' % _s] = 60_000
    over = [(f, os.path.getsize(os.path.join(ROOT, f))) for f in SIZE_CAPS
            if os.path.exists(os.path.join(ROOT, f)) and os.path.getsize(os.path.join(ROOT, f)) > SIZE_CAPS[f]]
    print(f"[{'PASS' if not over else 'FAIL'}] boot-file size gate ({len(SIZE_CAPS)} files)")
    for f, sz in over: print(f'   - {f}: {sz:,} bytes > {SIZE_CAPS[f]:,} - rotate the session log to its _history file (step 6)')
    fails += len(over)

    if fails:
        print(f'close_sweep: FAIL ({fails} findings) - repair, then re-run. Commit/manifest/backup NOT taken.')
        sys.exit(1)

    if '--git' in args:
        msg = args[args.index('--message') + 1] if '--message' in args else f'S{n} close'
        gs = os.path.join(ROOT, '_tools', 'git_safe.py')
        a = subprocess.run([sys.executable, gs, 'add', '-A'], capture_output=True, text=True, cwd=ROOT)
        c = subprocess.run([sys.executable, gs, 'commit', '-m', msg], capture_output=True, text=True, cwd=ROOT)
        out = (c.stdout or '') + (c.stderr or '')
        if c.returncode == 0:
            h = subprocess.run([sys.executable, gs, 'log', '--oneline', '-1'], capture_output=True, text=True, cwd=ROOT)
            print('[OK] git commit ->', (h.stdout or '').strip().splitlines()[-1])
        elif 'nothing to commit' in out:
            print('[NOTE] git: nothing to commit - working tree already clean')
        else:
            print('[FAIL] git commit:', out.strip().splitlines()[-1] if out.strip() else '(no output)')
            sys.exit(1)

    if '--manifest' in args:
        r = subprocess.run([sys.executable, os.path.join(ROOT, '_tools', 'manifest_check.py'), 'write'],
                           capture_output=True, text=True, cwd=ROOT)
        print('[OK]', (r.stdout or r.stderr).strip().splitlines()[-1])
    if '--bundle' in args:
        # BUILD OUTSIDE THE REPO, THEN COPY IN. 'git bundle create <out>' writes
        # <out>.lock beside the output and deletes it on success. Inside the
        # device mount the delete is denied, so the first bundle strands a lock
        # that blocks every later one - and it sits in _backups/, not .git/,
        # where no lock-sweep was looking. Building in a temp dir and copying
        # the finished file in sidesteps the whole class of problem.
        import shutil, tempfile
        dest = os.path.join(ROOT, '_backups', 'campaign_S%s.bundle' % n)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        tmp = os.path.join(tempfile.gettempdir(), 'campaign_S%s.bundle' % n)
        if os.path.exists(tmp):
            os.remove(tmp)
        r = subprocess.run(['git', '-C', ROOT, 'bundle', 'create', tmp, '--all'],
                           capture_output=True, text=True, cwd=ROOT)
        if r.returncode == 0 and os.path.exists(tmp):
            shutil.copyfile(tmp, dest)
            os.remove(tmp)
        if r.returncode == 0 and os.path.exists(dest):
            print('[OK] git bundle -> _backups/campaign_S%s.bundle (%.1f MB, full history)'
                  % (n, os.path.getsize(dest) / 1e6))
            print('     restore anywhere with: git clone campaign_S%s.bundle my-campaign' % n)
        else:
            print('[FAIL] git bundle:', ((r.stderr or r.stdout).strip().splitlines() or ['(no output)'])[-1])

    if '--backup' in args:
        print('[NOTE] --backup runs the legacy zip; --bundle is its replacement.')
        r = subprocess.run([sys.executable, os.path.join(ROOT, '_tools', 'backup_campaign.py'), '--keep', '5'],
                           capture_output=True, text=True, cwd=ROOT)
        for ln in (r.stdout or '').strip().splitlines():
            if 'backup written' in ln or 'could not prune' in ln: print('[OK]' if 'written' in ln else '[NOTE]', ln.strip())
    print('close_sweep: PASS - close-state verified clean.')

if __name__ == '__main__':
    main()
# FILE-END · S0 · 2026-11-29

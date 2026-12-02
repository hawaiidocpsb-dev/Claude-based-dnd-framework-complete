#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""git_safe.py — run git in the campaign folder from an agent session.

WHY THIS EXISTS
    Some agent device bridges (a desktop app's remote folder mount, for one) mount the folder read-write but WITHOUT unlink
    permission: an agent can create and rename files here, never delete them.
    Git relies on deleting its own lock files (.git/index.lock, .git/HEAD.lock)
    and temporary objects after every operation. The first git command in a
    session therefore succeeds and leaves its locks behind; the SECOND one dies
    with "Unable to create '.git/HEAD.lock': File exists."

    This wrapper sweeps stale *.lock files into .git/_stale/ (a rename, which IS
    permitted) and then runs git normally. Stray .git/objects/tmp_obj_* files are
    left alone: they are harmless garbage and never block an operation.

    A person running git directly on their own machine does not need this — deletion works fine there.
    This is only for agent-driven commits.

USAGE
    python3 _tools/git_safe.py status --short
    python3 _tools/git_safe.py add -A
    python3 _tools/git_safe.py commit -m "S12 close"
    python3 _tools/git_safe.py --sweep-only
    python3 _tools/git_safe.py --restore canon/lexicon.md [more paths...]

WHY --restore EXISTS
    'git checkout -- <file>' and 'git restore <file>' both fail SILENTLY here:
    git replaces a file by unlinking it first, and unlink is denied. The command
    reports success and leaves the damaged file in place, which is worse than an
    error. --restore reads the blob with 'git show HEAD:<path>' and OVERWRITES
    the file in place, which is permitted. Use it for any rollback.
"""
import os, sys, glob, shutil, subprocess, itertools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GITDIR = os.path.join(ROOT, '.git')

def sweep():
    """Rename stale locks / temp objects out of git's way. Returns count moved."""
    if not os.path.isdir(GITDIR):
        return 0
    # Only *.lock files actually block git. Stray .git/objects/tmp_obj_* are
    # harmless garbage, and walking .git/objects is O(loose objects) — slow over
    # the device mount. So: check the handful of places locks are created, and
    # never walk the object store.
    stale = glob.glob(os.path.join(GITDIR, '*.lock'))
    for sub in ('refs', 'logs', 'worktrees', 'modules'):
        stale += glob.glob(os.path.join(GITDIR, sub, '**', '*.lock'), recursive=True)
    # Not every git lock lives inside .git. 'git bundle create <out>' writes
    # <out>.lock NEXT TO THE OUTPUT FILE, so a bundle that dies mid-write leaves
    # a lock in _backups/ that blocks every later bundle. Found the hard way at
    # a close, when the first narrowed sweeper missed exactly this.
    stale += glob.glob(os.path.join(ROOT, '*.lock'))
    stale += glob.glob(os.path.join(ROOT, '_backups', '*.lock'))
    if not stale:
        return 0
    bucket = os.path.join(GITDIR, '_stale')
    os.makedirs(bucket, exist_ok=True)
    moved = 0
    for p in stale:
        if os.path.sep + '_stale' + os.path.sep in p:
            continue
        base = os.path.basename(p)
        for n in itertools.count():
            dst = os.path.join(bucket, base if n == 0 else '%s.%d' % (base, n))
            if not os.path.exists(dst):
                break
        try:
            shutil.move(p, dst)
            moved += 1
        except OSError:
            pass
    return moved

def main():
    args = sys.argv[1:]
    moved = sweep()
    if args and args[0] == '--restore':
        paths = args[1:]
        if not paths:
            print('usage: git_safe.py --restore <path> [path...]'); return 2
        rc = 0
        for rel in paths:
            r = subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:' + rel],
                               capture_output=True)
            if r.returncode != 0:
                print('restore FAILED (not in HEAD?):', rel); rc = 1; continue
            with open(os.path.join(ROOT, rel), 'wb') as f:
                f.write(r.stdout)
            print('restored from HEAD:', rel)
        return rc
    if args and args[0] == '--sweep-only':
        print('swept %d stale git lock/temp file(s) into .git/_stale/' % moved)
        return 0
    if moved:
        print('[git_safe] swept %d stale lock/temp file(s)' % moved, file=sys.stderr)
    if not args:
        print(__doc__)
        return 2
    return subprocess.call(['git', '-C', ROOT] + args)

if __name__ == '__main__':
    sys.exit(main())
# FILE-END · S0 · 2026-11-29

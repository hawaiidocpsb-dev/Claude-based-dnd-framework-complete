#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""close_checks.py - bundles the session-close step-10 verification runs.

Runs, in order: graph_extract.py -> check_consistency.py -> inventory_check.py
-> calls_check.py -> quest_audit.py -> rotation_audit.py (optionally pull_due.py
with --with-pull for the DM-forward-moves pass). Pass --session N so the inventory
gate can require this close's stamp.

GATES: graph_extract, check_consistency, inventory_check, calls_check.
(inventory_check and calls_check were added after four items and one of the
player's orders were lost across several sessions, because nothing at close could
see items without files or orders written as prose.) Prints a condensed PASS/FAIL summary; exits nonzero if
anything needs fixing. Spec-of-record: canon/session-close.md step 10.
"""
import subprocess, sys, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run(script, *args):
    r = subprocess.run([sys.executable, os.path.join(ROOT, '_tools', script), *args],
                       capture_output=True, text=True, cwd=ROOT)
    return r.returncode, (r.stdout or '') + (r.stderr or '')

def main():
    with_pull = '--with-pull' in sys.argv
    fails = []

    code, out = run('graph_extract.py')
    m = re.search(r'unresolved targets[^:]*:\s*(\d+)', out)
    unres = int(m.group(1)) if m else -1
    ok = (code == 0) and (unres == 0)
    print(f"[{'PASS' if ok else 'FAIL'}] graph_extract  (unresolved targets: {unres})")
    if not ok: fails.append('graph_extract'); print(out[-1500:])

    code, out = run('check_consistency.py')
    m = re.search(r'SUMMARY:\s*(\d+)\s*errors,\s*(\d+)\s*warnings', out)
    errs = int(m.group(1)) if m else -1
    ok = errs == 0
    print(f"[{'PASS' if ok else 'FAIL'}] check_consistency  (errors: {errs})")
    if not ok: fails.append('check_consistency'); print(out[-2000:])

    sess_args = []
    if '--session' in sys.argv:
        try: sess_args = ['--session', sys.argv[sys.argv.index('--session') + 1]]
        except IndexError: pass
    if not sess_args:
        print("[WARN] no --session N given - the inventory stamp is not being held to this close")

    code, out = run('inventory_check.py', *sess_args)
    ok = code == 0
    print(f"[{'PASS' if ok else 'FAIL'}] inventory_check  (every item file mapped; stamp current; [VERIFY] rows listed)")
    for l in out.strip().split(chr(10)):
        if l.startswith('[INFO]') or l.startswith('         '): print('    ' + l.strip())
    if not ok: fails.append('inventory_check'); print(out[-1500:])

    code, out = run('sheet.py', 'lint')
    ok = code == 0
    print(f"[{'PASS' if ok else 'FAIL'}] sheet_lint  (state/sheets/ JSON consistent; the rendered numbers blocks current)")
    if not ok: fails.append('sheet_lint'); print(out[-1500:])

    code, out = run('calls_check.py')
    ok = code == 0
    print(f"[{'PASS' if ok else 'FAIL'}] calls_check  (every open order and owed act has an owner and a resolver)")
    for l in out.strip().split(chr(10)):
        if l.startswith('[INFO]') or l.startswith('         '): print('    ' + l.strip())
    if not ok: fails.append('calls_check'); print(out[-1500:])

    code, out = run('quest_audit.py')
    stale = re.search(r'STALE \(>= 5 since\)\s*:\s*(\d+)', out)
    never = re.search(r'never-fired\s*:\s*(\d+)', out)
    print(f"[INFO] quest_audit  (stale: {stale.group(1) if stale else '?'} | never-fired: {never.group(1) if never else '?'}) - judgment call, not a gate; review the lists:")
    tail = out[out.find('-- SUMMARY'):] if '-- SUMMARY' in out else out[-800:]
    print(tail.strip())

    code, out = run('rotation_audit.py')
    rot = re.search(r'SUMMARY:\s*(\d+)\s*over-budget', out)
    print(f"[INFO] rotation_audit  (over-budget: {rot.group(1) if rot else '?'}) - housekeeping, not a gate; roll older logs to <file>_history.md:")
    rtail = out[out.find('-- OVER BUDGET'):out.find(chr(10)+'SUMMARY:')] if '-- OVER BUDGET' in out else ''
    if rtail.strip(): print(rtail.strip())

    if with_pull:
        code, out = run('pull_due.py')
        print('\n[INFO] pull_due (the OUTBOX - DM-only; fold into DM-forward-moves):')
        print(out.strip()[-1800:])

    print()
    if fails:
        print('close_checks: FAIL ->', ', '.join(fails), '- fix and re-run until clean.')
        sys.exit(1)
    print('close_checks: PASS (graph fresh; consistency clean; inventory stamped; every open call owned; quest_audit reviewed).')

if __name__ == '__main__':
    main()
# FILE-END · S0 · 2026-11-29

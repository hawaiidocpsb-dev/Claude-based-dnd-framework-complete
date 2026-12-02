#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""stat_blocks.py - write or verify a module's STAT_BLOCKS.md straight from the SRD (_workshop/SPEC.md ## 3, Creatures).

    python3 _workshop/tools/stat_blocks.py write <slug> --stamp "S12 · 2026-01-31" \
        "The guard beast (area 1) - not reskinned=Gorgon" "The vault warden (area 9) - name only=Guardian Naga" ...
    python3 _workshop/tools/stat_blocks.py verify <slug>

write  - each argument is  <in-module label>=<printed SRD name>; the block is the verbatim output of
         python3 _tools/srd.py --kind monster "<name>". Refuses to overwrite unless --force.
verify - every '— printed name *<Name>*.' entry in the file must contain a fresh srd.py block word for word.
Exit 0 on success, 1 on any failure.
"""
import argparse, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

def srd_block(name):
    # beasts live in srd/animals.md under kind 'animal' - try monster, then animal
    for kind in ('monster', 'animal'):
        r = subprocess.run([sys.executable, os.path.join(ROOT, '_tools', 'srd.py'), '--kind', kind, name],
                           capture_output=True, text=True, encoding='utf-8', cwd=ROOT)
        out = r.stdout.rstrip('\n')
        if out.startswith('=== %s  [%s' % (name, kind)):
            srd_block.last_file = 'srd/animals.md' if kind == 'animal' else 'srd/monsters-A-Z.md'
            return out
    sys.exit('srd.py did not return the creature %r exactly (got: %r)' % (name, out[:80]))

def write(a):
    path = os.path.join(ROOT, 'modules', a.slug, 'STAT_BLOCKS.md')
    if os.path.exists(path) and not a.force:
        sys.exit(path + ' exists - use verify, or --force to regenerate')
    parts = ['<!-- FILE-START · %s -->\n\n# %s — STAT BLOCK APPENDIX (DM-side)\n\n[DM-RESERVE-START]\n\n' % (a.stamp, a.slug),
             '**Every block below is the printed block, copied verbatim by `python3 _tools/srd.py --kind monster "<name>"` '
             'from the System Reference Document 5.2.1 (2024), `srd/monsters-A-Z.md` — CC BY 4.0, © 2024 Wizards of the Coast LLC; '
             'attribution in `srd/_PROVENANCE.md`. Nothing has been edited. In-module names and descriptions are in '
             '`RESKIN_LEDGER.md`; every number is as printed here.**\n']
    for spec in a.entries:
        if '=' not in spec:
            sys.exit('entry needs <label>=<SRD name>: ' + spec)
        label, name = spec.rsplit('=', 1)
        block = srd_block(name.strip())
        parts.append('\n---\n\n## In this module: %s\n**Source:** SRD 5.2.1 (2024), `%s` — printed name *%s*.\n\n%s\n'
                     % (label.strip(), getattr(srd_block, 'last_file', 'srd/monsters-A-Z.md'), name.strip(), block))
    parts.append('\n[DM-RESERVE-END]\n\n<!-- FILE-END · %s -->\n' % a.stamp)
    open(path, 'w', encoding='utf-8', newline='\n').write(''.join(parts))
    print('wrote %s (%d blocks)' % (os.path.relpath(path, ROOT), len(a.entries)))
    return verify(a)

def verify(a):
    path = os.path.join(ROOT, 'modules', a.slug, 'STAT_BLOCKS.md')
    t = open(path, encoding='utf-8').read()
    names = re.findall(r'— printed name \*([^*]+)\*\.', t)
    if not names:
        print('no "printed name *X*." entries found in ' + path)
        return 1
    bad = [n for n in names if srd_block(n) not in t]
    for n in names:
        print('  %-28s %s' % (n, 'VERBATIM' if n not in bad else 'MISMATCH'))
    print('%d/%d blocks verbatim' % (len(names) - len(bad), len(names)))
    return 1 if bad else 0

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    w = sub.add_parser('write'); w.add_argument('slug'); w.add_argument('entries', nargs='+')
    w.add_argument('--stamp', required=True); w.add_argument('--force', action='store_true')
    v = sub.add_parser('verify'); v.add_argument('slug')
    a = ap.parse_args()
    return write(a) if a.cmd == 'write' else verify(a)

if __name__ == '__main__':
    sys.exit(main())
# FILE-END · S0 · 2026-11-29

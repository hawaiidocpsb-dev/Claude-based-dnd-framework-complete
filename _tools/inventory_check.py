#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""inventory_check.py - the item-inventory gate.

WHY: four items identified in play got no file and no index row and were lost
for two sessions; the every-fifth-session parity audit compared the index to
FILES, so an item with no file was invisible to it. The CURRENT INVENTORY at the
top of items/_itemindex.md is now the one place that says where things are.

GATES (exit 1 on any):
  1. items/_itemindex.md has a '## CURRENT INVENTORY' section before '# HISTORY'.
  2. It carries a 'inventory_stamp:' line. With --session N, the stamp must name
     S{N} (i.e. the DM re-read and re-stamped the inventory at this close).
  3. Every items/**/item-*.md file is named in the inventory's FILES -> INVENTORY table.
  4. Every item-*.md named anywhere in the inventory exists on disk.
REPORTS (never a gate): the [VERIFY] rows, so the close brief can carry them.

Usage:  python3 _tools/inventory_check.py [--session N]
"""
import io, os, re, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = os.path.join(ROOT, 'items', '_itemindex.md')

def main():
    sess = None
    if '--session' in sys.argv:
        try: sess = sys.argv[sys.argv.index('--session') + 1]
        except IndexError: pass
    fails = []
    s = io.open(IDX, encoding='utf-8').read()
    if '## CURRENT INVENTORY' not in s:
        print('[FAIL] no "## CURRENT INVENTORY" section in items/_itemindex.md'); sys.exit(1)
    led = s.split('## CURRENT INVENTORY', 1)[1].split('\n# HISTORY', 1)[0]

    m = re.search(r'inventory_stamp:\s*([^\s*`]+)', led)
    stamp = m.group(1) if m else None
    if not stamp:
        fails.append('no inventory_stamp: line')
    elif sess and not re.search(r'\bS%s\b' % re.escape(str(sess).lstrip('S')), stamp):
        fails.append('inventory_stamp is "%s" - re-read the inventory and stamp it S%s at this close'
                     % (stamp, str(sess).lstrip('S')))

    ftab = led.split('### FILES', 1)[1] if '### FILES' in led else ''
    files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'items', '**', 'item-*.md'), recursive=True) if not p.endswith('_history.md'))  # history twins are logs, not items
    unmapped = [f for f in files if f not in ftab]
    if unmapped:
        fails.append('%d item file(s) not in the FILES -> INVENTORY table: %s' % (len(unmapped), ', '.join(unmapped)))

    named = set(re.findall(r'(item-[a-z0-9-]+\.md)', led))
    ghosts = sorted(n for n in named if n not in files)
    if ghosts:
        fails.append('inventory names file(s) that do not exist: %s' % ', '.join(ghosts))

    ver = []
    if '### ⚠ [VERIFY]' in led:
        vsec = led.split('### ⚠ [VERIFY]', 1)[1].split('\n### ', 1)[0]
        for ln in vsec.split('\n'):
            if ln.startswith('| ') and not ln.startswith('| item') and not ln.startswith('|---'):
                ver.append(re.sub(r'\*\*|\*', '', ln.split('|')[1]).strip())
    print('[INFO] inventory_stamp: %s  |  item files: %d  |  [VERIFY] rows: %d' % (stamp, len(files), len(ver)))
    for v in ver: print('         verify: ' + v[:90])

    # the inventory's ONE BODY is state/inventory.json; the markdown section is rendered from it.
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(ROOT, '_tools', 'inventory.py'), 'check'], capture_output=True, text=True, cwd=ROOT)
    for ln in (r.stdout or '').splitlines():
        if ln.startswith('[FAIL]'): fails.append('inventory.py: ' + ln[7:])
        elif ln.startswith('[INFO]'): print(ln)
    if fails:
        for f in fails: print('[FAIL] ' + f)
        print('inventory_check: FAIL'); sys.exit(1)
    print('inventory_check: PASS'); sys.exit(0)

if __name__ == '__main__':
    main()
# FILE-END · S0 · 2026-11-29

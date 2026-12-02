#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""audit_packet.py - build the blind-audit packet for an original module (_workshop/SPEC.md ## 4, step 8).

    python3 _workshop/tools/audit_packet.py <slug> --sheet hero [--sheet companion] [--book pc/pc-hero.md]

Writes _workshop/packets/<slug>/  (DM-side; on the firewall's EXEMPT list):
  <slug>-keyed.AUDIT.md     the key with its '## Back-story' section WITHHELD (heading kept, body replaced)
  STAT_BLOCKS.md RESKIN_LEDGER.md CLOCK.md BALANCE_WORKSHEET.md <slug>-graph.json   copied as they stand
  sheet-<who>.json          each --sheet from state/sheets/
  spellbook-by-circle.md    the per-circle lines ('- **1st (23):** ...') out of --book, if given
  AUDIT_BRIEF.md            _workshop/AUDIT_BRIEF.md (fill {SLUG} {PARTY} {PACKET} when sending)
Then prints every path to stage, relative to the campaign root, SRD files included.
"""
import datetime
import argparse, glob, os, re, shutil, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRD = ['srd/spells.md', 'srd/magic-items.md', 'srd/monsters-A-Z.md', 'srd/gameplay-toolbox.md',
       'srd/rules-glossary.md', 'srd/classes.md']
COPY = ['STAT_BLOCKS.md', 'RESKIN_LEDGER.md', 'CLOCK.md', 'BALANCE_WORKSHEET.md']

def withhold_backstory(text):
    # case-insensitive, with or without a leading 'THE ' (one key wrote '## THE BACK-STORY (...)' and the
    # whole-key audit caught it); the withheld heading is still written as '## Back-story', as before
    m = re.search(r'^## (THE )?Back-story.*$', text, re.M | re.I)
    if not m:
        sys.exit("no '## Back-story' heading in the key - nothing to withhold; check the template")
    nxt = re.search(r'^## ', text[m.end():], re.M)
    end = m.end() + nxt.start() if nxt else len(text)
    return text[:m.start()] + '## Back-story\n*(WITHHELD from the blind audit.)*\n\n' + text[end:]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('slug')
    ap.add_argument('--sheet', action='append', default=[])
    ap.add_argument('--book')
    a = ap.parse_args()
    mod = os.path.join(ROOT, 'modules', a.slug)
    out = os.path.join(ROOT, '_workshop', 'packets', a.slug)
    os.makedirs(out, exist_ok=True)
    written = []

    keys = glob.glob(os.path.join(mod, '*-keyed.md'))
    if len(keys) != 1:
        sys.exit('need exactly one *-keyed.md in ' + mod)
    k = withhold_backstory(open(keys[0], encoding='utf-8').read())
    p = os.path.join(out, '%s-keyed.AUDIT.md' % a.slug)
    open(p, 'w', encoding='utf-8', newline='\n').write(k)
    written.append(p)

    for f in COPY + [os.path.basename(g) for g in glob.glob(os.path.join(mod, '*-graph.json'))]:
        src = os.path.join(mod, f)
        if not os.path.exists(src):
            sys.exit('missing ' + src)
        shutil.copyfile(src, os.path.join(out, f))
        written.append(os.path.join(out, f))

    for who in a.sheet:
        src = os.path.join(ROOT, 'state', 'sheets', 'sheet-%s.json' % who)
        if not os.path.exists(src):
            sys.exit('missing ' + src)
        shutil.copyfile(src, os.path.join(out, os.path.basename(src)))
        written.append(os.path.join(out, os.path.basename(src)))

    if a.book:
        lines = open(os.path.join(ROOT, a.book), encoding='utf-8').read().splitlines()
        circ = [l for l in lines if re.match(r'^\s*- \*\*\d(st|nd|rd|th) \(\d+\):\*\*', l)]
        if not circ:
            sys.exit('no per-circle spellbook lines found in ' + a.book)
        p = os.path.join(out, 'spellbook-by-circle.md')
        open(p, 'w', encoding='utf-8', newline='\n').write(
            '<!-- FILE-START · packet · %s -->\n\n# The spellbook, per circle (from %s)\n\n' % (datetime.date.today().isoformat(), a.book) + '\n'.join(circ) + '\n\n<!-- FILE-END · packet · %s -->\n' % datetime.date.today().isoformat())
        written.append(p)

    shutil.copyfile(os.path.join(ROOT, '_workshop', 'AUDIT_BRIEF.md'), os.path.join(out, 'AUDIT_BRIEF.md'))
    written.append(os.path.join(out, 'AUDIT_BRIEF.md'))

    print('packet: %s (%d files)' % (os.path.relpath(out, ROOT), len(written)))
    print('stage these (campaign-root relative):')
    for w in written:
        print('  ' + os.path.relpath(w, ROOT))
    for s in SRD:
        print('  ' + s)
    return 0

if __name__ == '__main__':
    sys.exit(main())
# FILE-END · S0 · 2026-11-29

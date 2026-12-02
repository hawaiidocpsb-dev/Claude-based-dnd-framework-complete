#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""state_lint.py - quick structural lint for the campaign state files.

Catches the failure modes that bite in play:
  1. duplicate keys in inline maps (a substring-replace hazard);
  2. null bytes / stray control chars in state/ + _RESUME.md;
  3. unexpected exotic codepoints in state files;
  4. scene.md live top-block sanity (each anchor key exactly once).

Run: python3 _tools/state_lint.py   (exit 1 on findings)
"""
import re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
issues = []
NUL = bytes([0])

def check_text(path, txt):
    for ch in sorted(set(txt)):
        o = ord(ch)
        if o < 32 and o not in (9, 10, 13):
            issues.append((path, 'control char U+%04X' % o))
        elif o > 0x3000 and o < 0x1F000:  # CJK-and-beyond: never expected here
            issues.append((path, 'unexpected codepoint U+%04X (%r)' % (o, ch)))

def check_inline_maps(path, txt):
    for m in re.finditer(r'\{([^{}\n]*:[^{}\n]*)\}', txt):
        body = m.group(1)
        keys = [p.split(':')[0].strip() for p in body.split(',') if ':' in p]
        dups = sorted({k for k in keys if k and keys.count(k) > 1})
        if dups:
            issues.append((path, 'duplicate map key(s): %s' % dups))

def main():
    targets = ['_RESUME.md'] + sorted(os.path.join('state', f) for f in os.listdir(os.path.join(ROOT, 'state')) if f.endswith('.md'))
    for sub in ('quests', 'canon', 'pc'):
        d = os.path.join(ROOT, sub)
        if os.path.isdir(d):
            targets += sorted(os.path.join(sub, f) for f in os.listdir(d) if f.endswith('.md'))
    for rel in targets:
        p = os.path.join(ROOT, rel)
        raw = open(p, 'rb').read()
        n = raw.count(NUL)
        if n:
            issues.append((rel, '%d null bytes' % n)); continue
        txt = raw.decode('utf-8', 'replace')
        check_text(rel, txt)
        if rel.endswith('char.md') or rel.startswith('pc' + os.sep) or '/pc-' in rel.replace(os.sep, '/'):
            check_inline_maps(rel, txt)
    sc = os.path.join(ROOT, 'state', 'scene.md')
    if os.path.isfile(sc):
        txt = open(sc, encoding='utf-8').read()
        parts = re.split(r'\n(?=## S\d)', txt)   # session-numbered headings only
        live = parts[1] if len(parts) > 1 else txt   # first (live) state block only
        for key in ['scene_now:', 'location:', 'time:', 'who_is_present:', 'the_next_beat:']:
            c = live.count(key)
            if c != 1:
                issues.append(('state/scene.md', 'live top-block key %r occurs %dx (expected 1)' % (key, c)))
    if issues:
        print('STATE LINT - findings:')
        for p, d in issues:
            print('  %s: %s' % (p, d))
        sys.exit(1)
    print('state lint clean.')

if __name__ == '__main__':
    main()
# FILE-END · S0 · 2026-11-29

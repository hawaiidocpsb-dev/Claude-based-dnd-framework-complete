#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""firewall_check.py - repo-scope sentinel-17 leak scanner. Runs as a git pre-commit hook.

sentinel_scan.py checks a DRAFT (chat-bound prose) before a send. This checks the
REPOSITORY: has build-ahead material leaked into a file the players may read?
That is the failure mode that actually happened early on - eight coinings in
canon/lexicon.md and staged rows in the npc, faction and location indexes, none
of which any pre-send check could ever have caught.

Checks:
  1 RESERVE-TERM LEAK  sealed terms from _reserve_watchlist.md and
                       _antagonist_roster.md in a player-readable file OUTSIDE
                       a [DM-RESERVE-START]..[DM-RESERVE-END] block. Since the
                       first leak audit that means every text file (SCAN_EXT), not only
                       .md and .py - a sealed-term list sat in a .txt, and two old
                       module graphs in .json, where no scan ever looked.
  2 BLOCK INTEGRITY    unbalanced reserve markers. An unclosed block silently
                       un-protects everything after it.
  3 STAGED IN INDEX    an object marked visit_status "unrevealed-staged" or
                       reveal "staged" named in a player-facing index outside a
                       reserve block (_schema.md already declares this rule).
  4 MARKERS + NULLS    FILE-START / FILE-END present, zero null bytes.

Usage:
  python3 _tools/firewall_check.py            # whole repo
  python3 _tools/firewall_check.py --staged   # only files staged for commit
  python3 _tools/firewall_check.py --quiet    # print only failures
  python3 _tools/firewall_check.py --msg F    # the commit-msg hook: scan message file F
Exit 0 clean, 1 on any finding. Never echoes the text around a hit - the context
is the leak; it reports the term, the file and the line number only.
"""
import os, re, sys, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WATCHLIST_FILE = '_reserve_watchlist.md'
ROSTER_FILE = '_antagonist_roster.md'
INDEX_FILES = ['npc/_npcindex.md', 'factions/_factionindex.md',
               'locations/_locationindex.md', 'items/_itemindex.md',
               'creatures/_creatureindex.md', 'quests/_questindex.md',
               'abilities/_abilityindex.md', 'pc/_pcindex.md', 'races/_raceindex.md',
               'canon/lexicon.md', '_glossary.md', 'sessions/_index.md']
SKIP_DIRS = {'.git', '_backups', 'filestodelete', '_archive'}
SCAN_EXT = ('.md', '.py', '.txt', '.json', '.yaml', '.yml', '.html', '.csv')
MARKED_EXT = ('.md', '.py')   # only these carry FILE-START / FILE-END and get the null check


def read(rel):
    try:
        with open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace') as f:
            return f.read()
    except Exception:
        return ''


def block(text, tag):
    m = re.search(r'\[' + tag + r'-START\](.*?)\[' + tag + r'-END\]', text, re.S)
    if not m:
        return []
    out = []
    for ln in m.group(1).splitlines():
        s = ln.strip().lstrip('-* ').strip()
        if not s or s.startswith('*(') or s.startswith('('):
            continue
        # A comment line is never a term. The watchlist carries section
        # headers ('# --- ...') and release notes ('<!-- ... -->'); they were being
        # counted as terms (237 reported, 225 real). They never matched anything.
        if s.startswith(('#', '<!--')):
            continue
        out.append(s)
    return out


def reserve_spans(text):
    spans, depth, start = [], 0, None
    for m in re.finditer(r'\[DM-RESERVE-(START|END)\]', text):
        if m.group(1) == 'START':
            if depth == 0:
                start = m.start()
            depth += 1
        else:
            depth -= 1
            if depth == 0 and start is not None:
                spans.append((start, m.end()))
                start = None
    return spans, depth


def in_span(pos, spans):
    return any(a <= pos <= b for a, b in spans)


def md_files():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if f.endswith(SCAN_EXT):
                yield os.path.relpath(os.path.join(dp, f), ROOT).replace(os.sep, '/')


def is_exempt(rel, exempt):
    for e in exempt:
        e = e.replace('\\', '/')
        if e.endswith('/') and (rel.startswith(e) or rel == e.rstrip('/')):
            return True
        if rel == e:
            return True
    return False


def staged_object_names():
    """{display name: source file} for objects flagged as not-yet-reached."""
    out = {}
    for rel in md_files():
        if not rel.endswith('.md'):
            continue
        t = read(rel)
        if '"visit_status": "unrevealed-staged"' in t or '"reveal": "staged"' in t:
            m = re.search(r'"name"\s*:\s*"([^"]+)"', t)
            if m:
                out[m.group(1)] = rel
    return out


def sealed_patterns():
    """(terms, [(term, compiled pattern)]) - the one matcher, shared by the file scan
    and the commit-message gate so the two can never drift apart."""
    wl_text = read(WATCHLIST_FILE)
    terms = block(wl_text, 'WATCHLIST') + block(read(ROSTER_FILE), 'WATCHLIST')
    case_sensitive = set(block(wl_text, 'CASE-SENSITIVE'))
    return terms, [(t, re.compile(r'(?<![A-Za-z0-9])' + re.escape(t) + r"(?:'?s)?(?![A-Za-z0-9])",
                                  0 if t in case_sensitive else re.I)) for t in terms]


_COMBINED = {}


def _combined(patterns):
    """Two alternation regexes (case-insensitive terms; case-sensitive terms), built once."""
    key = id(patterns)
    if key in _COMBINED:
        return _COMBINED[key]
    ci = [t for t, p in patterns if p.flags & re.I]
    cs = [t for t, p in patterns if not (p.flags & re.I)]
    def build(terms, flags):
        if not terms: return None
        terms = sorted(set(terms), key=len, reverse=True)
        return re.compile(r'(?<![A-Za-z0-9])(' + '|'.join(re.escape(x) for x in terms) + r")(?:'?s)?(?![A-Za-z0-9])", flags)
    _COMBINED[key] = (build(ci, re.I), build(cs, 0))
    return _COMBINED[key]


def check_message(path):
    """The commit-msg gate. The log is as readable as the files, and the
    pre-commit hook never sees the message: a scan of the whole history found sealed
    terms in five commit messages. Reports the term only, never the text around it."""
    try:
        text = open(path, encoding='utf-8', errors='replace').read()
    except Exception as e:
        print('[FIREWALL] cannot read the commit message (%s) - blocking to be safe.' % e)
        return 1
    _, patterns = sealed_patterns()
    hits = [t for t, pat in patterns if pat.search(text)]
    if hits:
        print('[FIREWALL] COMMIT MESSAGE BLOCKED - %d sealed term(s) in the message: %s'
              % (len(hits), ', '.join('"%s"' % t for t in hits)))
        print('   -> reword it. A commit message is read like any file and cannot be unwritten.')
        return 1
    return 0


def main():
    argv = sys.argv[1:]
    if '--msg' in argv:
        i = argv.index('--msg')
        return check_message(argv[i + 1] if i + 1 < len(argv) else '')
    quiet = '--quiet' in argv
    targets = None
    if '--staged' in argv:
        r = subprocess.run(['git', '-C', ROOT, 'diff', '--cached', '--name-only',
                            '--diff-filter=ACM'], capture_output=True, text=True)
        targets = set(p for p in r.stdout.split('\n') if p.endswith(SCAN_EXT))

    wl_text = read(WATCHLIST_FILE)
    terms, patterns = sealed_patterns()
    exempt = block(wl_text, 'EXEMPT')
    released = set(block(wl_text, 'NAME-RELEASED'))
    # CASE-INSENSITIVE, WHOLE-WORD. The old matcher was a case-sensitive substring
    # search: it let capitalised sealed names through for sessions (a sealed name
    # written in capitals in a heading or a flag sailed past it) and, switched to
    # case-insensitive as a substring, fired on ordinary words that merely contained
    # a short sealed term. Whole-word with an optional trailing 's / s fixes both.
    # Terms in a [CASE-SENSITIVE] block in the watchlist are matched exactly as written.
    # (the matcher is built once, in sealed_patterns(), above)
    findings = []

    files = [f for f in md_files() if not is_exempt(f, exempt)]
    if targets is not None:
        files = [f for f in files if f in targets]

    for rel in files:
        raw = open(os.path.join(ROOT, rel), 'rb').read()
        marked = rel.endswith(MARKED_EXT)
        if marked and raw.count(b'\x00'):
            findings.append(('4 NULLS', rel, 0, 'file contains null bytes'))
        text = raw.decode('utf-8', 'replace')
        lines = [l for l in text.splitlines() if l.strip()]
        if lines and marked:
            head = lines[1] if (rel.endswith('.py') and lines[0].startswith('#!')) else lines[0]
            if 'FILE-START' not in head:
                findings.append(('4 MARKER', rel, 1, 'FILE-START missing'))
            if 'FILE-END' not in lines[-1]:
                findings.append(('4 MARKER', rel, len(lines), 'FILE-END missing'))
        spans, depth = reserve_spans(text)
        if depth != 0:
            findings.append(('2 BLOCK', rel, 0,
                             'unbalanced [DM-RESERVE] markers (depth %+d) - everything after an unclosed START is UNPROTECTED' % depth))
        # one pass with a combined alternation instead of ~300 separate scans of every file.
        # A repo-wide run took ~100 s through the device bridge and pushed a close commit past its
        # three-minute limit; this is the same test, once per file. Per-term patterns above stay the
        # definition of the match (the message gate and sentinel_scan use them too).
        combined_ci, combined_cs = _combined(patterns)
        seen_terms = set()
        for pat in (combined_ci, combined_cs):
            if pat is None: continue
            for m in pat.finditer(text):
                term_key = m.group(1).lower() if pat is combined_ci else m.group(1)
                if term_key in seen_terms or in_span(m.start(), spans):
                    continue
                seen_terms.add(term_key)
                ln = text.count('\n', 0, m.start()) + 1
                findings.append(('1 LEAK', rel, ln, 'sealed term "%s" outside a reserve block' % m.group(1)))

    # Release is per-fact: a place can be NAMED in play long before it is reached,
    # so a released name is not a leak even while its file stays staged.
    staged = {k: v for k, v in staged_object_names().items() if k not in released}
    for rel in INDEX_FILES:
        if is_exempt(rel, exempt) or (targets is not None and rel not in targets):
            continue
        text = read(rel)
        if not text:
            continue
        spans, _ = reserve_spans(text)
        for name, src in staged.items():
            for m in re.finditer(r'(?<![\w-])' + re.escape(name) + r'(?![\w-])', text):
                if not in_span(m.start(), spans):
                    ln = text.count('\n', 0, m.start()) + 1
                    findings.append(('3 STAGED', rel, ln,
                                     'staged object "%s" (%s) listed in a player-facing index' % (name, src)))
                    break

    if findings:
        print('[FIREWALL] FAIL - %d finding(s). sentinel-17: content is reserve from the moment it is written.' % len(findings))
        for kind, rel, ln, msg in sorted(findings):
            print('   [%s] %s:%s  %s' % (kind, rel, ln or '-', msg))
        print('   -> quarantine inside [DM-RESERVE-START]..[DM-RESERVE-END], or release it properly')
        print('      (strip the term from _reserve_watchlist.md + add a DM_GUIDE.md release-log row).')
        return 1
    if not quiet:
        print('[FIREWALL] OK - %d file(s) scanned, %d sealed term(s), %d staged object(s), no leaks.'
              % (len(files), len(terms), len(staged)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
# FILE-END · S0 · 2026-11-29

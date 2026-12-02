#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""
boot_check.py - the boot-set tripwire (run at every session open, CLAUDE.md ## 1 step 5).

The five files every session boots from (CLAUDE.md, _RESUME.md, _INDEX.md,
_schema.md, DM_GUIDE.md) plus _glossary.md are checked TOGETHER, as a set:

  markers    - FILE-START first line / FILE-END last line, closing '-->' present, 0 null bytes
  size band  - bytes within the band in _tools/boot_manifest.json (a shrink below the floor is
               the mid-body-truncation signature; a swell past the ceiling means a log grew
               where a card should be)
  headings   - every required heading present EXACTLY ONCE (a duplicate heading is how an
               insert-after-heading edit lands in the wrong place)
  placement  - rows that belong under one heading (release-log rows, clock rows) are not
               sitting anywhere else in the file
  cross-refs - every `file.md`, `file.md ## heading` and `_tools/x.py` pointer written in a
               boot file resolves to a real file and a real heading
  session    - _RESUME.md's '## S{N} STARTS HERE' is the newest brief + 1
  vocabulary - _schema.md's predicate and enum vocabularies match _tools/check_consistency.py

Usage:
    python3 _tools/boot_check.py            # full report; exit 1 on any ERROR
    python3 _tools/boot_check.py --quiet    # one line unless something is wrong
    python3 _tools/boot_check.py --manifest # (re)write the size bands from the files as they stand

The manifest is `_tools/boot_manifest.json`: one entry per boot file with its edit class
(see CLAUDE.md ## 0), size band, required headings and placement rules. Edit it when a boot
file gains or loses a section; `--manifest` only refreshes the size bands.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "_tools", "boot_manifest.json")

ERRORS, WARNS = [], []
def err(m): ERRORS.append(m)
def warn(m): WARNS.append(m)

def read_bytes(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return f.read()

# --------------------------------------------------------------------------- #
# 1. markers, nulls, size band
# --------------------------------------------------------------------------- #
def check_file_shape(rel, spec):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        err(f"[missing] {rel} is not on disk"); return None
    raw = read_bytes(rel)
    nulls = raw.count(b"\x00")
    if nulls: err(f"[nulls] {rel}: {nulls} null bytes (null-padding - strip and re-verify)")
    text = raw.decode("utf-8", errors="replace")
    lines = text.split("\n")
    first = lines[1] if rel.endswith(".py") else lines[0]
    nonempty = [l for l in lines if l.strip()]
    last = nonempty[-1] if nonempty else ""
    if rel.endswith(".py"):
        if not first.startswith("# FILE-START"): err(f"[marker] {rel}: line 2 is not '# FILE-START'")
        if not last.startswith("# FILE-END"): err(f"[marker] {rel}: last line is not '# FILE-END' - TRUNCATED")
    else:
        if not first.startswith("<!-- FILE-START"): err(f"[marker] {rel}: first line is not '<!-- FILE-START'")
        if not last.startswith("<!-- FILE-END"): err(f"[marker] {rel}: last line is not '<!-- FILE-END' - TRUNCATED")
        elif not last.rstrip().endswith("-->"): err(f"[marker] {rel}: FILE-END line does not close with '-->' - cut short")
    n = len(raw)
    lo, hi = spec.get("min_bytes"), spec.get("max_bytes")
    if lo and n < lo: err(f"[size] {rel}: {n:,} bytes is BELOW the floor {lo:,} - mid-body truncation?")
    if hi and n > hi: warn(f"[size] {rel}: {n:,} bytes is above the ceiling {hi:,} - a log growing where a card should be? (rotate to a *_history.md or raise the band)")
    return text

# --------------------------------------------------------------------------- #
# 2. headings exactly once; 3. placement rules
# --------------------------------------------------------------------------- #
HEAD_RE = re.compile(r"^(#{1,3})\s+(.*)$")

def headings_of(text):
    """[(level, text, line_no)] for every markdown heading line."""
    out = []
    for i, l in enumerate(text.split("\n"), 1):
        m = HEAD_RE.match(l)
        if m: out.append((len(m.group(1)), m.group(2).strip(), i))
    return out

def heading_matches(want, have):
    """`## 5` matches '5 · Hard rules'; `## release log` matches 'release log' (case-insensitive, prefix on a word boundary)."""
    w = want.strip().lstrip("#").strip().lower()
    h = have.strip().lower()
    if h == w: return True
    if h.startswith(w):
        rest = h[len(w):]
        return rest == "" or rest[0] in " \t·—–:(-"
    return False

def check_headings(rel, text, spec):
    hs = headings_of(text)
    for want in spec.get("headings", []):
        hits = [h for h in hs if heading_matches(want, h[1])]
        if not hits: err(f"[heading] {rel}: required heading '{want}' is missing")
        elif len(hits) > 1: err(f"[heading] {rel}: heading '{want}' appears {len(hits)} times (lines {', '.join(str(h[2]) for h in hits)}) - an insert landed twice?")
    for pat in spec.get("headings_regex", []):
        hits = [h for h in hs if re.search(pat, h[1])]
        if not hits: err(f"[heading] {rel}: no heading matches /{pat}/")
        elif len(hits) > 1: err(f"[heading] {rel}: /{pat}/ matches {len(hits)} headings (lines {', '.join(str(h[2]) for h in hits)})")

def section_span(text, heading):
    """(start_line, end_line) of the section under `heading` (to the next heading of the same or higher level); None if absent."""
    hs = headings_of(text)
    for idx, (lvl, t, ln) in enumerate(hs):
        if heading_matches(heading, t):
            end = len(text.split("\n")) + 1
            for lvl2, t2, ln2 in hs[idx + 1:]:
                if lvl2 <= lvl: end = ln2; break
            return (ln, end)
    return None

def check_placement(rel, text, spec):
    for rule in spec.get("rows_only_under", []):
        pat = re.compile(rule["pattern"])
        span = section_span(text, rule["heading"])
        for i, l in enumerate(text.split("\n"), 1):
            if pat.match(l) and not (span and span[0] < i < span[1]):
                err(f"[placement] {rel} line {i}: a row shaped like a '{rule['heading']}' entry is outside that section - '{l[:70]}…'")

# --------------------------------------------------------------------------- #
# 4. cross-references
# --------------------------------------------------------------------------- #
REF_RE = re.compile(r"`([A-Za-z0-9_./\-]+\.(?:md|py|json|txt|html|csv))(?:\s+##\s+([^`]+?))?`")
SKIP_DIRS = {"_archive", "_backups", "srd", "_sources", ".git", "__pycache__", "node_modules"}
_BASENAMES = None

def basename_index():
    """basename -> [relative paths] for every file in the campaign (cold folders excluded), so a bare `sheet.py` resolves."""
    global _BASENAMES
    if _BASENAMES is None:
        _BASENAMES = {}
        for dp, dns, fns in os.walk(ROOT):
            dns[:] = [d for d in dns if d not in SKIP_DIRS]
            for fn in fns:
                _BASENAMES.setdefault(fn, []).append(os.path.relpath(os.path.join(dp, fn), ROOT))
    return _BASENAMES

def resolve(path):
    """A pointer with a folder must exist at that path; a bare basename may live anywhere outside the cold folders."""
    if "/" in path:
        return path if os.path.exists(os.path.join(ROOT, path)) else None
    hits = basename_index().get(path)
    return hits[0] if hits else None

def check_crossrefs(rel, text, cache, allow_missing=()):
    for m in REF_RE.finditer(text):
        path, head = m.group(1), m.group(2)
        if any(tok in path for tok in ("{", "<", "…", "*")): continue
        if path.startswith(("abilities/spells/", "abilities/class-features/", "abilities/feats/")): continue  # illustrative folder refs
        real = resolve(path)
        if not real:
            if os.path.basename(path) in allow_missing:
                warn(f"[xref] {rel}: `{path}` is not on disk (listed as allow_missing in the manifest - a retired file still pointed at)")
            else:
                err(f"[xref] {rel}: `{path}` does not exist")
            continue
        path = real
        if head and path.endswith(".md"):
            if path not in cache:
                cache[path] = headings_of(read_bytes(path).decode("utf-8", errors="replace"))
            hs = cache[path]
            if not any(heading_matches(head, h[1]) for h in hs):
                err(f"[xref] {rel}: `{path} ## {head}` - no such heading in {path}")

# --------------------------------------------------------------------------- #
# 5. session continuity; 6. schema vocabulary
# --------------------------------------------------------------------------- #
def check_session(resume_text):
    m = re.search(r"^## S(\d+) STARTS HERE", resume_text, re.M)
    if not m: err("[session] _RESUME.md has no '## S{N} STARTS HERE' line (rotate_logs.py and the close read it)"); return
    n = int(m.group(1))
    briefs = []
    sdir = os.path.join(ROOT, "sessions")
    if os.path.isdir(sdir):
        for f in os.listdir(sdir):
            mm = re.match(r"s(\d+)_brief\.md$", f)
            if mm: briefs.append(int(mm.group(1)))
    if briefs:
        newest = max(briefs)
        if n != newest + 1:
            warn(f"[session] _RESUME.md says S{n} starts here but the newest brief is s{newest} - a close was skipped, or the card was not refreshed (close step 12)")
    # an un-closed session: the sheets (or scene.md) already record play in the session the card says has not started
    played = []
    sdir = os.path.join(ROOT, "state", "sheets")
    if os.path.isdir(sdir):
        for f in os.listdir(sdir):
            if f.endswith(".json"):
                try:
                    d = json.load(open(os.path.join(sdir, f), encoding="utf-8"))
                    mm = re.search(r"S(\d+)\.(\d+)", str(d.get("as_of", "")))
                    if mm and int(mm.group(1)) >= n: played.append((int(mm.group(1)), int(mm.group(2)), f))
                except Exception: pass
    if played:
        s, b, f = max(played)
        warn(f"[session] UN-CLOSED SESSION: {f} is as of S{s}.{b} but _RESUME.md still says S{n} starts here - run the close (canon/session-close.md) before booting a new session; the card, the brief and git are behind the state")

def check_schema_vocab():
    try:
        sys.path.insert(0, os.path.join(ROOT, "_tools"))
        import check_consistency as cc
    except Exception as e:
        warn(f"[vocab] could not import _tools/check_consistency.py ({e})"); return
    schema = read_bytes("_schema.md").decode("utf-8", errors="replace")
    span = section_span(schema, "## Relationship vocabulary")
    if not span: err("[vocab] _schema.md has no '## Relationship vocabulary' section"); return
    body = [l for l in schema.split("\n")[span[0]:span[1] - 1] if l.startswith("- `")]
    preds = set(re.findall(r"`([a-z]+(?:-[a-z]+)*)`", "\n".join(body)))
    preds = {p for p in preds if p not in ("inv", "symmetric")}
    missing_in_tool = sorted(preds - cc.PREDICATES)
    missing_in_schema = sorted(cc.PREDICATES - preds)
    if missing_in_tool: err(f"[vocab] predicates in _schema.md but not in check_consistency.PREDICATES: {missing_in_tool}")
    if missing_in_schema: err(f"[vocab] predicates in check_consistency.PREDICATES but not in _schema.md: {missing_in_schema}")
    for (kind, field), bases in cc.ENUMS.items():
        for b in bases:
            if f'"{b}"' not in schema:
                err(f"[vocab] enum {kind}.{field} base '{b}' is in check_consistency.py but not written in _schema.md")

# --------------------------------------------------------------------------- #
def main():
    quiet = "--quiet" in sys.argv
    with open(MANIFEST, encoding="utf-8") as f:
        man = json.load(f)
    if "--manifest" in sys.argv:
        for rel, spec in man["files"].items():
            p = os.path.join(ROOT, rel)
            if os.path.exists(p):
                n = os.path.getsize(p)
                spec["min_bytes"] = int(n * 0.6); spec["max_bytes"] = int(n * 1.6)
        with open(MANIFEST, "w", encoding="utf-8") as f:
            json.dump(man, f, indent=2, ensure_ascii=False); f.write("\n")
        print("boot_manifest.json size bands refreshed (0.6x - 1.6x of the files as they stand)"); return 0
    texts, cache = {}, {}
    for rel, spec in man["files"].items():
        t = check_file_shape(rel, spec)
        if t is None: continue
        texts[rel] = t
        check_headings(rel, t, spec)
        check_placement(rel, t, spec)
    allow = tuple(man.get("allow_missing", []))
    for rel, t in texts.items():
        check_crossrefs(rel, t, cache, allow)
    if "_RESUME.md" in texts: check_session(texts["_RESUME.md"])
    check_schema_vocab()
    if ERRORS or WARNS or not quiet:
        for m in ERRORS: print("ERROR  " + m)
        for m in WARNS: print("warn   " + m)
    if not ERRORS and not WARNS:
        print(f"[boot-check OK] {len(texts)} boot files: markers, sizes, headings, placement, cross-refs, session, vocabulary all clean")
    elif not ERRORS:
        print(f"[boot-check OK with {len(WARNS)} warning(s)]")
    else:
        print(f"[boot-check FAILED] {len(ERRORS)} error(s), {len(WARNS)} warning(s) - repair before narration (CLAUDE.md ## 6 integrity gate)")
    return 1 if ERRORS else 0

if __name__ == "__main__":
    sys.exit(main())
# FILE-END · S0 · 2026-11-29

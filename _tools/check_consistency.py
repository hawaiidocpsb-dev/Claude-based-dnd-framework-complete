#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""
check_consistency.py - campaign object-graph consistency checker.

Walks every object file's embedded `## Data` JSON block (see _schema.md),
assembles the node/edge graph, and reports drift:

  - invalid / missing `## Data` JSON
  - duplicate object ids
  - dangling relationship targets (edge points at an id no file declares)
  - unknown relationship predicates (not in the controlled vocabulary)
  - id <-> filename / domain mismatches
  - `file` field not matching the actual filename
  - missing or mismatched FILE-START / FILE-END integrity markers (catches truncation)
  - null / missing `last_confirmed`
  - session resolution drift (a session's `resolved -> quest` vs that quest's `quest_status`)
  - enum drift: per-domain status fields whose BASE token is outside _schema.md's vocabulary
  - graph staleness: any Data-bearing .md newer than _tools/graph.json

Usage:
    python3 _tools/check_consistency.py            # checks the repo this script lives in
    python3 _tools/check_consistency.py /path/to/repo
Exit code 0 if no ERROR-level findings, 1 otherwise.
"""

import json, os, re, sys

DOMAINS = {
    "pc": "pc-",
    "npc": "npc-", "item": "item-", "faction": "faction-",
    "quest": "quest-", "ability": "ability-", "location": "location-",
    "race": "race-", "creature": "creature-",
}
DOMAIN_DIRS = {
    "pc": "pc",
    "npc": "npc", "item": "items", "faction": "factions",
    "quest": "quests", "ability": "abilities", "location": "locations",
    "race": "races", "creature": "creatures",
}

# Controlled predicate vocabulary (see _schema.md). A predicate or its inverse
# are both acceptable to hand-write.
PREDICATES = {
    "located-at", "location-of", "part-of", "contains", "connects-to",
    "held-by", "kept-by", "holds", "keeps", "given-by", "gave", "made-by", "made",
    "member-of", "has-member", "leads", "led-by", "ally-of", "rival-of",
    "opposes", "opposed-by", "parent-of", "child-of", "mentor-of", "student-of",
    "of-race", "race-of", "of-creature", "creature-of",
    "bonded-to", "appears-in", "features", "wields", "wielded-by",
    "tied-to", "related-to",
    # temporal / session predicates + resolution
    "introduced", "introduced-in", "advanced", "advanced-in",
    "featured", "featured-in", "follows", "followed-by",
    "resolved", "resolved-by",
}

# Valid relationship targets that have no file of their own. (PCs are real
# nodes under pc/, so none are virtual by default.)
VIRTUAL_NODES = set()

# Closed enum base-vocabularies (see _schema.md "Per-domain fields"). A value
# passes if it IS a base or STARTS WITH one (free qualifier after the base).
ENUMS = {
    ("quest", "quest_status"): ("live", "long-range", "dormant", "resolved",
                                "complete", "watch", "sealed", "dm-only", "retired", "retired-merged"),
    ("faction", "alignment_to_party"): ("allied", "friendly", "neutral", "wary", "hostile"),
    ("npc", "tier"): ("major", "supporting", "minor", "antagonist"),
    ("location", "zone_type"): ("world", "plane", "realm", "region",
                                "settlement", "district", "site", "dungeon", "transit"),
    ("location", "visit_status"): ("visited", "seen", "entered", "unrevealed-staged"),
}

def check_enum(kind, field, value, rel):
    if value is None:
        return  # optional / not-applicable fields stay null
    bases = ENUMS.get((kind, field))
    if not bases:
        return
    v = str(value).strip()
    if not any(v == b or v.startswith(b) for b in bases):
        err(f"[enum] {rel}: {field}='{value}' - base token not in _schema.md vocabulary {bases} (extend the schema first, then use it)")

DATA_RE = re.compile(r"##\s*Data\b.*?```json\s*(.*?)```", re.DOTALL)

errors, warnings = [], []
def err(m): errors.append(m)
def warn(m): warnings.append(m)


def check_mirrors(root):
    """Mechanized mirror checks for manual close steps that were missed at two closes in a row —
    timeline anchor vs scene anchor, and the session index Current line vs the newest brief on disk."""
    import glob as _glob
    def _read(rel):
        p = os.path.join(root, rel)
        return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
    scene = _read("state/scene.md"); tl = _read("state/timeline.md")
    ma = re.search(r'anchor_date:\s*([^\n#]+)', scene)
    mt = re.search(r'current_anchor:\s*([^\n#]+)', tl)
    if ma and mt and ma.group(1).strip() != mt.group(1).strip():
        err(f"[mirror] state/timeline.md current_anchor ({mt.group(1).strip()!r}) != state/scene.md anchor_date ({ma.group(1).strip()!r}) - sync at close")
    briefs = sorted(int(m.group(1)) for f in _glob.glob(os.path.join(root, "sessions", "s*_brief.md"))
                    if (m := re.match(r"s(\d+)_brief\.md$", os.path.basename(f))))
    if briefs:
        newest = briefs[-1]
        idx = _read("sessions/_index.md")
        mc = re.search(r'\*\*Current:\*\*\s*Session\s*(\d+)', idx)
        if mc and int(mc.group(1)) != newest:
            err(f"[mirror] sessions/_index.md Current names Session {mc.group(1)} but newest brief on disk is s{newest} - update the Current line + table row")
        if f"| S{newest} " not in idx and f"| S{newest} —" not in idx and f"| S{newest} —" not in idx:
            warn(f"[mirror] sessions/_index.md has no table row for S{newest}")
        rz = _read("_RESUME.md")
        mr = re.search(r'S(\d+)\b', rz)
        if mr and abs(int(mr.group(1)) - newest) > 1:
            warn(f"[mirror] _RESUME.md headline session S{mr.group(1)} vs newest brief s{newest} - check the close ran step 12")


def find_repo_root():
    if len(sys.argv) > 1:
        return os.path.abspath(sys.argv[1])
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def check_markers(root):
    """A .md whose first line is a FILE-START marker must end with a FILE-END
    marker (and vice-versa). Only the actual `<!-- FILE-START/END` comment
    syntax counts -- prose that merely mentions the words does not."""
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "_archive"]  # skip hidden + cold _archive
        rel_dir = os.path.relpath(dirpath, root)
        if rel_dir.split(os.sep)[:2] == ["last_turns", "archive"]:
            continue  # cold turn-archive, exempt from live marker sweep
        for name in files:
            if not name.endswith(".md") or name == "SKILL.md":  # SKILL.md = YAML frontmatter, marker-exempt
                continue
            p = os.path.join(dirpath, name)
            rel = os.path.relpath(p, root)
            try:
                lines = read(p).splitlines()
            except Exception as e:
                err(f"[read] {rel}: {e}")
                continue
            if not lines:
                continue
            has_start = "<!-- FILE-START" in lines[0]
            last = next((l for l in reversed(lines) if l.strip()), "")
            has_end = "<!-- FILE-END" in last
            if has_start and not has_end:
                err(f"[marker] {rel}: FILE-START present but FILE-END missing/misplaced (possible truncation)")
            elif has_end and not has_start:
                err(f"[marker] {rel}: FILE-END present but FILE-START missing")
            # a CUT marker line still CONTAINS the marker words -- require the
            # closing comment syntax too, or a mid-marker truncation passes.
            if has_start and not lines[0].strip().endswith("-->"):
                err(f"[marker] {rel}: FILE-START line truncated mid-marker (no closing '-->')")
            if has_end and not last.strip().endswith("-->"):
                err(f"[marker] {rel}: FILE-END line truncated mid-marker (no closing '-->')")


def expected_slug(kind, root, path, name):
    """Schema slug rules: abilities keep their subfolder under abilities/;
    other non-location domains drop the prefix and use the bare filename."""
    base = name[len(DOMAINS[kind]):-3]  # strip 'kind-' prefix and '.md'
    if kind == "ability":
        subdir = os.path.relpath(os.path.dirname(path), os.path.join(root, "abilities"))
        return base if subdir in (".", "") else f"{subdir}/{base}"
    return base


def collect_objects(root):
    objs = []
    for kind, subdir in DOMAIN_DIRS.items():
        base = os.path.join(root, subdir)
        if not os.path.isdir(base):
            warn(f"[domain] missing directory: {subdir}/")
            continue
        for dirpath, _, files in os.walk(base):
            for name in files:
                if not name.endswith(".md") or name.startswith("_"):
                    continue
                if not name.startswith(DOMAINS[kind]):
                    continue
                if name.endswith("_history.md"):
                    continue  # rotation archives: no Data block required
                p = os.path.join(dirpath, name)
                rel = os.path.relpath(p, root)
                m = DATA_RE.search(read(p))
                if not m:
                    err(f"[data] {rel}: no `## Data` json block found")
                    continue
                try:
                    data = json.loads(m.group(1))
                except json.JSONDecodeError as e:
                    err(f"[json] {rel}: invalid JSON in Data block - {e}")
                    continue
                objs.append({"kind": kind, "rel": rel, "name": name, "path": p, "data": data})
    return objs


def collect_sessions(root):
    """Session briefs (sessions/s{N}_brief.md) are temporal nodes; collected
    separately from the world objects for the resolution cross-check."""
    out = []
    base = os.path.join(root, "sessions")
    if not os.path.isdir(base):
        return out
    for name in sorted(os.listdir(base)):
        if not name.endswith(".md") or name.startswith("_"):
            continue
        m = DATA_RE.search(read(os.path.join(base, name)))
        if not m:
            continue
        try:
            data = json.loads(m.group(1))
        except json.JSONDecodeError as e:
            err(f"[json] sessions/{name}: invalid JSON in Data block - {e}")
            continue
        out.append({"rel": f"sessions/{name}", "data": data})
    return out


def main():
    root = find_repo_root()
    print(f"# consistency check - {root}\n")

    check_markers(root)
    check_mirrors(root)
    objs = collect_objects(root)

    ids = {}
    for o in objs:
        oid = o["data"].get("id")
        if not oid:
            err(f"[id] {o['rel']}: Data block has no `id`")
            continue
        if oid in ids:
            err(f"[id] duplicate id '{oid}' in {o['rel']} and {ids[oid]}")
        else:
            ids[oid] = o["rel"]

    known = set(ids) | VIRTUAL_NODES

    for o in objs:
        d, rel, oid = o["data"], o["rel"], o["data"].get("id", "?")

        if ":" in str(oid):
            if oid.split(":", 1)[0] != o["kind"]:
                err(f"[id] {rel}: id kind '{oid.split(':',1)[0]}' != domain '{o['kind']}'")
            if o["kind"] != "location":
                exp = expected_slug(o["kind"], root, o["path"], o["name"])
                if oid.split(":", 1)[1] != exp:
                    warn(f"[slug] {rel}: id slug '{oid.split(':',1)[1]}' != expected '{exp}'")

        if d.get("file") and d["file"] != o["name"]:
            warn(f"[file] {rel}: Data.file='{d['file']}' != actual '{o['name']}'")

        if not d.get("last_confirmed"):
            warn(f"[stale] {rel}: last_confirmed is null/missing")

        for field in ("quest_status", "alignment_to_party", "tier", "zone_type", "visit_status"):
            if field in d:
                check_enum(o["kind"], field, d.get(field), rel)

        for r in d.get("relationships", []):
            pred, tgt = r.get("type"), r.get("target")
            if pred not in PREDICATES:
                err(f"[predicate] {rel}: unknown predicate '{pred}' (target {tgt})")
            if not tgt:
                err(f"[edge] {rel}: relationship with no target ({pred})")
            elif tgt not in known:
                err(f"[dangling] {rel}: '{pred}' -> '{tgt}' (no file declares that id)")

    # --- sessions: temporal nodes + resolution cross-check ---
    sessions = collect_sessions(root)
    sess_ids = {s["data"].get("id") for s in sessions if s["data"].get("id")}
    known_all = known | sess_ids
    qstatus = {o["data"].get("id"): str(o["data"].get("quest_status", "")).lower()
               for o in objs if o["kind"] == "quest"}
    def _resolved(st): return ("resolved" in st) or ("complete" in st)
    resolved_targets, session_quest_targets = set(), set()
    for s in sessions:
        sid = s["data"].get("id", s["rel"])
        for r in s["data"].get("relationships", []):
            pred, tgt = r.get("type"), r.get("target")
            if pred not in PREDICATES:
                err(f"[predicate] {s['rel']}: unknown predicate '{pred}' (target {tgt})")
            if not tgt:
                err(f"[edge] {s['rel']}: relationship with no target ({pred})")
            elif tgt not in known_all:
                err(f"[dangling] {s['rel']}: '{pred}' -> '{tgt}' (no file declares that id)")
            if str(tgt).startswith("quest:"):
                session_quest_targets.add(tgt)
                if pred == "resolved":
                    resolved_targets.add(tgt)
                    st = qstatus.get(tgt)
                    if st is not None and not _resolved(st):
                        err(f"[resolution-drift] {sid} records 'resolved -> {tgt}' but its quest_status is '{st}' (flip the quest to resolved, or downgrade the edge to advanced)")
    for qid, st in qstatus.items():
        if _resolved(st) and qid in session_quest_targets and qid not in resolved_targets:
            warn(f"[resolution-unrecorded] {qid} is resolved but no session records 'resolved -> {qid}' (only weaker edges); mark the closing session edge resolved")
    # --- graph staleness: Data-bearing files newer than _tools/graph.json ---
    gpath = os.path.join(root, "_tools", "graph.json")
    if not os.path.isfile(gpath):
        warn("[graph-stale] _tools/graph.json missing - run _tools/graph_extract.py")
    else:
        gm = os.path.getmtime(gpath)
        stale = [o["rel"] for o in objs if os.path.getmtime(o["path"]) > gm]
        stale += [s["rel"] for s in sessions
                  if os.path.isfile(os.path.join(root, s["rel"])) and os.path.getmtime(os.path.join(root, s["rel"])) > gm]
        for srel in stale:
            err(f"[graph-stale] {srel} is newer than _tools/graph.json - re-run _tools/graph_extract.py")

    print(f"objects parsed: {len(objs)}   unique ids: {len(ids)}\n")
    if errors:
        print(f"## ERRORS ({len(errors)})")
        for e in errors: print("  " + e)
        print()
    if warnings:
        print(f"## WARNINGS ({len(warnings)})")
        for w in warnings: print("  " + w)
        print()
    if not errors and not warnings:
        print("clean - no issues found.")
    print(f"\nSUMMARY: {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

# FILE-END · S0 · 2026-11-29

#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""
threads_due.py - continuity resolver for the campaign.

READ-ONLY on every campaign file. It answers "what should be on my radar right
now?" so a live thread never falls through the floor as the lore grows.

Given the live scene (in-game date / location / who-is-present), it reports:
  1. THREADS DUE NOW  - quests whose typed `triggers` match the current date,
                        location, present NPCs, or a live flag.
  2. LIVE ORPHANS     - quest_status:live quests that carry NEITHER `triggers`
                        NOR `features` edges: the graph cannot surface them.
  3. CANDIDATE LOAD   - the file set the scene touches, walked from graph.json.
  4. GRAPH FRESHNESS  - warns if any tracked .md is newer than graph.json.

Context is auto-detected from state/scene.md (the top yaml block) and _RESUME.md.
Override anything with flags.

Usage:
  python3 _tools/threads_due.py
  python3 _tools/threads_due.py --date "16 January 1001"
  python3 _tools/threads_due.py --at location:greenholt --present npc:sister-yelena
  python3 _tools/threads_due.py --flags bandits-active,festival
  python3 _tools/threads_due.py --json
"""

import os, re, json, sys, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Calendar month order — see _calendar.md. Default: the real-world month names, counted as 12 x 30 days
# (the tools only need ordering). SWAP these (and the month names in _calendar.md) to match your setting's calendar.
MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
MONTH_IDX = {m.lower(): i for i, m in enumerate(MONTHS)}

# Qualifiers in who_is_present that mean "not actually in contact this beat".
OFFPAGE = ("off-page", "offpage", "off page", "returned", "away", "inbound", "elsewhere")

# Edge-class weights for the candidate ranking.
WEIGHT = {p: 3 for p in ("located-at", "location-of", "part-of", "contains",
                          "held-by", "holds", "kept-by", "keeps", "bonded-to")}
WEIGHT.update({p: 2 for p in ("features", "appears-in", "wields", "wielded-by",
                               "member-of", "has-member", "leads", "led-by",
                               "mentor-of", "student-of", "parent-of", "child-of",
                               "ally-of", "rival-of", "opposes", "opposed-by",
                               "given-by", "gave", "made-by", "made")})


DATA_RE = re.compile(r"##\s*Data\b.*?```json\s*(\{.*?\})\s*```", re.S)


# --------------------------------------------------------------------------- #
# loaders
# --------------------------------------------------------------------------- #
def load_quests():
    out = []
    qdir = os.path.join(ROOT, "quests")
    if not os.path.isdir(qdir):
        return out
    for name in sorted(os.listdir(qdir)):
        if not name.startswith("quest-") or not name.endswith(".md"):
            continue
        txt = open(os.path.join(qdir, name), encoding="utf-8").read()
        m = DATA_RE.search(txt)
        if not m:
            continue
        try:
            d = json.loads(m.group(1))
        except Exception:
            continue
        rels = d.get("relationships", []) or []
        out.append({
            "id": d.get("id"), "name": d.get("name"),
            "status": (d.get("quest_status") or d.get("status") or "?"),
            "triggers": d.get("triggers", []) or [],
            "features": [r for r in rels if r.get("type") == "features"],
            "rels": rels,
        })
    return out


def load_graph():
    p = os.path.join(ROOT, "_tools", "graph.json")
    if not os.path.exists(p):
        return None
    g = json.load(open(p, encoding="utf-8"))
    g["_byid"] = {n["id"]: n for n in g["nodes"]}
    return g


def read_first(path):
    try:
        return open(os.path.join(ROOT, path), encoding="utf-8").read()
    except Exception:
        return ""


# --------------------------------------------------------------------------- #
# date helpers
# --------------------------------------------------------------------------- #
def parse_date(s):
    """'15th of January 1001' or '15 January 1001' -> (abs_day, 'pretty') or None."""
    if not s:
        return None
    m = re.search(r"(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?([A-Za-z]+),?\s+(\d{3,4})", s)
    if not m:
        return None
    day, mon, year = int(m.group(1)), m.group(2).lower(), int(m.group(3))
    if mon not in MONTH_IDX:
        return None
    absday = year * 360 + MONTH_IDX[mon] * 30 + day
    return absday, f"{day} {mon.capitalize()} {year}"


# --------------------------------------------------------------------------- #
# context detection
# --------------------------------------------------------------------------- #
def first_yaml_block(text):
    m = re.search(r"```(?:yaml|text)\s*(.*?)```", text, re.S)
    return m.group(1) if m else text


def field(block, key):
    m = re.search(rf"^\s*{key}\s*:\s*(.+)$", block, re.M)
    return m.group(1).strip() if m else ""


def detect_context(graph, args):
    scene = read_first("state/scene.md")
    blk = first_yaml_block(scene)
    resume = read_first("_RESUME.md")

    # date
    date = None
    if args.date:
        date = parse_date(args.date)
    if not date:
        date = parse_date(field(blk, "anchor_date")) or parse_date(field(blk, "time")) or parse_date(resume)
    date_src = "override" if args.date else "scene.md/_RESUME.md"

    # location text
    loc_text = args.at or field(blk, "location") or ""
    loc_src = "override" if args.at else "scene.md"

    # present / off-page npcs
    if args.present:
        present = [x.strip() for x in args.present.split(",") if x.strip()]
        offpage = []
        present_src = "override"
    else:
        present, offpage = detect_present(graph, field(blk, "who_is_present"))
        present_src = "scene.md who_is_present"

    # flags
    if args.flags:
        flags_text = args.flags.replace(",", " ")
    else:
        flags_text = read_first("state/standing_flags.md") + " " + field(blk, "open_threads")
    return {
        "date": date, "date_src": date_src,
        "loc_text": loc_text, "loc_src": loc_src,
        "present": present, "offpage": offpage, "present_src": present_src,
        "flags_text": flags_text.lower(),
    }


def npc_names(graph):
    out = []
    if not graph:
        return out
    for n in graph["nodes"]:
        if n.get("kind") in ("npc", "pc") and n.get("name"):
            out.append((n["name"], n["id"]))
    # longest names first so multi-word names win over a shared first name
    return sorted(out, key=lambda t: -len(t[0]))


def detect_present(graph, who):
    present, offpage = [], []
    if not who:
        return present, offpage
    # strip parentheticals BEFORE qualifier detection -- descriptive noise lives
    # inside parens by convention and must not mark a present NPC off-page.
    who = re.sub(r"\([^)]*\)", " ", who)
    names = npc_names(graph)
    for chunk in re.split(r"[.]", who):
        low = chunk.lower()
        is_off = any(q in low for q in OFFPAGE)
        for name, nid in names:
            if re.search(r"\b" + re.escape(name.lower()) + r"\b", low):
                (offpage if is_off else present).append(nid)
    return _dedupe(present), _dedupe(offpage)


def detect_locations(graph, loc_text):
    """Map the location prose to location ids by name / slug-tail match."""
    ids = []
    if not graph or not loc_text:
        return ids
    low = loc_text.lower()
    for n in graph["nodes"]:
        if n.get("kind") != "location":
            continue
        tail = n["id"].split("/")[-1].replace("-", " ")
        nm = (n.get("name") or "").lower()
        if (nm and re.search(r"\b" + re.escape(nm) + r"\b", low)) or \
           (tail and re.search(r"\b" + re.escape(tail) + r"\b", low)):
            ids.append(n["id"])
    return _dedupe(ids)


def _dedupe(xs):
    seen, out = set(), []
    for x in xs:
        if x not in seen:
            seen.add(x); out.append(x)
    return out


# --------------------------------------------------------------------------- #
# matching
# --------------------------------------------------------------------------- #
def match_triggers(quests, ctx, graph):
    cur_abs = ctx["date"][0] if ctx["date"] else None
    loc_ids = set(detect_locations(graph, ctx["loc_text"]))
    loc_low = ctx["loc_text"].lower()
    present = set(ctx["present"])
    fired = []
    DARK_DONE = ("resolved", "retired", "complete")  # dead quests never fire, even if a stale flag-word lingers
    for q in quests:
        if any(k in (q["status"] or "").lower() for k in DARK_DONE):
            continue
        for t in q["triggers"]:
            on, val = t.get("on"), str(t.get("value", ""))
            fires = t.get("fires", "")
            hit, why = False, ""
            if on == "date":
                td = parse_date(val)
                if td and cur_abs is not None:
                    delta = td[0] - cur_abs
                    if delta == 0:
                        hit, why = True, "DUE TODAY"
                    elif delta < 0:
                        hit, why = True, f"OVERDUE by {-delta}d"
                    elif delta <= 7:
                        hit, why = True, f"in {delta}d"
            elif on == "location":
                tail = val.split("/")[-1].replace("-", " ").lower()
                if val in loc_ids or any(l == val or l.startswith(val + "/") or val.startswith(l + "/") for l in loc_ids) \
                   or (tail and re.search(r"\b" + re.escape(tail) + r"\b", loc_low)):
                    hit, why = True, "at location"
            elif on == "npc-contact":
                if val in present:
                    hit, why = True, "npc present"
            elif on == "flag":
                if re.search(re.escape(val.lower()).replace(r"\-", "[ -]").replace("\\ ", "[ -]"), ctx["flags_text"]):
                    hit, why = True, "flag live"
            if hit:
                fired.append((q, on, val, fires, why))
    return fired


def orphans(quests):
    live = []
    for q in quests:
        st = (q["status"] or "").lower()
        is_live = st.startswith("live")
        dark = any(k in st for k in ("dm-only", "sealed", "resolved", "complete", "dormant"))
        if is_live and not dark and not q["triggers"] and not q["features"]:
            live.append(q)
    return live


def candidate_files(graph, ctx):
    """Candidate set + ranking: each neighbour scored by (edge-class weight,
    last_confirmed recency). Informs the load decision; never replaces it."""
    if not graph:
        return {}, []
    seeds = set(ctx["present"]) | set(ctx["offpage"]) | set(detect_locations(graph, ctx["loc_text"]))
    best = {}
    for e in graph["edges"]:
        for a, b in ((e["source"], e["target"]), (e["target"], e["source"])):
            if a in seeds and b not in seeds:
                w = WEIGHT.get(e["predicate"], 1)
                if w > best.get(b, 0):
                    best[b] = w
    grouped, ranked = {}, []
    def s_num(lc):
        m = re.search(r"S(\d+)", str(lc or ""))
        return int(m.group(1)) if m else 0
    for nid, w in best.items():
        n = graph["_byid"].get(nid)
        if not n:
            continue
        if n.get("kind") == "session":
            continue  # temporal nodes are not scene-render files
        grouped.setdefault(n.get("kind", "?"), []).append((nid, n.get("_path", "")))
        ranked.append((nid, n.get("kind", "?"), w, s_num(n.get("last_confirmed")), n.get("last_confirmed") or "-"))
    for k in grouped:
        grouped[k].sort()
    ranked.sort(key=lambda r: (-r[2], -r[3], r[0]))
    return grouped, ranked


def graph_stale():
    gpath = os.path.join(ROOT, "_tools", "graph.json")
    if not os.path.exists(gpath):
        return ["graph.json missing - run graph_extract.py"]
    gmt = os.path.getmtime(gpath)
    newer = []
    for dp, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "_archive", "_tools") and not d.startswith(".")]
        if os.path.relpath(dp, ROOT).startswith(os.path.join("last_turns", "archive")):
            continue
        for f in files:
            if f.endswith(".md") and not f.startswith("_"):
                fp = os.path.join(dp, f)
                if os.path.getmtime(fp) > gmt:
                    try:
                        if "## Data" in open(fp, encoding="utf-8", errors="replace").read():
                            newer.append(os.path.relpath(fp, ROOT))  # only graph-contributing files
                    except Exception:
                        pass
    return newer


# --------------------------------------------------------------------------- #
# report
# --------------------------------------------------------------------------- #
def watch_clocks():
    """Parse DM_GUIDE.md ## watch-clocks. Reserve-safe: returns COUNTS only.
    Rows look like: | name | 6 | 2/6 | notes |  (segments, then filled/segments)."""
    boards = [("DM_GUIDE.md", "## watch-clocks"), ("_antagonist_roster.md", "## escalation clocks")]
    tracked = 0; filled = 0; near = 0; found = False
    for fname, heading in boards:
        path = os.path.join(ROOT, fname)
        if not os.path.exists(path):
            continue
        text = open(path, encoding="utf-8").read()
        if heading not in text:
            continue
        found = True
        block = text.split(heading, 1)[1].split("\n## ", 1)[0]
        for m in re.finditer(r"\|\s*(\d+)\s*/\s*(\d+)\s*\|", block):
            n, mx = int(m.group(1)), int(m.group(2))
            if mx <= 0: continue
            tracked += 1
            if n >= mx:
                filled += 1
            elif n == mx - 1:
                near += 1
    if not found:
        return None
    return {"tracked": tracked, "filled": filled, "near": near}


def main():
    ap = argparse.ArgumentParser(description="What threads come due in the current scene?")
    ap.add_argument("--date"); ap.add_argument("--at"); ap.add_argument("--present"); ap.add_argument("--flags")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    graph = load_graph()
    quests = load_quests()
    ctx = detect_context(graph, args)
    fired = match_triggers(quests, ctx, graph)
    orph = orphans(quests)
    cands, ranked = candidate_files(graph, ctx)
    stale = graph_stale()
    clocks = watch_clocks()

    if args.json:
        print(json.dumps({
            "context": {k: ctx[k] for k in ("date", "loc_text", "present", "offpage")},
            "due": [{"id": q["id"], "on": on, "value": v, "fires": f, "why": w} for q, on, v, f, w in fired],
            "live_orphans": [q["id"] for q in orph],
            "candidates": {k: [i for i, _ in v] for k, v in cands.items()},
            "candidates_ranked": [{"id": i, "kind": k, "weight": w, "last": lc} for i, k, w, _, lc in ranked],
            "graph_stale": stale,
            "watch_clocks": clocks,
        }, indent=2))
        return

    print("=" * 70)
    print("THREADS DUE - continuity resolver")
    print("=" * 70)
    d = ctx["date"]
    print(f"  date     : {d[1] if d else '(unparsed)'}   [{ctx['date_src']}]")
    print(f"  location : {ctx['loc_text'][:70]}   [{ctx['loc_src']}]")
    print(f"  present  : {', '.join(ctx['present']) or '(no NPCs in contact - party-only scene, or unparsed)'}   [{ctx['present_src']}]")
    if ctx["offpage"]:
        print(f"  off-page : {', '.join(ctx['offpage'])}  (named but not in contact)")
    print()

    if clocks:
        if clocks["filled"] or clocks["near"]:
            print(f"-- WATCH-CLOCKS: {clocks['filled']} FILLED / {clocks['near']} near-full (of {clocks['tracked']}) " + "-" * 12)
            print("  READ the boards BEFORE the open - DM_GUIDE.md ## watch-clocks and")
            print("  _antagonist_roster.md ## escalation clocks - fire-or-rehold per each board's FIRE RULE.")
        else:
            print(f"-- watch-clocks: {clocks['tracked']} tracked, none due - board glance still owed at boot --")
        print()

    print(f"-- THREADS DUE NOW ({len(fired)}) " + "-" * 40)
    if fired:
        for q, on, val, fires, why in fired:
            print(f"  [{why:<13}] {q['id']:<26} ({on}: {val})")
            if fires:
                print(f"                  -> {fires}")
    else:
        print("  (nothing triggered for this scene)")
    print()

    print(f"-- LIVE ORPHANS - wire these ({len(orph)}) " + "-" * 30)
    if orph:
        print("  live quests with no triggers AND no graph edges (invisible to the engine):")
        for q in orph:
            print(f"    - {q['id']:<26} {q['name']}")
    else:
        print("  (none - every live quest is reachable)")
    print()

    print("-- CANDIDATE LOAD SET - ranked (graph neighbours of the scene) " + "-" * 8)
    if ranked:
        print("  (weight 3 spatial/possession/bond - 2 social/story - 1 generic; then last_confirmed)")
        for nid, kind, w, _, lc in ranked[:15]:
            print(f"  [w{w} {lc:>10}] {kind:<9} {nid}")
        if len(ranked) > 15:
            tail = ", ".join(f"{k} {len(v)}" for k, v in sorted(cands.items()))
            print(f"  (+{len(ranked) - 15} more - by kind: {tail})")
    else:
        print("  (no scene entities resolved to graph ids - try --present / --at)")
    print()

    if stale:
        print("-- GRAPH STALE " + "-" * 53)
        print(f"  {len(stale)} Data-bearing .md newer than graph.json - re-run: python3 _tools/graph_extract.py")
        for f in stale[:8]:
            print(f"    - {f}")
    else:
        print("-- graph fresh --")


if __name__ == "__main__":
    main()
# FILE-END · S0 · 2026-11-29

#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""
quest_audit.py - is each quest actually FIRING?

The quest files do not list the sessions they appeared in; that history lives on
the session side (each sessions/s{N}_brief.md ## Data declares advanced/featured/
resolved/introduced edges to the quests it touched). The graph assembles those.
This tool reads the graph + the quest files and reports, per quest:
  - its status,
  - the LAST session that touched it (from session->quest graph edges),
  - sessions-since (vs the current session),
  - its hand-stamped last_confirmed (cross-check),
and FLAGS live quests that look stale (not fired in >= --stale sessions) or have
NO session edges at all (never fired / not wired), or no NEXT-beat seed.

Usage:  python3 _tools/quest_audit.py [--stale 5]
Read-only. Run after graph_extract.py so the graph is fresh.
"""
import json, re, glob, argparse, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def sint(s):
    m = re.search(r'(\d+)', str(s))
    return int(m.group(1)) if m else None

def current_session():
    try:
        t = open(os.path.join(ROOT, "state/scene.md"), encoding="utf-8", errors="replace").read()
        m = re.search(r'scene_now:\s*\**\s*S(\d{1,3})', t)
        if m: return int(m.group(1))
    except Exception: pass
    nums = [int(re.search(r's(\d+)_brief', f).group(1)) for f in glob.glob(os.path.join(ROOT,"sessions/s*_brief.md"))]
    return (max(nums)+1) if nums else 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stale", type=int, default=5, help="flag live quests not fired in >= N sessions")
    args = ap.parse_args()

    gpath = os.path.join(ROOT, "_tools/graph.json")
    edges = []
    if os.path.isfile(gpath):
        g = json.load(open(gpath, encoding="utf-8"))
        edges = g["edges"] if isinstance(g, dict) and "edges" in g else []

    fired = {}   # quest-id -> set of session numbers
    for e in edges:
        s, d = str(e.get("source","")), str(e.get("target",""))
        if s.startswith("session:") and d.startswith("quest:"):
            fired.setdefault(d, set()).add(sint(s))

    quests = {}
    for f in glob.glob(os.path.join(ROOT, "quests/quest-*.md")):
        t = open(f, encoding="utf-8").read()
        m = re.search(r'```json(.*?)```', t, re.S)
        if not m: continue
        try: d = json.loads(m.group(1))
        except Exception: continue
        has_next = ("NEXT BEAT" in t) or ("NEXT (player-safe)" in t)
        quests[d["id"]] = (d.get("quest_status","?"), d.get("last_confirmed"), has_next)

    cur = current_session() or 0
    ACTIVE = ("live", "long-range", "watch")
    rows = []
    for qid, (status, lc, has_next) in quests.items():
        last = max((n for n in fired.get(qid, set()) if n), default=None)
        since = (cur - last) if last else None
        rows.append((qid, status, last, since, lc, has_next))

    def is_active(st): return any(st.startswith(a) for a in ACTIVE)
    active = [r for r in rows if is_active(r[1])]
    done   = [r for r in rows if not is_active(r[1])]
    active.sort(key=lambda r: (r[2] is not None, r[2] if r[2] else 0))

    print("=" * 70)
    print(f"QUEST FIRING AUDIT   (current session ~S{cur};  stale threshold = {args.stale})")
    print("=" * 70)
    stale, never, no_next = [], [], []
    print("\n-- ACTIVE quests (live / long-range / watch) -------------------")
    print(f"  {'quest':32} {'status':14} {'last-fired':10} {'since':5} stamp")
    for qid, status, last, since, lc, has_next in active:
        lf = f"S{last}" if last else "NEVER"
        sc = str(since) if since is not None else "-"
        flag = ""
        if last is None: flag = "  <== NO SESSION EDGES (never fired / not wired)"; never.append(qid)
        elif since >= args.stale: flag = f"  <== STALE ({since} sessions)"; stale.append(qid)
        if not has_next: flag += "  [no NEXT-beat seed]"; no_next.append(qid)
        print(f"  {qid:32} {status:14} {lf:10} {sc:5} {lc or '-'}{flag}")

    print("\n-- DONE / SEALED (excluded from staleness) ---------------------")
    for qid, status, last, since, lc, has_next in sorted(done):
        lf = f"S{last}" if last else "-"
        print(f"  {qid:32} {status:18} last-fired {lf}")

    print("\n-- SUMMARY ----------------------------------------------------")
    print(f"  active quests : {len(active)}")
    print(f"  STALE (>= {args.stale} since) : {len(stale)}  {stale}")
    print(f"  never-fired   : {len(never)}  {never}")
    print(f"  no NEXT-beat seed (forward-state owed) : {len(no_next)}  {no_next}")
    print("  note: 'last-fired' = newest session->quest edge in the graph; refresh with graph_extract.py.")

if __name__ == "__main__":
    main()
# FILE-END · S0 · 2026-11-29

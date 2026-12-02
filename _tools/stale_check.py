#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""stale_check.py - which object files have fallen behind the play record.

The player's ruling: a sweep for stale files, run at every close.

An object (npc, location, faction, item, quest, pc, creature) is STALE when a
session brief FEATURES it (a `featured` edge in that brief's ## Data block)
later than the object's own `last_confirmed` session. The fix is never made by
this tool: open the file, bring prose AND ## Data in line with the record
(sessions, sheets, inventory, open calls), and set `last_confirmed` to the
session you checked it against.

Reads `_tools/graph.json` (run `python3 _tools/graph_extract.py` first if any
## Data block changed - or pass --refresh).

  python3 _tools/stale_check.py                 # all stale objects, worst gap first
  python3 _tools/stale_check.py --kind npc      # one kind
  python3 _tools/stale_check.py --since 70      # only objects featured in S70 or later
  python3 _tools/stale_check.py --min-gap 3     # only gaps of 3+ sessions
  python3 _tools/stale_check.py --json          # machine-readable
  python3 _tools/stale_check.py --strict        # exit 1 if anything is stale
"""
import argparse, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ("npc", "location", "faction", "item", "quest", "pc", "creature")
SNUM = re.compile(r"S(\d+)")
END = re.compile(r"FILE-END\s*·\s*S?(\d+)")


def snum(v):
    if v is None:
        return None
    m = SNUM.search(str(v))
    return int(m.group(1)) if m else None


def last_write(path):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            tail = f.read()[-300:]
    except OSError:
        return None
    m = END.search(tail)
    return int(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kind", choices=KINDS)
    ap.add_argument("--since", type=int, default=0, help="only objects last featured at or after this session")
    ap.add_argument("--min-gap", type=int, default=1)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--refresh", action="store_true", help="re-run graph_extract.py first")
    a = ap.parse_args()

    if a.refresh:
        subprocess.run([sys.executable, os.path.join(ROOT, "_tools", "graph_extract.py")],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    with open(os.path.join(ROOT, "_tools", "graph.json"), encoding="utf-8") as f:
        g = json.load(f)

    nodes = {n["id"]: n for n in g["nodes"]}
    sess = {n["id"]: n.get("number") for n in nodes.values() if n.get("kind") == "session"}
    featured = {}
    for e in g["edges"]:
        if e.get("predicate") == "featured" and e.get("source") in sess:
            num = sess[e["source"]]
            if isinstance(num, int):
                t = e.get("target")
                featured.setdefault(t, []).append(num)

    rows = []
    for oid, nums in featured.items():
        n = nodes.get(oid)
        if not n or n.get("kind") not in KINDS:
            continue
        if a.kind and n["kind"] != a.kind:
            continue
        last_feat = max(nums)
        if last_feat < a.since:
            continue
        lc = snum(n.get("last_confirmed"))
        gap = last_feat - (lc if lc is not None else 0)
        if lc is not None and gap < a.min_gap:
            continue
        rows.append({
            "id": oid, "kind": n["kind"], "file": n.get("_path"),
            "last_confirmed": n.get("last_confirmed"), "last_featured": last_feat,
            "times_featured_since": sum(1 for x in nums if lc is None or x > lc),
            "last_write": last_write(n.get("_path") or ""),
            "gap": gap if lc is not None else None,
        })
    rows.sort(key=lambda r: (r["gap"] is not None, -(r["gap"] or 0), r["id"]))
    rows.sort(key=lambda r: -(r["gap"] if r["gap"] is not None else 10**6))

    if a.json:
        print(json.dumps(rows, indent=1, ensure_ascii=False))
    else:
        if not rows:
            print("STALE CHECK: clean - every featured object is confirmed at or after its last featured session.")
        else:
            print(f"STALE CHECK: {len(rows)} object(s) featured in play after their last_confirmed.")
            print(f"{'gap':>4}  {'confirmed':>9}  {'featured':>8}  {'written':>7}  id  (file)")
            for r in rows:
                gap = "none" if r["gap"] is None else str(r["gap"])
                lw = "-" if r["last_write"] is None else f"S{r['last_write']}"
                print(f"{gap:>4}  {str(r['last_confirmed']):>9}  {'S'+str(r['last_featured']):>8}  {lw:>7}  {r['id']}  ({r['file']})")
            print("Fix: bring each file's prose and ## Data in line with the record, then set last_confirmed.")
    return 1 if (a.strict and rows) else 0


if __name__ == "__main__":
    sys.exit(main())
# FILE-END · S0 · 2026-11-29

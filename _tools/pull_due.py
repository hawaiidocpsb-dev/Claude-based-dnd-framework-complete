#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""
pull_due.py - the OUTBOX reporter for the campaign (the pull engine, READ-ONLY).

threads_due.py answers "what is near the party?" (the INBOX - within reach where
they already stand). This tool answers the opposite: "what should reach TOWARD
the party?" (the OUTBOX - the quiet/owed/ticking threads the WORLD could bring to
them on its own initiative).

It invents nothing. It surfaces signals already in the files and groups them as
pull-candidates, per the design-of-record (see DM_GUIDE.md ## PULL-ENGINE):

  RULES
    1. quiet floor : a live thread must sit cold >= 8 sessions before it may reach (--floor).
    2. budget      : NO MORE THAN ONE pull per session (a ceiling, never a quota; often zero;
                     never planned ahead); natural-arc always wins.
    3. register    : a town/downtime beat takes a letter/messenger/rumor; in the wilds or
                     mid-dungeon a pull is rarer and must be plausible (your judgement).
    4. pre-written : a quest may carry an optional `pull` block (a pinned arrival); else the
                     candidate is derived automatically from owed/quiet/clock and improvised.
    5. decline K=3 : after the party passes the same offer 3x, the close asks keep-or-release.
    6. proactive   : when the party actively goes LOOKING for work, that OPENS the gate -
                     deliver one LIVE-cold thread regardless of register.
    7. staleness   : a LIVE thread cold >= 12 sessions actively presses (OVERDUE). Watches +
                     long-range/banked are EXEMPT - they move on their own gravity.

  FUEL SOURCES
    - QUIET  : live/long-range/watch quests cold >= floor sessions (graph session->quest edges)
    - OWED   : promises/errands/banked items parsed from state/standing_flags.md (player-facing)
    - CLOCKS : filled watch-clocks (COUNTS ONLY - values are DM-reserve)
    - PINNED : quests carrying an explicit `pull` block whose `when` looks met

  NEVER PULL (firewall - printed so it is visibly intact)
    - sealed / dm-only antagonist threads, and any thread the table has marked private
    - anything not active (resolved/complete/retired/dormant)

DM-only output. READ-ONLY on every file. Run after graph_extract.py so last-fired is fresh.

Usage:
  python3 _tools/pull_due.py
  python3 _tools/pull_due.py --floor 8
  python3 _tools/pull_due.py --json
"""
import os, re, json, glob, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Curated exclusions. Populate as the campaign grows: list here the quest ids of
# any private/relationship threads and any sealed antagonist threads the engine
# must never improvise a pull onto. (Sealed quests are also excluded by status.)
PRIVATE  = set()       # personal/relationship threads the table keeps off the pull-engine
FIREWALL = set()       # sealed antagonist threads (also caught by status)
EXCLUDE  = PRIVATE | FIREWALL
ACTIVE   = ("live", "long-range", "watch")

def sint(s):
    m = re.search(r'(\d+)', str(s)); return int(m.group(1)) if m else None

def read(path):
    try: return open(os.path.join(ROOT, path), encoding="utf-8", errors="replace").read()
    except Exception: return ""

def current_session():
    m = re.search(r'scene_now:\s*\**\s*S(\d{1,3})', read("state/scene.md"))
    if m: return int(m.group(1))
    nums = [int(re.search(r's(\d+)_brief', f).group(1)) for f in glob.glob(os.path.join(ROOT, "sessions/s*_brief.md"))]
    return (max(nums) + 1) if nums else 0

def load_quests():
    out = {}
    for f in glob.glob(os.path.join(ROOT, "quests/quest-*.md")):
        t = open(f, encoding="utf-8").read()
        m = re.search(r'##\s*Data\b.*?```json\s*(\{.*?\})\s*```', t, re.S)
        if not m: continue
        try: d = json.loads(m.group(1))
        except Exception: continue
        if d.get("id"): out[d["id"]] = d
    return out

def last_fired(quests):
    """newest session number touching each quest, from graph session->quest edges."""
    fired = {}
    try:
        g = json.load(open(os.path.join(ROOT, "_tools/graph.json"), encoding="utf-8"))
    except Exception:
        return fired
    for e in g.get("edges", []):
        s, d = str(e.get("source", "")), str(e.get("target", ""))
        if s.startswith("session:") and d.startswith("quest:"):
            fired.setdefault(d, set()).add(sint(s))
    return {q: max((n for n in ns if n), default=None) for q, ns in fired.items()}

def detect_register():
    """heuristic: town / wilds / transit right now? drives the gate annotation."""
    scene = read("state/scene.md")
    loc = ""
    m = re.search(r'^\s*location:\s*(.+)$', scene, re.M)
    if m: loc = m.group(1).lower()
    hay = loc + " " + (scene + " " + read("_RESUME.md")).lower()[:800]
    if any(k in hay for k in ("town", "village", "city", "inn", "tavern", "market", "castle",
                              "temple", "guild", "downtime", "settlement", "hamlet", "stronghold")):
        return "town"
    if any(k in hay for k in ("dungeon", "ruin", "cave", "wilds", "wilderness", "forest", "wood",
                              "mountain", "swamp", "underdark", "crypt", "lair")):
        return "wilds"
    if any(k in hay for k in ("road", "trail", "on the march", "traveling", "travelling", "wagon", "ship", "at sea")):
        return "transit"
    return "unknown"

def owed_lines():
    """The world's to-do list: every OPEN row of state/open_calls.md.
    (It used to scrape any line containing 'owed'/'promised' out of
    state/standing_flags.md, which fed 66 lines into the outbox at every boot -
    nearly all of them long settled: a bargain already paid, a promised fee
    already lapsed. open_calls.md is the only list with a DONE stamp.)"""
    res = []
    txt = read("state/open_calls.md")
    if "## OPEN" not in txt:
        return res
    sec = txt.split("## OPEN", 1)[1].split("## DONE", 1)[0]
    for ln in sec.splitlines():
        if ln.startswith("| C-"):
            c = [x.strip() for x in ln.strip().strip("|").split("|")]
            if len(c) >= 4:
                res.append(("%s [%s] %s" % (c[0], c[3].replace("*", ""), re.sub(r"\*\*|\*", "", c[2])))[:140])
    return res

def watch_clocks():
    """counts only - values are DM-reserve. mirror of threads_due.watch_clocks()."""
    boards = [("DM_GUIDE.md", "## watch-clocks"), ("_antagonist_roster.md", "## escalation clocks")]
    tracked = filled = near = 0; found = False
    for fname, heading in boards:
        text = read(fname)
        if heading not in text: continue
        found = True
        block = text.split(heading, 1)[1].split("\n## ", 1)[0]
        for m in re.finditer(r"\|\s*(\d+)\s*/\s*(\d+)\s*\|", block):
            n, mx = int(m.group(1)), int(m.group(2))
            if mx <= 0: continue
            tracked += 1
            if n >= mx: filled += 1
            elif n == mx - 1: near += 1
    return {"tracked": tracked, "filled": filled, "near": near} if found else None

def pin_met(when, since, clocks):
    if not when: return None
    w = str(when).lower()
    if w.startswith("stale"):
        n = sint(w); return (since is not None and n is not None and since >= n)
    if w.startswith("clock"): return bool(clocks and clocks["filled"])
    if w == "owed": return True
    return None  # flag:X / other -> unknown to this read-only view

def main():
    ap = argparse.ArgumentParser(description="The OUTBOX: what the world could bring to the party.")
    ap.add_argument("--floor", type=int, default=8, help="quiet floor: cold >= N sessions to be eligible")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    quests = load_quests()
    lf  = last_fired(quests)
    cur = current_session() or 0
    reg = detect_register()
    owed = owed_lines()
    clocks = watch_clocks()

    quiet, pinned = [], []
    for qid, d in quests.items():
        status = (d.get("quest_status") or d.get("status") or "?").lower()
        active = any(status.startswith(a) for a in ACTIVE)
        last = lf.get(qid)
        since = (cur - last) if last else None
        excluded = (qid in EXCLUDE) or (not active) or status.startswith("sealed") or status.startswith("dm-only")
        for pr in (d.get("pull") or []):
            if isinstance(pr, dict):
                pinned.append((qid, pr, pin_met(pr.get("when"), since, clocks), excluded))
        if excluded:
            continue
        if last is None or (since is not None and since >= args.floor):
            quiet.append((qid, d.get("name", ""), status, last, since))
    quiet.sort(key=lambda r: (r[3] is not None, r[3] if r[3] else 0))

    def _base(s):
        w = (s or "").strip().split()
        return w[0].lower() if w else ""
    STALE_PRESS = 12
    pressing = [r for r in quiet if _base(r[2]) == "live"]
    shelf    = [r for r in quiet if _base(r[2]) in ("watch", "long-range")]

    if args.json:
        print(json.dumps({
            "current_session": cur, "register": reg, "floor": args.floor,
            "quiet": [{"id": q, "name": n, "status": s, "last": l, "since": sc} for q, n, s, l, sc in quiet],
            "owed": owed, "clocks": clocks,
            "pinned": [{"id": q, "pull": pr, "when_met": m, "excluded": x} for q, pr, m, x in pinned],
            "excluded": sorted(EXCLUDE),
        }, indent=2)); return

    GATE = {
        "town":    "Party is in TOWN/downtime -> a pull can land now (letter / messenger / rumor / arrival), if the moment is right.",
        "wilds":   "Party is in the WILDS/a dungeon -> a pull is RARE and must be plausible (a tracker, a pursuing force, an omen) - your call.",
        "transit": "Party is in TRANSIT -> a pull can meet them on the way (a rider, news at a waystop, an ambush).",
        "unknown": "register unread -> confirm from state/scene.md before delivering.",
    }
    print("=" * 72)
    print("PULL-DUE - the OUTBOX (what the world could bring to the party)   [DM-only]")
    print("=" * 72)
    print(f"  current  : ~S{cur}     quiet-floor: cold >= {args.floor} sessions")
    print(f"  register : {reg}")
    print(f"             {GATE[reg]}")
    print()
    print("  BUDGET: NO MORE THAN ONE this session (a ceiling, not a quota; often zero; never planned ahead).")
    print("          Natural-arc wins; if play already moved a cold thread, spend nothing. (Decline K=3 is")
    print("          tracked at the close-step, not in this read-only view.)")
    print()

    print(f"-- LIVE & COLD - the world OWES these (pressing) ({len(pressing)}) " + "-" * 10)
    print("   PROACTIVE GREEN-LIGHT: if the party goes looking for work this session, deliver ONE")
    print("   of these regardless of register - their asking opens the gate (rule 6).")
    if pressing:
        for qid, name, status, last, since in pressing:
            lfs = f"S{last}" if last else "NEVER"
            sc  = f"{since}" if since is not None else "-"
            overdue = (last is None) or (since is not None and since >= STALE_PRESS)
            flag = "   <== OVERDUE, actively pressing (rule 7)" if overdue else ""
            print(f"  {qid:30} {status:14} last {lfs:6} cold {sc:>4}   {name[:24]}{flag}")
    else:
        print("  (nothing live past the floor - the live board is warm)")
    print()

    print(f"-- ON THE SHELF - watched / banked; move on their own gravity, NOT pressed ({len(shelf)}) " + "-" * 3)
    if shelf:
        for qid, name, status, last, since in shelf:
            lfs = f"S{last}" if last else "NEVER"
            print(f"  {qid:30} {status:26} last {lfs:6} (surfaces on its own trigger)")
    else:
        print("  (none)")
    print()

    print(f"-- OWED / PROMISED / BANKED (the world's to-do list) ({len(owed)}) " + "-" * 8)
    if owed:
        for s in owed: print(f"  - {s}")
    else:
        print("  (no OPEN rows in state/open_calls.md)")
    print()

    print("-- CLOCKS (counts only; values DM-reserve) " + "-" * 28)
    if clocks:
        print(f"  tracked {clocks['tracked']} | FILLED {clocks['filled']} | near-full {clocks['near']}")
        if clocks["filled"]:
            print("  a FILLED clock is a pull by definition -> read the board, convert per its FIRE RULE.")
    else:
        print("  (no clock board found)")
    print()

    print(f"-- PINNED pulls (explicit `pull` block) ({len(pinned)}) " + "-" * 24)
    if pinned:
        for qid, pr, met, excl in pinned:
            tag = "EXCLUDED" if excl else ("WHEN-MET" if met else ("when-open" if met is None else "not-yet"))
            print(f"  [{tag:9}] {qid:26} via {pr.get('vector','?')} from {pr.get('from','?')}: {str(pr.get('why',''))[:48]}")
    else:
        print("  (none pinned yet - add `pull` blocks to the few quests that earn one)")
    print()

    print("-- NEVER PULL (firewall - shown so it is visibly intact) " + "-" * 14)
    print(f"  private  : {', '.join(sorted(PRIVATE)) or '(none registered)'}")
    print(f"  firewall : {', '.join(sorted(FIREWALL)) or '(none registered)'}  (sealed/dm-only also excluded by status)")
    print()
    print("  NOTE: everything above is FUEL, not a mandate. Pick <=1, rooted + ripe, register-")
    print("        gated, natural-arc-first. This view changes nothing; it only shows the outbox.")

if __name__ == "__main__":
    main()
# FILE-END · S0 · 2026-11-29

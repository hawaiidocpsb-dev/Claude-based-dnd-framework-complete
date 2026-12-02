#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""
rotation_audit.py - are the object files rotating their on-page session-logs?

Object files (pc / npc / quest / location / item / faction / ability / creature
/ race) accrete "## S{N} ..." on-page log-sections over time. The rotation rule:
keep ~6 live, roll older logs to a sibling <file>_history.md. When that lapses, a
LIVE file you load in play drags its whole history every time it loads. This
read-only check counts the log-sections per object file and flags any over budget.

Usage:  python3 _tools/rotation_audit.py [--budget 8]
Read-only. Advisory (judgment call, not a hard gate).
"""
import re, glob, argparse, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = ["pc", "npc", "quests", "locations", "items", "factions", "abilities", "creatures", "races"]
LOG = re.compile(r'^## S\d+', re.M)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=int, default=8,
                    help="flag files with more than N on-page log-sections (rule ~6 + tolerance)")
    args = ap.parse_args()

    rows = []
    for d in DIRS:
        for f in glob.glob(os.path.join(ROOT, d, "**", "*.md"), recursive=True):
            b = os.path.basename(f)
            if b.endswith("_history.md") or b.startswith("_"):
                continue
            t = open(f, encoding="utf-8", errors="replace").read()
            n = len(LOG.findall(t))
            if n:
                rows.append((n, os.path.relpath(f, ROOT)))
    rows.sort(reverse=True)
    over = [(n, f) for n, f in rows if n > args.budget]

    print("=" * 64)
    print(f"ROTATION AUDIT  (on-page log-sections per object; budget = {args.budget})")
    print("=" * 64)
    if over:
        print(f"\n-- OVER BUDGET ({len(over)}) -- roll older logs to <file>_history.md --")
        for n, f in over:
            print(f"  {n:3}  {f}")
    else:
        print("\n  all object files within log-budget.")
    print(f"\nSUMMARY: {len(over)} over-budget (of {len(rows)} object files carrying logs).")

if __name__ == "__main__":
    main()
# FILE-END · S0 · 2026-11-29

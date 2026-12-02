#!/usr/bin/env python3
# FILE-START · S0 · 2026-11-29
"""
sentinel_scan.py - mechanical backstop for the pre-send structural sentinels.

Runs against a draft (a file via --draft, or stdin):
  A) session-number scan in narration       (CLAUDE.md sentinel-12)
  B) DM-reserve literal-tag + watch-list scan (CLAUDE.md sentinel-13)
  C) overused-phrase scan                     (advisory; _overused_phrases.md)

Reads the sealed terms from _reserve_watchlist.md and _antagonist_roster.md and the
phrase list from _overused_phrases.md (both between [WATCHLIST-START] /
[WATCHLIST-END] markers) so the scans are always current.

Usage:
  python3 skills/sentinel/scripts/sentinel_scan.py --draft draft.txt --workspace .
  cat draft.txt | python3 skills/sentinel/scripts/sentinel_scan.py --workspace .
Exit 0 if clean, 1 if any hit (Sentinel A or B). Sentinel C is advisory and does not set the exit code.
"""
import argparse, os, re, sys

RESERVE_TAGS = ["[DM-RESERVE", "## ADDENDUM SESSION", "RELEASED-S", "[SECRET"]
SNUM = re.compile(r"\bS\d+(?:\.\d+)?\b")

def read(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except Exception:
        return ""

def watchlist(text):
    """pull lines between [WATCHLIST-START] and [WATCHLIST-END], minus placeholders."""
    m = re.search(r"\[WATCHLIST-START\](.*?)\[WATCHLIST-END\]", text, re.S)
    if not m:
        return []
    out = []
    for ln in m.group(1).splitlines():
        s = ln.strip().lstrip("-* ").strip()
        if not s or s.startswith("*(") or s.startswith("("):
            continue
        out.append(s)
    return out

def is_exempt(line):
    """narration-exempt: turn-headers, OOC asterisk lines, [OOC: ...] notes."""
    s = line.strip()
    if not s:
        return True
    if s.startswith("[") or s.startswith("#") or s.startswith(">"):
        return True  # headers / tickers / OOC brackets / blockquotes
    if s.startswith("*") and s.endswith("*"):
        return True  # whole-line OOC aside
    return False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft")
    ap.add_argument("--workspace", default=".")
    args = ap.parse_args()

    draft = read(args.draft) if args.draft else sys.stdin.read()
    ws = args.workspace
    hits = 0

    # --- Sentinel A: session-numbers in narration ---
    a_hits = []
    for i, line in enumerate(draft.splitlines(), 1):
        if is_exempt(line):
            continue
        for m in SNUM.finditer(line):
            a_hits.append((i, m.group(0)))
    if a_hits:
        hits += len(a_hits)
        print(f"[SENTINEL A] FAIL - session-number(s) in narration ({len(a_hits)}):")
        for ln, tok in a_hits[:20]:
            print(f"    line {ln}: {tok}  -> rewrite by feel-or-content")
    else:
        print("[SENTINEL A] OK - no session-numbers in narration prose")

    # --- Sentinel B: reserve tags + sealed watch-list ---
    b_hits = []
    for tag in RESERVE_TAGS:
        if tag in draft:
            b_hits.append(tag)
    wl = watchlist(read(os.path.join(ws, "_antagonist_roster.md"))) + watchlist(read(os.path.join(ws, "_reserve_watchlist.md")))  # both lists
    for name in wl:
        if re.search(r"\b" + re.escape(name) + r"\b", draft):
            b_hits.append(f"watch-list: {name}")
    if b_hits:
        hits += len(b_hits)
        print(f"[SENTINEL B] FAIL - reserve/sealed string(s) in chat-bound text ({len(b_hits)}):")
        for h in b_hits:
            # do NOT echo the surrounding text - the context is the leak
            print(f"    hit: {h.split(':')[0] if h.startswith('watch') else h}")
        print("    -> STOP. Name only WHAT and WHERE, never CONTENT.")
    else:
        print("[SENTINEL B] OK - no reserve tags or sealed names in the draft")

    # --- Sentinel C: overused phrases (advisory) ---
    phrases = watchlist(read(os.path.join(ws, "_overused_phrases.md")))
    c_hits = [p for p in phrases if p.lower() in draft.lower()]
    if c_hits:
        print(f"[SENTINEL C] advisory - watched phrase(s) present ({len(c_hits)}): {c_hits}")
        print("    -> is this the one moment that needs it? else reach for a fresher image.")
    else:
        print("[SENTINEL C] OK - no watched overused phrases")

    print()
    if hits:
        print(f"RESULT: {hits} structural hit(s) - FIX before send.")
        sys.exit(1)
    print("RESULT: clean - [sentinels OK]")

if __name__ == "__main__":
    main()
# FILE-END · S0 · 2026-11-29

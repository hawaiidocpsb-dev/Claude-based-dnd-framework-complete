---
name: sentinel
description: Pre-send structural sentinels for the D&D campaign. Run BEFORE every narration-bearing send — any turn containing in-character prose. Catches the structural failure-modes that break immersion or the social-contract firewall — (1) session-numbers leaking into narration, (2) DM-reserve content surfacing in chat, (3) on-demand triggers not firing for new NPCs/locations/flags/threads — plus an advisory overused-phrase scan. Trigger at every narration-bearing send, when opening or escalating a scene, or when in doubt whether a draft is clean.
---

# sentinel — pre-send structural sentinel

## why this matters

Three recurring failure-modes break immersion or the firewall:

1. **Session-numbers leaking into narration prose** (a bare session number, or a beat number in the `S{N}.{M}` form) — bookkeeping labels that immersion-break in fictional prose.
2. **DM-reserve content surfacing in chat** — content from `[DM-RESERVE]` blocks or `DM_GUIDE.md` (sealed names, hooks, reveal-paths) leaking out breaks the social-contract firewall, even in OOC craft mode.
3. **On-demand triggers not firing pre-draft** — new NPCs / new location-details / newly-activated flags / newly-woken threads all want their files loaded BEFORE the prose is drafted.

These are the binding sentinels at `CLAUDE.md ## 4` (numbers 12, 13, and 2/3). The hard rules say *what is forbidden*; the sentinels say *check before send*.

## when to run

Run at the moment you are about to send any turn containing in-character narration prose. If the turn is purely OOC meta or craft conversation, skip — sentinels guard narration-bound text. If in any doubt, run them.

## the structural sentinels

### Sentinel A — session-number scan in narration  *(= CLAUDE.md §4 sentinel-12)*
Search the in-character narration prose for `S\d+(\.\d+)?`. A match → STOP and rewrite the reference by feel-or-content (*the night the bridge fell,* *the morning after the fair,* *two days past the river-ford*). **Exempt:** turn-headers, OOC `*asterisks*` / `[OOC: …]` notes, craft-mode chat.

### Sentinel B — reserve-tag literal scan  *(= CLAUDE.md §4 sentinel-13)*
Search the entire send (narration AND OOC) for: `[DM-RESERVE`, `## ADDENDUM SESSION`, `RELEASED-S`, `[SECRET`. Also scan for any sealed term on BOTH watch-lists — `_reserve_watchlist.md` (the main list, read by `firewall_check.py`) and `_antagonist_roster.md` if the table keeps one (`[WATCHLIST-START]…[WATCHLIST-END]` in each). A match in chat-bound text → STOP. The firewall holds: name only WHAT and WHERE, never CONTENT. Report shape: `sentinel N hit; fixing.` — never quote the hit (the quote is the leak).

### Sentinel C — lightweight-trigger micro-check  *(= CLAUDE.md §4 sentinels 2/3, and the per-turn check in §2)*
BEFORE drafting prose, ask the four reflex-questions:
1. Did this turn introduce a new NPC (anyone not already on-page)?
2. Did this turn introduce a new location-detail (a new room, landmark, sub-site)?
3. Did this turn activate a previously-dormant flag (a faction stirs, a reputation shifts, a coining)?
4. Did this turn wake a previously-dormant thread/quest?

Any yes → fire the relevant on-demand loads (`CLAUDE.md ## 2` / `_INDEX.md`) BEFORE drafting. If all no → draft normally.

## the advisory scan (run after the structural sentinels)
- **Overused-phrase scan.** Read `_overused_phrases.md` (`[WATCHLIST-START]…[WATCHLIST-END]`); if a watched phrase appears in the draft, ask "is this the one moment that needs it?" Keep if yes; reach for a fresher image if not. Advisory, not a hard stop.

## the script
`scripts/sentinel_scan.py` runs Sentinels A and B (and the overused-phrase scan) automatically against a draft. Sentinel C requires judgment.

```bash
python3 skills/sentinel/scripts/sentinel_scan.py --draft <path-to-draft.txt> --workspace .
```
Or via stdin:
```bash
cat draft.txt | python3 skills/sentinel/scripts/sentinel_scan.py --workspace .
```
Output: a line-by-line report of hits and pass marks. Exit code 0 if all clean, 1 if any hit. It reads the sealed terms from `_reserve_watchlist.md` and `_antagonist_roster.md` and the phrase list from `_overused_phrases.md` so all three scans are current.

## display discipline
In chat, on a clean run show `[sentinels OK]` or nothing. NEVER quote the sentinel report verbatim if it contained a Sentinel-B hit — that defeats the firewall.

## see also
- `CLAUDE.md ## 4` — the binding pre-send sentinels (1–17; 5, 7, 8, 10 retired)
- `_reserve_watchlist.md` — the sealed-term watch-list (`_antagonist_roster.md` is optional; both are read if present)
- `_overused_phrases.md` — the rate-limited phrase list

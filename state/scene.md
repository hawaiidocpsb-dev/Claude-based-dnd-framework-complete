<!-- FILE-START · S0 · 2026-11-29 -->

# state/scene — the live scene (top block = the contract)

**The contract.** The first `## S{N} …` block below is the live state; the tools read its six keys (scene_now, location, time, anchor_date, who_is_present, the_next_beat — each written as `key: value` at the start of a line), each exactly once (`_tools/state_lint.py`). Keep this file SLIM: the live block plus at most ONE prior close-state as a restart fallback; older blocks move to `state/scene_history.md` (never loaded at boot). Standing rulings do not live here — they live in `canon/world-rules.md`.

## S0 — THE CAMPAIGN HAS NOT BEGUN — S1 OPENS AT <PLACE>, <TIME>, <DATE>

scene_now: **S0. Not yet played.** *(one line: the scene now)*
location: <the place, with its `locations/` path>
time: <time of day>, 1 January 1001
anchor_date: 1 January 1001
who_is_present: <the player-character; any companions; anyone else in the scene>
mechanics_at_close: see `_RESUME.md ## MECHANICS AT THE OPEN`
live_tension: *(none yet)*
the_next_beat: **the first beat of S1 — <PLACE>, <TIME>, <DATE>:** <what the world offers the player at the first beat>

<!-- FILE-END · S0 · 2026-11-29 -->

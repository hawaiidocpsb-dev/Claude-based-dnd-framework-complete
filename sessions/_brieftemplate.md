<!-- FILE-START · S0 · 2026-11-29 -->

# S{N} brief - <the session's headline>

## Data
*Structured record for the object graph (`_schema.md ## Per-domain fields`, session). Wire EVERY object the session touched.*

```json
{
  "id": "session:{N}",
  "kind": "session",
  "name": "S{N} - <headline>",
  "number": 0,
  "played": "<real dates>",
  "in_world_from": "<D Month YYYY>",
  "in_world_to": "<D Month YYYY>",
  "level": 1,
  "level_up": false,
  "xp_delta": 0,
  "xp_total_after": 0,
  "one_line": "<the headline, player-safe>",
  "status": "closed",
  "last_confirmed": "S{N}",
  "relationships": [
    { "type": "follows", "target": "session:{N-1}" },
    { "type": "featured", "target": "pc:<slug>" },
    { "type": "introduced", "target": "npc:<slug>" },
    { "type": "advanced", "target": "quest:<slug>" }
  ]
}
```

**Played:** <real dates and times>. Beats S{N}.1-S{N}.{M}. **In world:** <span>.

## scenes
- S{N}.1 — <one line per scene-pivot, in order>

## canon_deltas
- <new facts fiction committed; cross-reference the target file>

## load_bearing_moments
- <beats the next session must remember; why>

## open_threads_updated
- <what closed / opened / advanced>

## mechanical_log
- <dice (what / DC / result), resource spends, XP awards and running totals; party mechanics at close>

## DM-forward-moves
- <every non-player beat advanced off-screen; the watch-clock pass (that ticks happened, never values); the pull-engine pass; trivia settled in the background; any firing-check subtraction, with the reason>

## render-discipline notes
- <any drift, correction or open item the next open should know>

<!-- FILE-END · S0 · 2026-11-29 -->

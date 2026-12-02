<!-- FILE-START · S0 · 2026-11-29 -->

# Race / Species Template — Instructions for the DM

This file governs how to create and maintain **race / species** files. Read it before creating a new one. (5e 2024 calls these *species*; "race" is kept as the folder/kind name for graph consistency.)

## What a Race File Is

A *kind of being* in the world — a people an NPC, creature, or PC belongs to (human, elf, dwarf, goblin, …), with its nature, traits, and baseline disposition. Species mechanics can come from the 5e SRD / Player's Handbook / the rules-MCP, adapted to this setting. A pc/npc/creature links to its species from ITS OWN file via an `of-race` edge; the race node derives the inverse `race-of`, so a race file does NOT list its members — the graph supplies them.

## The `## Data` Block

```json
{
  "id": "race:<slug>",
  "name": "<Display Name>",
  "kind": "race",
  "type": ["<subtype>"],
  "status": "active",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "description": "<one-line plain echo>",
  "attitude": "<benevolent | neutral | aloof | wary | hostile | ...>",
  "abilities": ["<ability-slug>", "..."],
  "locations_found": ["<region>"],
  "relationships": [],
  "file": "race-<slug>.md"
}
```

- `id` is `race:<slug>`, slug = filename minus `race-` and `.md`.
- `abilities` is a convenience echo — the binding edge is `wielded-by → race:<slug>` on each trait's ability file.
- Keep the json player-safe; `dm_reserve` only flags the existence of a reserve block.

## Section Guide
**Data** — the graph node. **Description** — origin, nature, lifespan, the plain facts. **Traits** — the species traits (link `abilities/class-features/` where a trait earns a file). **Locations Found** — where encountered. **Attitude** — baseline disposition (individuals differ). **Known Members** — named NPCs of this species (pointers to `npc/`). **Canon / Notes / DM Reserve** — as the other templates.

## File Naming
`races/race-<name>.md`, lowercase, hyphen-separated, `race-` prefix. Index: `races/_raceindex.md`.

## After Creating a Race File
0. Safe python write; both markers. 1. Row in `_raceindex.md`. 2. Add the `of-race` edge to each member's own file. 3. New traits → `abilities/` with a `wielded-by → race:<slug>` edge. 4. Re-run `graph_extract.py`; confirm 0 problems.

## File Integrity
Open with FILE-START, close with FILE-END; bump both stamps every edit; FILE-END is the genuine last line.

## Race File Template
````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <Species Name>
*<one-line essence>*

## Data
*(json block per the schema above)*

## Description
## Traits
- [Trait](../abilities/class-features/ability-<name>.md) — one line
## Locations Found
## Attitude
## Known Members
- [Name](../npc/npc-<name>.md)
## Canon / Notes
## DM Reserve
[DM-RESERVE-START]
*(omit if none)*
[DM-RESERVE-END]

<!-- FILE-END · last-write S{N} · {date} · INTEGRITY MARKER ... -->
````

*This template is instructions for the DM — no session-close stamp unless the structure changes.*

<!-- FILE-END · S0 · 2026-11-29 -->

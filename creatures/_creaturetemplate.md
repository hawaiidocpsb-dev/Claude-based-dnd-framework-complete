<!-- FILE-START · S0 · 2026-11-29 -->

# Creature Template — Instructions for the DM

This file governs how to create and maintain **creature** files (the bestiary). Read it before creating a new creature file.

## What a Creature File Is

The **bestiary / threat view** of a monster, beast, or non-person entity: what it is, how it behaves, what it wants, how it's faced, where it's found. A **race/species** file describes a *kind-of-being* (a people, with identity and culture); a **creature** file describes a monster-manual subject. Stat blocks can come from the 5e SRD / Monster Manual / the rules-MCP, adapted to this campaign and re-rendered in its own register.

Not every creature is a threat — kept companions, wildlife, and harmless beasts live here too with `threat: "none"`. A specific named individual on-page is an **npc** (its own file) that links here via an `of-creature` edge. The creature node derives the inverse `creature-of` — so a creature file does NOT list its specimens; the graph supplies them. A thing that is BOTH a people and a bestiary subject (a named species you also fight) cross-links to its race once via a `tied-to` edge stored on the creature.

## The `## Data` Block

```json
{
  "id": "creature:<slug>",
  "name": "<Display Name>",
  "kind": "creature",
  "class": "<beast | monster | humanoid | undead | construct | fiend | elemental | fey | dragon | aberration | ...>",
  "cr": "<challenge rating, e.g. 1/4, 5; or null if unstatted>",
  "type": ["<subtype>"],
  "status": "active",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "description": "<one-line plain echo>",
  "attitude": "<benevolent | neutral | aloof | wary | hostile | ...>",
  "threat": "<coarse danger descriptor, or none>",
  "abilities": ["<ability-slug>", "..."],
  "locations_found": ["<habitat>", "..."],
  "combat": { "ac": 0, "hp": 0, "attacks": [], "saves": "", "special_abilities": [] },
  "relationships": [],
  "file": "creature-<slug>.md"
}
```

- `id` is `creature:<slug>`, slug = filename minus `creature-` and `.md`.
- `abilities` is a convenience echo (plain slugs) — the binding edge is `wielded-by → creature:<slug>` on each ability file, where one exists.
- `combat` is a LIGHT profile for quick reference; the full stat block can live in the prose or be pulled from the SRD/rules-MCP. Omit (or null its fields) for an unstatted/harmless creature.
- Keep the json player-safe; `dm_reserve` only flags the existence of a reserve block.

## Section Guide
**Data** — the graph node. **Description** — what it is. **Threat & Behavior** — how it acts, what it wants, tactics, how it's faced. **Stat block** — the full block (SRD/MM/rules-MCP, adapted) or a pointer to it. **Abilities** — its powers (link `abilities/`). **Habitat** — where it's found. **Known Specimens** — named individuals (pointers to `npc/`). **Canon / Notes / DM Reserve** — as the other templates.

## Consult the campaign bible FIRST
Check `DM_GUIDE.md` (world palette — grounded by default; the module's key if it has teeth). FIREWALL: nothing from DM_GUIDE in player-readable sections.

## File Naming
`creatures/creature-<name>.md`, lowercase, hyphen-separated, `creature-` prefix. Index: `creatures/_creatureindex.md`.

## After Creating a Creature File
0. Safe python write; both markers. 1. Row in `_creatureindex.md`. 2. Add the `of-creature` edge to each specimen npc. 3. If dual-homed, add a `tied-to` to the race. 4. New abilities → `abilities/` with a `wielded-by → creature:<slug>` edge. 5. Re-run `graph_extract.py` + `check_consistency.py`; confirm 0 errors.

## File Integrity
Open with FILE-START, close with FILE-END; bump both stamps every edit; FILE-END is the genuine last line.

## Creature File Template
````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <Creature Name>
*<class> · CR <n> · <one-line essence>*

## Data
*(json block per the schema above)*

## Description
## Threat & Behavior
## Stat block
*Full block (SRD / Monster Manual / rules-MCP, adapted) or a pointer to the source.*
## Abilities
- [Ability](../abilities/<type>/ability-<name>.md) — one line
## Habitat / Locations Found
## Known Specimens
- [Name](../npc/npc-<name>.md) — the individual
## Canon / Notes
## DM Reserve
[DM-RESERVE-START]
*(omit if none)*
[DM-RESERVE-END]

<!-- FILE-END · last-write S{N} · {date} · INTEGRITY MARKER ... -->
````

*This template is instructions for the DM — no session-close stamp unless the structure changes.*

<!-- FILE-END · S0 · 2026-11-29 -->

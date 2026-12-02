<!-- FILE-START · S0 · 2026-11-29 -->

# Item Template — Instructions for the DM

This file governs how to create and maintain item files. Read it before creating any new item file.

## What Belongs Here

Significant items only — objects with narrative weight, mechanical importance (magic items, attuned gear, signature weapons), or relational meaning. An item earns a file when it has history, meaning, or ongoing story relevance. Routine loot and shop stock do not need files; the rules-MCP or the source book covers generic magic-item mechanics.

## Section Guide

**Data** — the `## Data` block (graph node). **Description** — appearance; what it looks/feels/weighs. **Origin** — where it came from, who made or gave it, when it entered the story. **Properties** — what it does, mechanically (attunement, charges, bonuses — point to the source/rules-MCP for full rules) and narratively. **Significance** — why it matters. **Status** — where it is now and who has it (live field). **Canon** — ground-truth facts. **Related NPCs / Locations** — links. **Active Flags** — live items that may resolve this session. **Notes** — operational. **Unknown to the Party** — plain text. **DM Reserve** — hidden significance, reveal paths (the players don't read it).

## The `## Data` Block

- `id` is `item:<slug>` (filename minus `item-` and `.md`). Reference a PC as `pc:<slug>`.
- Core fields + item-specific `category` (the index grouping).
- Common edges: `held-by`/`kept-by`, `given-by`, `made-by`, `located-at`, `tied-to`. Store each edge once.
- Update the block in the same edit as the prose whenever status/relationships change (beat-triggered).

## Consult the campaign bible FIRST

Check `DM_GUIDE.md` for continuity: does the item touch a designed arc, a reserve seed, a watch-clock, or a released canon line? Plot-weight items especially — their `## DM Reserve` should braid with the bible, not improvise beside it. FIREWALL: nothing from DM_GUIDE in the player-readable sections.

## File Naming
`items/item-<name>.md`, lowercase, hyphen-separated, drop apostrophes, `item-` prefix. Index: `items/_itemindex.md`.

## After Creating an Item File
0. Safe python write; both markers. 1. Quick Reference Table row in `_itemindex.md`. 2. Category bullet. 3. Bump index markers. 4. Cross-reference connected NPC/location files. 5. Fill the `## Data` block. 6. Re-run `python3 _tools/graph_extract.py`; confirm zero problems.

## File Integrity
Open with FILE-START, close with FILE-END; bump both stamps every edit; FILE-END is the genuine last line.

## Item File Template

````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <Item Name>
*<type: magic item / weapon / armor / wondrous item / document / tool / relic / etc.>*

## Data
*Structured record for the object graph. See `../_schema.md`. The prose below is the human source of truth; this block mirrors its key facts.*

```json
{
  "id": "item:<slug>",
  "name": "<Item Name>",
  "kind": "item",
  "type": ["<subtype>"],
  "category": "<Magic Items & Relics | Gear & Equipment | Consumables | Documents & Written Works | Other>",
  "status": "<with-<pc> | with-<npc> | at-<location> | stashed | lost | destroyed | null>",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "relationships": [
    { "type": "held-by", "target": "pc:<slug>" }
  ],
  "file": "item-<slug>.md"
}
```

## Description
## Origin
## Properties
*Mechanical (attunement / charges / bonuses — point to source or rules-MCP for full rules) and/or narrative.*
## Significance
## Status
**Bearer / Location:**   **Last confirmed:** S{N}
## Canon
## Related NPCs
- [NPC](../npc/npc-<name>.md) — role
## Related Locations
- [Location](../locations/<path>) — role
## Active Flags
-
## Notes
## Unknown to the Party
## DM Reserve
*The DM reads; the players do not.*

[DM-RESERVE-START]
*(to be populated)*
[DM-RESERVE-END]

<!-- FILE-END · last-write S{N} · {date} · INTEGRITY MARKER ... -->
````

*This template is instructions for the DM — no session-close stamp unless the structure changes.*

<!-- FILE-END · S0 · 2026-11-29 -->

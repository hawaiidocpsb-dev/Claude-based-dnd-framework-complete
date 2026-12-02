<!-- FILE-START · S0 · 2026-11-29 -->

# Location Template — Instructions for the DM

This file governs how to create and maintain location files. Read it before creating a new location file.

## What a Location File Is

A place in the world: a region, a settlement, a district, a single site (an inn, a temple, a dungeon, a clearing), or a stretch of road. A place earns a file when the party can be there, hears of it as a real destination, or it matters to a thread.

## Folder structure & the place-hierarchy

Every place lives in a **folder named for it**, holding a `location-<same-name>.md` file:
- region: `greenholt/location-greenholt.md`
- settlement: `greenholt/kings-bridge/location-kings-bridge.md`
- site: `greenholt/kings-bridge/the-leaky-tankard/location-the-leaky-tankard.md`

The folder is NOT prefixed — only the filename carries `location-`. The **slug** is the folder path (drop the redundant filename): `greenholt/kings-bridge/the-leaky-tankard`. Flat transit files (a road with no name-matching folder) keep the filename: `greenholt/_roads/location-kings-road.md` → `greenholt/_roads/kings-road`.

The hierarchy is expressed by `parent` (and the mirrored `part-of` edge): each place names its immediate container; the top node (the world / the campaign region) has `parent: null`. Within a region the parent matches folder-nesting.

## Section Guide

**Data** — the `## Data` block (graph node). **Overview** — what the place is, the first impression. **Geography & Layout** — the physical shape; sub-sites (`## Sites` / `## Districts`) listed and linked. **People** — who is found here (link `npc/`). **Native Creatures** *(optional)* — a markdown list mirroring the `creatures_native` array. **Travel & Connections** — what it connects to and how far (link adjacent locations; `connects-to`). **History & Canon** — ground-truth. **Hooks & Points of Interest** — what's here to do (player-facing). **Active Flags** — live local conditions. **Notes** — operational. **Unknown to the Party** — plain text. **DM Reserve** — hidden features, secret rooms, staged reveals (the players don't read it).

## The `## Data` Block

- `id` is the folder-path slug (see above), NOT the filename.
- Core fields + location-specific `region` (top-area name), `zone_type` ("world" | "plane" | "realm" | "region" | "settlement" | "district" | "site" | "dungeon" | "transit"), optional `visit_status` ("visited" | "seen" | "entered" | "unrevealed-staged"), `parent` (the container's id, or null), optional `creatures_native` (array of creature ids).
- Edges: `part-of` to the parent (the parent derives `contains`); `connects-to` adjacent places (symmetric); `located-at` is declared on the things AT the place (NPCs/items), not here.
- A reserve-prepared, not-yet-reached place uses `visit_status: "unrevealed-staged"` and stays OUT of `_locationindex.md` and any player gazetteer until sighted in play (sentinel-13).

## Consult the campaign bible FIRST

Check `DM_GUIDE.md` (world palette; build-ahead bench; any designed site). FIREWALL: nothing from DM_GUIDE in the player-readable sections; staged-reveal detail goes in `## DM Reserve`.

## File Naming
Folder named for the place; file `location-<place>.md` inside it. Index/template carry a leading `_`.

## After Creating a Location File
0. Safe python write; both markers. 1. Quick Reference Table row + hierarchy entry in `_locationindex.md` (UNLESS unrevealed-staged). 2. Bump index markers. 3. Set `parent` + the `part-of` edge; add the child to the parent's `## Sites`/`## Districts`. 4. Cross-link NPCs found here. 5. Fill the `## Data` block. 6. Re-run `python3 _tools/graph_extract.py`; confirm zero problems.

## File Integrity
Open with FILE-START, close with FILE-END; bump both stamps every edit; FILE-END is the genuine last line.

## Location File Template

````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <Location Name>
*<zone_type> · <region> · <one-line essence>*

## Data
*Structured record for the object graph. See the repo-root `_schema.md`. The prose below is the human source of truth; this block mirrors its key facts.*

```json
{
  "id": "location:<folder-path-slug>",
  "name": "<Location Name>",
  "kind": "location",
  "type": ["<subtype>"],
  "region": "<top-area name>",
  "zone_type": "<world | plane | realm | region | settlement | district | site | dungeon | transit>",
  "visit_status": "<visited | seen | entered | unrevealed-staged>",
  "parent": "location:<container-id-or-null>",
  "status": "active",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "creatures_native": [],
  "relationships": [
    { "type": "part-of", "target": "location:<container-id>" }
  ],
  "file": "location-<slug>.md"
}
```

## Overview
## Geography & Layout
## Sites / Districts
- [Sub-place](<subfolder>/location-<name>.md) — one line
## People
- [NPC](../../npc/npc-<name>.md) — role here
## Native Creatures
- [Creature](../../creatures/creature-<name>.md) — where/when seen
## Travel & Connections
- [Place](../<path>) — distance / road
## History & Canon
## Hooks & Points of Interest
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

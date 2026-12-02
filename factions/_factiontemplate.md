<!-- FILE-START · S0 · 2026-11-29 -->

# Faction Template — Instructions for the DM

This file governs how to create and maintain faction files. Read it before creating any new faction file.

## What Belongs Here

Every organized group, order, guild, or power-bloc with a shared identity, agenda, and more than one member — or a single-figure power that operates as an institution. A faction earns a file when its collective shape (not just its individual members) starts to matter. Individual members keep their own `npc/` files; the faction file is the **collective** layer: what it wants, how it operates, where it stands with the party and the other factions.

## Folder Structure

Each faction gets its own folder under `factions/`, lowercase-hyphen, containing the main file named after the folder with a `faction-` prefix: `factions/the-iron-circle/faction-the-iron-circle.md`. The folder is NOT prefixed — only the filename carries `faction-`. The folder leaves room to grow (a roster, a sub-cell, a doctrine document).

## Section Guide

**Data** — the `## Data` block (graph node). **Overview** — what it is, in a paragraph. **Leadership & Key Members** — who runs it, who matters (link `npc/`). **Goals & Agenda** — standing aims + current priorities. **Doctrine / Methods / Culture** — how it thinks and operates. **Resources & Reach** — assets, influence, access (link locations). **Relationship with the Party** — living field. **Inter-Faction Relations** — how it stands with the others (link faction files). **Active Quests** — quest files it's part of. **Canon / Notes / Unknown to the Party / DM Reserve** — as the other templates.

## How factions collide — the billiard-ball rule

Factions react to EACH OTHER, not only to the party. When more than one agenda is awake, the party's choices ricochet: helping one is read and answered by another. At any beat where two or more agendas are live, ask of each faction not in the room: what do they make of what just happened, and what do they do about it — to each other, not just to the party? The collisions that follow are allowed to surprise the DM too.

## The `## Data` Block

- `id` is `faction:<slug>` (filename minus `faction-` and `.md`, = folder name).
- Core fields + faction-specific `alignment_to_party` ("allied" | "friendly" | "neutral" | "wary" | "hostile").
- Member NPCs declare `member-of` on THEIR side (the faction's `has-member` is derived). On the faction store: `ally-of`/`rival-of` to other factions (symmetric — store each pairing once), `ally-of pc:<slug>` standing, and `located-at` a home base. Update in the same edit as the prose.

## Consult the campaign bible FIRST

Check `DM_GUIDE.md` and the running module's `CLOCK.md` (its clocks — does this group collide with a designed agenda?) and the release log. FIREWALL: nothing from DM_GUIDE in the player-readable sections.

## File Naming
Content file = `faction-<foldername>.md` inside `factions/<foldername>/`. Index/template carry a leading `_`.

## After Creating a Faction File
0. Safe python write; both markers. 1. Quick Reference Table row in `_factionindex.md`. 2. Alignment bullet. 3. Bump index markers. 4. Cross-link member NPC files. 5. Cross-link tied quests. 6. Fill the `## Data` block. 7. Re-run `python3 _tools/graph_extract.py`; confirm zero problems. 8. A faction-shaped slow agenda gets a quest/watch file with a clock, not a clock on the faction itself.

## File Integrity
Open with FILE-START, close with FILE-END; bump both stamps every edit; FILE-END is the genuine last line.

## Faction File Template

````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <Faction Name>
*<type: order / guild / priesthood / institution / cult / power> · <alignment to party>*

## Data
*Structured record for the object graph. See `../../_schema.md`. The prose below is the human source of truth; this block mirrors its key facts.*

```json
{
  "id": "faction:<slug>",
  "name": "<Faction Name>",
  "kind": "faction",
  "type": ["<order | guild | priesthood | institution | cult | power>"],
  "alignment_to_party": "<allied | friendly | neutral | wary | hostile>",
  "status": "active",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "relationships": [
    { "type": "located-at", "target": "location:<path>" }
  ],
  "file": "faction-<slug>.md"
}
```

## Overview
## Leadership & Key Members
- [Name](../../npc/npc-<name>.md) — role
## Goals & Agenda
## Doctrine / Methods / Culture
## Resources & Reach
## Relationship with the Party
## Inter-Faction Relations
## Active Quests
-
## Canon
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

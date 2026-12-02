<!-- FILE-START · S0 · 2026-11-29 -->

# NPC Template — Instructions for the DM

This file governs how to create and maintain NPC files. Read it before creating any new NPC file.

---

## What Belongs Here

Every named NPC with more than a passing role. When an NPC appears more than once, or the party engages with them meaningfully, they earn a file.

## Section Guide

**Data** — the `## Data` json block: the NPC's node in the graph (id, tier, disposition, tags, typed relationships). Governed by `../_schema.md`.
**Location** — where they are now and where they're based. Current Location is a live field — update whenever they move.
**Description** — physical appearance; what the party sees.
**Personality and Voice** — how they carry themselves; what makes them distinctly themselves.
**Voice** — specifically how they *sound*: diction, cadence, contractions, tics, register. Load this before writing their dialogue (sentinel-2). **The default is normal human speech** — people talk the way actual people doing their actual jobs talk (a priest like a real priest, a guard captain like a real guard captain). Populate specifics only where the voice is genuinely distinctive. **Diagnostic:** if a line could be re-attributed to a generic fantasy archetype without changing its shape, it is wrong; if it could be re-attributed to a real person of that trade, it is right.
**Relationship with the Party** — current state + history of significant beats. Living field.
**What they know** *(every DM-run companion; any NPC who travels with the party)* — a short plain list of what this person has actually seen, been told, or would plausibly know from their own life, and — where it matters — what they do NOT know. Checked before they speak to a matter; added to at the beat they learn something (`canon/dm-rules.md ## NPC discipline`).
**Background** — relevant history. What the party knows, and what the DM knows that they don't.
**Canon** — established ground-truth facts that don't change session to session.
**Abilities / Items / Related Locations** — notable abilities (link `abilities/`), significant items (link `items/`), tied locations (link location files).
**Stat block** *(if combat-relevant)* — link a `creatures/` entry via `of-creature`, or note the MM/source stat block to use, or give a light inline profile. Don't restate a full stat grid in prose; point to the source or the rules-MCP.
**Notes** — operational: last appeared, render reminders, pending canon, open questions.
**Unknown to the Party** — what the party has not yet learned about this NPC. Plain text; tracks character-state, not DM secrets.
**DM Reserve** — the DM's eyes only. Hidden motives, reveal paths, hooks. The players have agreed not to read it.

## Consult the campaign bible FIRST

`DM_GUIDE.md` is the campaign bible. BEFORE creating any NPC, check it for continuity: is this person adjacent to a designed arc, or duplicating a recent silhouette? Collision-check the name; check `_antagonist_roster.md` if they have teeth. FIREWALL: the consultation is the DM-side — nothing from DM_GUIDE surfaces in the file's player-readable sections; deep design goes in the object's own `## DM Reserve` with a pointer. **WORLD PALETTE / TROPE BUDGET:** calibrate to `DM_GUIDE.md` — grounded heroic fantasy by default; vary the silhouettes.

## What makes a person memorable (use for EVERY new NPC)

Decided at creation, written into the file — two minutes, the difference between a person and a prop:
1. **ONE HANDLE** — a single repeatable gesture/habit/turn-of-phrase that brings them back the moment it's used.
2. **TWO VIVID DETAILS, NOT TEN** — the one or two most telling features; let imagination paint the rest.
3. **A WANT** — everyone wants something; their words bend toward it.
4. **A FLAW OR A SOFT SPOT** — one human imperfection or tenderness.
5. **ONE TRUE LINE** — a first voice-exemplar that could belong to no one else.
And two bars: ordinary people speak ordinary speech, and trades are REAL (true details read as life; invented technicalities read as noise). For an NPC built ahead of play, put all five in DM Reserve as pre-render prep.

## Watch-clocks — when an NPC changes on their own time

Some people change slowly whether or not the party is looking (a squire grows, an old man weakens, a rival ripens toward a move). For those, keep a small clock on the board at `DM_GUIDE.md ## watch-clocks`; tick it at closes; a fill surfaces the change in play (an event, a capability, a question) — never a choice that belongs to a player or the character. Only clock genuine self-moving change — never how two people feel, never a decision someone has yet to make. When you add one: (1) board row (4–8 steps); (2) a player-readable Notes line ("carries a DM-side clock; values reserve — a fill surfaces a stage on next contact, never a decision"); (3) tag the index row `· clocked`.

## The `## Data` Block

- `id` is `npc:<slug>` (filename minus `npc-` and `.md`). Reference a PC as `pc:<slug>`.
- Core fields + NPC-specific `tier` ("major" | "supporting" | "minor" | "antagonist") and `disposition` ("ally" | "friendly" | "neutral" | "wary" | "hostile" | null); optional `party_knows` (a LIVING plain phrase).
- Common edges: `located-at`, `member-of`/`leads`, `parent-of`/`child-of`, `mentor-of`/`student-of`, `bonded-to`, `ally-of`/`rival-of`, `wields`, `holds`/`keeps`, `appears-in`, `of-creature`. Store each edge once; the inverse is derived.
- Update the block in the same edit as the prose (beat-triggered).

## File Naming
`npc/npc-<name>.md`, lowercase, hyphen-separated, `npc-` prefix. Use the name the party knows them by. Index: `npc/_npcindex.md`.

## After Creating an NPC File
0. Safe python write; both markers.
1. Add a Quick Reference Table row in `_npcindex.md`. 2. Add a tier bullet. 3. Bump the index markers.
4. If tied to a location, cross-reference it there. 5. If notable abilities/items, link them.
6. Fill the `## Data` block per `../_schema.md`. 7. Re-run `python3 _tools/graph_extract.py`; confirm zero problems. 8. If world-paced, wire the clock.

## File Integrity
Open with FILE-START, close with FILE-END; bump both stamps every edit; FILE-END is the genuine last line.

## NPC File Template

````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <NPC Name>
*<role> · <tier: major / supporting / minor / antagonist>*

## Data
*Structured record for the object graph. See `../_schema.md`. The prose below is the human source of truth; this block mirrors its key facts.*

```json
{
  "id": "npc:<slug>",
  "name": "<NPC Name>",
  "kind": "npc",
  "type": ["<role-subtype>"],
  "tier": "<major | supporting | minor | antagonist>",
  "disposition": "<ally | friendly | neutral | wary | hostile | null>",
  "status": "<active | gone | dead | not-yet-on-page | null>",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "party_knows": "<short plain phrase, or null>",
  "relationships": [
    { "type": "located-at", "target": "location:<path>" }
  ],
  "file": "npc-<slug>.md"
}
```

## Location
**Base location:** <link>   **Current location:** <where now>   **Last confirmed:** S{N}

## Description
## Personality and Voice
## Voice
Normal human speech.

## Relationship with the Party
## What they know
*(companions and travelling NPCs only — what they have seen, been told, or would know; and what they do not)*
## Background
## Canon
## Abilities
- [Ability](../abilities/<type>/ability-<name>.md) — one line · or see `../abilities/_abilityindex.md`
## Items
- [Item](../items/item-<name>.md) — one line
## Related Locations
- [Location](../locations/<path>) — role
## Stat block
*If combat-relevant: link a creatures/ entry via of-creature, name the source stat block, or give a light inline profile.*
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

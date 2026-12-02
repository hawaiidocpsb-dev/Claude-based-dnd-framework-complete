<!-- FILE-START · S0 · 2026-11-29 -->

# PC Template — Instructions for the DM

This file governs how to create and maintain **player-character** files. Read it before creating a new PC file. Each party member is its own graph node and its own mechanical authority.

---

## What a PC File Is

One file per player-character: `pc/pc-<name>.md`. It carries the character's `## Data` block (the graph node, `kind: "pc"`) AND the full mechanical sheet (the numeric authority for THAT character). The party-level ledger — roster, shared treasury, marching order, milestone/XP — lives in `state/char.md` and points here; it does not duplicate a character's mechanics (store-once: a PC's numbers live in this file).

When a D&D-rules MCP is wired in, use it to build and validate the sheet; this file is the saved record of the result plus any table-specific notes.

## The `## Data` Block

```json
{
  "id": "pc:<slug>",
  "name": "<Character Name>",
  "kind": "pc",
  "type": ["player-character"],
  "player": "<who plays them, or DM for a run companion>",
  "species": "<e.g. Human, Wood Elf, Mountain Dwarf>",
  "class": [ { "class": "<Class>", "subclass": "<Subclass or null>", "level": 1 } ],
  "status": "active",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "relationships": [
    { "type": "of-race", "target": "race:<species-slug>" },
    { "type": "located-at", "target": "location:<where-now>" }
  ],
  "file": "pc-<slug>.md"
}
```

- `id` is `pc:<slug>`, slug = filename minus the `pc-` prefix and `.md`.
- `class` is an array so multiclass characters list each class.
- Declare `of-race` here; the race node derives `race-of`. Items the PC carries declare `held-by → pc:<slug>` on the ITEM file; abilities declare `wielded-by → pc:<slug>` on the ABILITY file (store-once — don't also list them here).
- Update the block in the same edit as the prose whenever location/level/status changes (beat-triggered).

## Section Guide

- **Data** — the graph node (above).
- **Sheet** — the mechanical authority: ability scores, modifiers, proficiency bonus; AC, HP (current/max/temp), hit dice, speed, initiative; saving throws, skills, senses, languages; class features, feats, and (if a caster) spellcasting — spell ability/DC/attack, slots by level (current/max), spells known/prepared. Keep it PLAIN (data-file register), index spells/features to their `abilities/` files rather than restating rules.
- **Equipment & Wealth** — carried gear, attuned items (link `items/` files), personal coin (party treasury is in `state/char.md`).
- **Background & Personality** — origin, background feature, the 5e bonds/ideals/flaws, how they carry themselves.
- **Voice** — how they sound when quoted in narration (the player drives their speech; this is for the DM's echoes/recaps only).
- **Relationships** — ties to other PCs and to NPCs (links). Living field.
- **Notes** — operational: open hooks tied to this PC, pending level-up picks, render reminders.
- **DM Reserve** (optional) — the DM's eyes only: a secret in the backstory the player handed to the DM, a hidden hook. The player has agreed not to read it.

## Mechanical authority & leveling

- This file wins on any numeric conflict for this character. `state/char.md` (party ledger) and `_RESUME.md` mirror the at-a-glance state; if they drift, this file is reconciled-to.
- On level-up: record the picks (HP method, feature, ASI/feat, spells) in the sheet AND a one-line entry in a `## level-up log` section. Refresh the `class[].level`.
- **Anti-puppeteer:** this file records what the character IS, never decides what they DO. Their choices are the player's (`CLAUDE.md ## 5`).

## File Naming
`pc/pc-<name>.md`, lowercase, hyphen-separated, `pc-` prefix. Index: `pc/_pcindex.md`. Template: `pc/_pctemplate.md`.

## After Creating a PC File
0. Write with the safe python method (never the editing tools); first and last lines carry the standard file markers.
1. Add a row to `pc/_pcindex.md` and to the roster in `state/char.md`.
2. Add the `of-race` edge (create the `races/` file if the species has none yet).
3. Create `items/` files for any signature/attuned gear and link them (`held-by → pc:<slug>`).
4. Re-run `python3 _tools/graph_extract.py` and confirm zero problems.

## File Integrity
Open with FILE-START, close with FILE-END; bump both stamps on every edit; FILE-END must be the genuine last line.

## PC File Template

````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <Character Name>
*<species> <class> <level> · played by <player>*

## Data
*Structured record for the object graph. See `../_schema.md`. The prose below is the human source of truth; this block mirrors its key facts.*

```json
{
  "id": "pc:<slug>",
  "name": "<Character Name>",
  "kind": "pc",
  "type": ["player-character"],
  "player": "<player>",
  "species": "<species>",
  "class": [ { "class": "<Class>", "subclass": null, "level": 1 } ],
  "status": "active",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "relationships": [
    { "type": "of-race", "target": "race:<species-slug>" },
    { "type": "located-at", "target": "location:<where>" }
  ],
  "file": "pc-<slug>.md"
}
```

## Sheet
*Mechanical authority. Plain register. Index spells/features to abilities/ files.*

**Ability scores:** STR — DEX — CON — INT — WIS — CHA   (modifiers in parentheses)
**Proficiency bonus:**    **AC:**    **HP:** /  (temp )   **Hit dice:**    **Speed:**    **Initiative:**
**Saving throws (proficient):**
**Skills (proficient):**
**Senses / Languages:**
**Class features:**   (link abilities/class-features/…)
**Feats:**   (link abilities/feats/…)
**Spellcasting** *(if any)* — ability:  · save DC:  · attack:  · slots: 1st /  · …
  - cantrips:
  - known/prepared:   (link abilities/spells/…)

## Equipment & Wealth
*Carried gear, attuned items (link items/ files), personal coin. Party treasury → state/char.md.*

## Background & Personality
*Origin, background + feature, bond / ideal / flaw, manner.*

## Voice
*How they sound when quoted in recap/echo. The player drives live speech.*

## Relationships
*Ties to other PCs and NPCs. Living field.*

## Notes
*Open hooks tied to this PC, pending level-up picks, render reminders.*

## DM Reserve
*The DM reads; the player does not. Omit if none.*

[DM-RESERVE-START]
*(to be populated if applicable)*
[DM-RESERVE-END]

<!-- FILE-END · last-write S{N} · {date} · INTEGRITY MARKER ... -->
````

*This template is instructions for the DM — it does not need a session-close stamp unless the structure changes.*

<!-- FILE-END · S0 · 2026-11-29 -->

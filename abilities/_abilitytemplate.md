<!-- FILE-START · S0 · 2026-11-29 -->

# Ability Template — Instructions for the DM

This file governs how to create and maintain ability files across the three subtypes. Read it before creating any new ability file.

## The Three Subtypes

**Spells** — spells/cantrips known or used by a PC, NPC, or creature. Lives in `abilities/spells/`.
**Feats** — feats taken by a PC or notable NPC. Lives in `abilities/feats/`.
**Class Features** — class/subclass features, species traits, monster actions, and any other non-spell, non-feat power. Lives in `abilities/class-features/`.

An ability earns a file when it has been **used in play**, carries a **campaign-specific ruling**, or is significant enough that a character/NPC/creature file references it. When a D&D-rules MCP is wired in, route routine RAW lookups to it; ability files are for what THIS table has used or ruled on (so the graph remembers it and rulings stay consistent).

## The `## Data` Block

- `id` includes the SUBFOLDER, minus the `ability-` filename prefix: `ability:<subfolder>/<slug>`. e.g. `spells/ability-fireball.md` → `ability:spells/fireball`; `class-features/ability-rage.md` → `ability:class-features/rage`.
- Core fields + ability-specific `level` ("cantrip" | "L1"…"L9" | "feat" | "class-feature" | "species-trait" | "monster-action"), `source` (the class/feat/species/monster granting it, e.g. "Wizard" | "Fey Touched" | "Elf" | "Goblin"), `adjudicated` (bool — mirror the Adjudication section).
- Store `wielded-by → pc:<slug>` (or `npc:`/`creature:`/`race:`) on the ability for who has it (the wielder may be a fileless reference). Use `tied-to` for a spell granted via a feat. Store each edge once.
- Update in the same edit as the prose whenever adjudication/status/relationships change.

## File Naming
Lowercase, hyphen-separated, `ability-` prefix, in the right subfolder. e.g. `abilities/spells/ability-counterspell.md`, `abilities/feats/ability-sentinel.md`, `abilities/class-features/ability-sneak-attack.md`. Index: `abilities/_abilityindex.md`.

## After Creating an Ability File
0. Safe python write; both markers. 1. Quick Reference Table row in `_abilityindex.md`. 2. Section bullet (Spells / Feats / Class Features). 3. Bump index markers. 4. Cross-reference the wielder's file. 5. If adjudicated, mark "Adjudicated: yes" in both the file and the index. 6. Fill the `## Data` block. 7. Re-run `python3 _tools/graph_extract.py`; confirm zero problems.

## File Integrity
Open with FILE-START, close with FILE-END; bump both stamps every edit; FILE-END is the genuine last line.

## Templates
*(Each sub-template sits inside a four-backtick fence so its inner json and markers render literally. The `<!-- FILE-END ... -->` inside each is part of the example, NOT the end of this file.)*

### SPELL FILE TEMPLATE
````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <Spell Name>
*Spell · Level <N> / Cantrip · <School>*

## Data
```json
{
  "id": "ability:spells/<slug>",
  "name": "<Spell Name>",
  "kind": "ability",
  "type": ["spell"],
  "level": "<cantrip | L1 | ... | L9>",
  "source": "<Wizard | Cleric | Fey Touched | ...>",
  "adjudicated": false,
  "status": "active",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "relationships": [ { "type": "wielded-by", "target": "pc:<slug>" } ],
  "file": "ability-<slug>.md"
}
```

## Mechanics
**Casting time:**  **Range:**  **Components:**  **Duration:**  **Concentration:** yes / no
## Description
## Upcasting
## Canon
*How this spell has been used/interpreted at THIS table. Ground truth for how it behaves here.*
## Adjudication
**Adjudicated:** yes / no   <!-- if yes: the ruling, the session, what was decided -->
## Notes
## DM Reserve
[DM-RESERVE-START]
*(omit if no hidden significance)*
[DM-RESERVE-END]

<!-- FILE-END · last-write S{N} · {date} · INTEGRITY MARKER ... -->
````

### FEAT FILE TEMPLATE
````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <Feat Name>
*Feat*

## Data
```json
{
  "id": "ability:feats/<slug>",
  "name": "<Feat Name>",
  "kind": "ability",
  "type": ["feat"],
  "level": "feat",
  "source": "<ASI pick at L<N> | background | ...>",
  "adjudicated": false,
  "status": "active",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "relationships": [ { "type": "wielded-by", "target": "pc:<slug>" } ],
  "file": "ability-<slug>.md"
}
```

## Prerequisites
## Description
## Canon
## Adjudication
**Adjudicated:** yes / no
## Notes

<!-- FILE-END · last-write S{N} · {date} · INTEGRITY MARKER ... -->
````

### CLASS FEATURE FILE TEMPLATE
*(Use for class/subclass features, species traits, and monster actions — set `type` and `level` accordingly.)*
````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <Feature Name>
*Class feature / Species trait / Monster action · <source>*

## Data
```json
{
  "id": "ability:class-features/<slug>",
  "name": "<Feature Name>",
  "kind": "ability",
  "type": ["class-feature | species-trait | monster-action"],
  "level": "class-feature",
  "source": "<Battle Master | Wood Elf | Owlbear | ...>",
  "adjudicated": false,
  "status": "active",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "relationships": [ { "type": "wielded-by", "target": "pc:<slug>" } ],
  "file": "ability-<slug>.md"
}
```

## Source
*Class / subclass / species / monster, and level or context acquired.*
## Mechanics
**Usage:** <at will / per rest / pool-based / passive / recharge>
## Description
## Canon
## Adjudication
**Adjudicated:** yes / no
## Notes

<!-- FILE-END · last-write S{N} · {date} · INTEGRITY MARKER ... -->
````

*This template is instructions for the DM — no session-close stamp unless the structure changes.*

<!-- FILE-END · S0 · 2026-11-29 -->

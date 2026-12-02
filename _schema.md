<!-- FILE-START · S0 · 2026-11-29 -->

# Data Schema — the campaign object graph

**Edit class: CONTRACT** (`CLAUDE.md ## 0`) — extend-only. A new predicate or enum base value is added here first, with the matching list in `_tools/check_consistency.py` in the same write (`_tools/boot_check.py` fails the boot if the two drift); an existing value is never renamed or removed. The examples below are illustrative shapes, not a list of real files.

This file is the single contract for the structured `## Data` block that every object file in the database carries. The prose in each file is the human source of truth; the `## Data` block is its machine-readable echo, and the thing that lets us treat the whole campaign as one **graph of objects and relationships**.

Read this before adding or editing any `## Data` block.

---

## The pattern

Every object is a Markdown file (`.md`) — narrative prose for humans, plus one embedded `## Data` section holding a fenced ```json``` block. The json block sits near the top of the file, right after the title/subtitle, before the first prose section.

- The file stays `.md` (prose is the substance; json rides inside a code fence).
- One `## Data` block per file.
- A small extractor script (`_tools/graph_extract.py`) reads every file, pulls each `## Data` block, and assembles the full graph (nodes + edges) on demand — so there is **no separate registry file to hand-maintain**.

Ten object kinds use this pattern: `pc`, `npc`, `location`, `item`, `faction`, `ability`, `quest`, `race`, `creature`, `session`. The first nine describe the *world and the party*; `session` is a **temporal** node — a record of one play-session — that lets the graph span time, not just the present.

---

## Identifiers (namespaced)

Every object has a globally unique id of the form **`kind:slug`**:

- `pc:hero`, `npc:innkeeper-mara`, `location:rivertown/the-lantern-inn`, `faction:river-wardens`, `ability:spells/arcane-eye`, `quest:q01-the-old-mill`, `race:dwarf`, `creature:young-black-dragon`, `item:old-spellbook`
- The `slug` is the file's name minus the domain prefix and the `.md` extension. Drop the prefix for each domain: `pc/pc-hero.md` → slug `hero`; `npc/npc-innkeeper-mara.md` → `innkeeper-mara`; `items/item-old-spellbook.md` → `old-spellbook`; `races/race-dwarf.md` → `dwarf`; `creatures/creature-young-black-dragon.md` → `young-black-dragon`; `factions/river-wardens/faction-river-wardens.md` → `river-wardens` (= folder name); `quests/quest-q01-the-old-mill.md` → `q01-the-old-mill`. For abilities, drop the `ability-` filename prefix but KEEP the subfolder — `abilities/spells/ability-arcane-eye.md` → `spells/arcane-eye`; `abilities/class-features/ability-arcane-recovery.md` → `class-features/arcane-recovery`. **For locations, the slug is the location's folder path under `locations/`** — the collapsed form, NOT the filename. Every place lives in a folder named for it holding a `location-<same-name>.md` file, so the slug drops the redundant filename and uses the folder path: `locations/rivertown/the-lantern-inn/location-the-lantern-inn.md` → slug `rivertown/the-lantern-inn`. A region file `locations/rivertown/location-rivertown.md` → `rivertown`. Flat transit files (no name-matching folder) keep the filename: a `_roads/location-<name>.md` under a region → `<region>/_roads/<name>`.
- **Player-characters are real nodes.** Each party member is a `pc:<slug>` node with a file at `pc/pc-<slug>.md` carrying that character's full sheet (mechanics) AND its `## Data` block. The party's shared/at-a-glance ledger lives in `state/char.md` (party roster, treasury, marching order, milestone/XP) and points at the pc files — it is the party-level authority and does NOT duplicate each character's mechanics (store-once: a PC's numbers live in that PC's file).

Relationship targets are always full namespaced ids, so any edge resolves unambiguously across domains.

---

## Common core fields (every object)

```json
{
  "id": "kind:slug",
  "name": "Display Name",
  "kind": "pc | npc | location | item | faction | ability | quest | race | creature | session",
  "type": ["subtype", "..."],
  "status": "short-status-or-null",
  "last_confirmed": "S{N} or null",
  "tags": ["keyword", "..."],
  "dm_reserve": false,
  "relationships": [
    { "type": "predicate", "target": "kind:slug", "note": "optional short note" }
  ],
  "file": "filename.md"
}
```

- **`type`** — subtype array; domain-guided (see below). Free-ish but reuse existing values.
- **`status`** — a short scalar where it makes sense (item `with-hero`, quest `live`, npc `active`); `null` if not applicable.
- **`dm_reserve`** — boolean: does this file carry a DM-Reserve block? Never put reserve *content* here; this only flags existence.
- **`relationships`** — the edges. Typed; see vocabulary below. `note` is optional.
- **`file`** — the filename (self), for convenience.

## Per-domain fields (added below the core)

- **pc** — `class` (array of `{ "class": "Fighter", "subclass": "Battle Master", "level": 5 }`), `species` (5e 2024 term; mirrored by an `of-race` edge), `player` (who plays them, or "DM" for a run companion). The pc file is that character's mechanical authority; `state/char.md` is the party-level ledger.
- **npc** — `tier` ("major" | "supporting" | "minor" | "antagonist"); `disposition` ("ally" | "friendly" | "neutral" | "wary" | "hostile" | null). Optional `party_knows` (short plain phrase of what the party has actually learned about them — a LIVING field, updated at the beat a learning lands).
- **location** — `region` (the top-of-hierarchy area name — your campaign's province/realm; free string), `zone_type` ("world" | "plane" | "realm" | "region" | "settlement" | "district" | "site" | "dungeon" | "transit"), `visit_status` (OPTIONAL play-visibility flag: "visited" = the party has been here; "seen" = sighted/heard-of only; "unrevealed-staged" = reserve-prepared, NOT party-known, stays OUT of player-readable gazetteers until reached in play, sentinel-13; "entered" = crossed into, deeper parts unexplored — a base token, machine-validated; a free qualifier may follow), `parent` (the namespaced id of the immediately-containing location, or `null` for the top node). The `parent` is mirrored by a `part-of` edge to the same target (store the edge on the child; the parent derives `contains`).
- **location `creatures_native` (OPTIONAL)** — an array of `creature:<slug>` ids for the creatures encountered here, mirrored by a `## Native Creatures` markdown list. The `creatures/` files stay the source of truth; this is a convenience index.
- **faction** — `alignment_to_party` ("allied" | "friendly" | "neutral" | "wary" | "hostile").
- **ability** — `level` (e.g. "cantrip", "L1"…"L9", "feat", "class-feature", "species-trait", "monster-action"), `source` (the class / feat / species / monster that grants it, e.g. "Wizard" | "Battle Master" | "Fey Touched" | "Elf"), `adjudicated` (bool — has a campaign-specific ruling been recorded?).
- **quest** — `quest_type` ("main" | "side" | "faction" | "personal" | "antagonist"), `quest_status` (base values: "live" | "long-range" | "dormant" | "resolved" | "complete" | "watch" | "sealed" | "dm-only" | "retired" | "retired-merged"; a free qualifier may follow, e.g. "live · not-chosen", "sealed · dm-reserve" — the BASE token is the contract and is machine-validated); plus an optional `triggers` array (machine-readable firing conditions — see "Quest triggers"); plus an optional `pull` array (machine-readable reach-conditions for the pull-engine — see "Quest pull-conditions"). **CREATION BAR (see `quests/_questtemplate.md ## THE BAR`):** a quest must clear the stake-gate before it exists — **no significant stake → no quest** — and the file MUST carry the required prose sections **Stake / Hook / Paths / Reward / Triggers**. The `triggers` array is **required for any live quest** (a live quest with no trigger is unreachable to `_tools/threads_due.py`). (Personal/relationship/downtime threads are exempt from the stake-gate, paths, and reward — the bond or practice is the point.)
- **race** — `description` (one-line plain echo), `attitude` ("benevolent" | "neutral" | "aloof" | "wary" | "hostile" | ...), `abilities` (array of ability slugs the race possesses — a convenience echo of the `wielded-by` edges), `locations_found` (array of place-names/ids). A creature's race is linked from its own file via `of-race`, not stored here.
- **creature** — the bestiary / threat view of a monster, beast, or non-person entity. `description` (one-line plain echo), `attitude`, `abilities`, `locations_found` (habitats), `class` ("beast" | "monster" | "humanoid" | "undead" | "construct" | "fiend" | "elemental" | "fey" | "dragon" | "aberration" | ...), `cr` (challenge rating, e.g. "1/4", "5"; null if unstatted), plus `threat` (a coarse danger descriptor). **For a statted combatant** also carry a `combat` object — `{ "ac", "hp", "attacks": [...], "saves": "...", "special_abilities": [...] }` — a light profile; the full stat block can live in the prose or be pulled from the rules source on demand.
- **session** — a play-session record (file `sessions/s{N}_brief.md`; id `session:{N}`, slug = the number). Fields: `number` (int), `date` (real-world close date), `in_game_time` (in-fiction span), `level` (party level at close), `level_up` (bool), `xp_delta` + `xp_total_after` (ints, if using XP; omit for milestone), `one_line` (the brief's headline). Edges use the **temporal predicates** below.

---

## Relationship vocabulary (controlled)

Edges use predicates from this list. **Store each edge once**, on whichever object most naturally "owns" it; the extractor derives the inverse automatically (shown in parentheses). Do **not** hand-write both ends.

**Spatial / containment**
- `located-at` (inv: `location-of`) — object is at a location
- `part-of` (inv: `contains`) — sub-location / component within a parent
- `connects-to` (symmetric) — location adjacency / travel link

**Possession / creation**
- `held-by` / `kept-by` (inv: `holds` / `keeps`) — current bearer/keeper
- `given-by` (inv: `gave`) — who gave it
- `made-by` (inv: `made`) — who made/created it

**Social / organizational**
- `member-of` (inv: `has-member`) — person belongs to a faction
- `leads` (inv: `led-by`) — leadership
- `ally-of` (symmetric); `rival-of` / `opposes` (inv: `opposed-by`)
- `parent-of` (inv: `child-of`); `mentor-of` (inv: `student-of`); `bonded-to` (symmetric, a close personal tie)
- `of-race` (inv: `race-of`) — a pc/npc/creature belongs to a race/species (stored once on the pc/npc/creature; the race node derives `race-of`)
- `of-creature` (inv: `creature-of`) — an npc *is* a creature of the bestiary (stored once on the npc; the creature node derives `creature-of`)

**Story / capability**
- `appears-in` (inv: `features`) — object figures in a quest/location
- `wields` (inv: `wielded-by`) — a pc/npc/creature/race has an ability
- `tied-to` (symmetric, generic association); `related-to` (symmetric, last-resort)

**Temporal / session** (edges from a `session` node)
- `introduced` (inv: `introduced-in`) — the session first brought this object on-page
- `advanced` (inv: `advanced-in`) — the session moved this quest/thread
- `featured` (inv: `featured-in`) — the session was prominently *about* this entity
- `follows` (inv: `followed-by`) — this session follows the previous one in time (add only once the prior session also has a node, so it resolves)
- `resolved` (inv: `resolved-by`) — the session **closed** this quest/thread (stronger than `advanced`). Mark the closing session edge `resolved` AND flip the quest `quest_status` together; `_tools/check_consistency.py` cross-validates the pair.

**Discipline:** predicates are a closed vocabulary. If a relationship genuinely needs a new predicate, **add it here first** (with its inverse), then use it — never coin one ad hoc in a file (anti-confabulation, sister to sentinel-11).

---

## Embedded-block discipline

1. The `## Data` block goes near the top of the file, after the title/subtitle, before the first prose section. Header shape:

   ```
   ## Data
   *Structured record for the object graph. See `{relative-path}/_schema.md`. The prose below is the human source of truth; this block mirrors its key facts.*

   ```json
   { ... }
   ```
   ```

2. The json must be valid JSON (double quotes, no trailing commas, no comments inside the block).
3. The block **mirrors** the prose — when status/relationships change in the prose, update the block in the same edit (beat-triggered, like all canon).
4. `dm_reserve` flags existence only; relationship targets and notes here are player-safe (no reserve content in the Data block).
5. Integrity markers and FILE-START/END discipline are unchanged — the Data block is body content, never above FILE-START or below FILE-END.
6. **Enum discipline:** the per-domain enum fields (`quest_status`, `alignment_to_party`, `tier`, `zone_type`, `visit_status`) are closed base-vocabularies, sister to the predicate vocabulary: if a state genuinely needs a new base value, **add it here first**, then use it. A base may carry a free qualifier after it (" · …" or "(…)"); `_tools/check_consistency.py` validates the base token and errors on an unknown one.

---

## Quest triggers (machine-readable firing conditions)

Optional `triggers` array on a quest's `## Data` block, the structured echo of the prose `## Triggers (read this file WHEN)` section. Each entry is `{ "on", "value", "fires" }`:

- `on: "date"`        — `value` a calendar date ("16th day of the first month, year 1"); fires on/after that day.
- `on: "location"`    — `value` a location id ("location:rivertown"); fires in that place or its sub-locations.
- `on: "npc-contact"` — `value` an npc id ("npc:innkeeper-mara"); fires when that NPC is present (not off-page).
- `on: "flag"`        — `value` a standing-flag keyword ("bandits-active"); fires while that flag reads live.
- `fires` is a short player-safe note on what the trigger should surface.

`_tools/threads_due.py` reads these against the live scene and prints what is due. Keep triggers in sync with the prose list, and keep reserve content out of `fires` (player-safe only).

## Quest pull-conditions (machine-readable reach-conditions)

Optional `pull` array on a quest's `## Data` block — the structured echo of an intentional, pre-written "the world reaches TOWARD the party" arrival (the pull-engine; see `DM_GUIDE.md ## PULL-ENGINE`). Most pulls need NO block — `_tools/pull_due.py` derives candidates automatically from owed/quiet/clock. A `pull` block PINS a deliberate arrival on a thread that earns one. Each entry is `{ "when", "vector", "from", "register", "why" }`:

- `when`     — ripen-condition: `"stale:N"` (cold >= N sessions) | `"clock:full"` | `"owed"` | `"flag:<kw>"`.
- `vector`   — how it arrives, in-world: `"letter" | "messenger" | "rumor" | "npc-arrival" | "ambush" | "omen"`.
- `from`     — the source: an npc id (`"npc:innkeeper-mara"`) or a location id.
- `register` — where it may land: `"town"` (settlement/downtime) | `"wilds"` (on the road / in the field) | `"any"`.
- `why`      — one player-safe line, rooted in already-named canon (anti-confabulation; never reserve content).

`_tools/pull_due.py` reads these against the live scene and lists pinned pulls whose `when` looks met. Never pin a pull on a sealed/firewalled thread — the engine excludes them.


## Field discipline — the ONE-BODY contract

Every RULE has exactly ONE canonical body — one file section that states it in full. Every other mention is at most one line plus a pointer to that body. When a ruling changes, the canonical body changes and the pointers survive unchanged. The table's binding rules have their one body in `CLAUDE.md ## 5`; the XP-visibility rule has its one body in `canon/world-rules.md`; the close procedure in `canon/session-close.md`. A pointer is written as the backticked path followed by `## heading` inside the same backticks, so `_tools/boot_check.py` can resolve it.

<!-- FILE-END · S0 · 2026-11-29 -->

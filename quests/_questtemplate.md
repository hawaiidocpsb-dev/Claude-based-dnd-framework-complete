<!-- FILE-START · S0 · 2026-11-29 -->

# Quest Template — Instructions for the DM

This file governs how to create and maintain quest files. Read it before creating any new quest file.

> A quest must EARN its file by clearing the **bar** below, and must SHOW its answers as required sections. The headline rules: **no significant stake → no quest;** every quest carries a named **Reward** and named **Paths**; **Triggers** are required for any live quest. Personal/downtime threads (a character's private goal, a personal tie, a long-term project) are tracked but exempt from the adventuring bar — the thread itself is the point.

## What a Quest Is Here

A quest is the **player-facing, objective-bearing** view of a live thread: what the party is trying to do, what's at stake, where it stands, who/what is involved, the roads through it, and what it pays out. The readable surface; deep plot canon lives in the quest's own DM-Reserve block and in `DM_GUIDE.md`. Keep the firewall: player-facing sections carry only what is on-page or party-known.

## Quest Types
**Main** (campaign-spine), **Side** (meaningful but not spine-critical), **Faction** (tied to an organization's agenda), **Personal** (tied to one PC's story), **Antagonist** (the villain's plan; mostly DM-reserve, often sealed).

## THE BAR — answer all seven, in plain words, before the file exists

**Q1 — THE STAKE (the gate).** What does the party (or a PC) stand to lose, or win, that they *care about*? A person, a place they value, their reputation, a payday they need, a wrong they can't ignore, a threat to home. The test is "what is it to them?" — never "is this interesting?" **A mystery's identity is not a stake** ("who is the masked lord?" is curiosity; "a power means to burn the village that sheltered you" is a stake). **THE GATE (hard):** if the honest answer is "nothing — it'd merely be neat to know," do NOT create the quest; down-file it as a one-line note and let it prove itself by recurring. **CARVE-OUT:** personal/downtime/relationship threads are exempt from Q1's gate and from Q3/Q4.

**Q2 — THE HOOK.** Why would the party *want* to pull on it? The specific pull that makes them lean in. Write the rumor/opening that actually lands.

**Q3 — THE PATHS (player agency).** At least TWO–THREE genuinely different roads through, each with a cost. The clean spread is **talk it · sneak/work around it · fight it**, each trading something away. Robustness rule: never hang the whole thread on one object/person/event that ends it if it falls one way — require the *majority* of pieces, so the thread bends instead of snapping.

**Q4 — THE REWARD.** What does finishing it GIVE the party — named up front, worth the candle? Classes (mix freely): **material** (coin, an item), **strategic** (an ally, a stronghold, a lever, a safer flank), **relational** (a bond, a debt discharged, someone freed), **knowledge** (a true answer, a craft), **world-state** (a place healed, a threat ended). A heavy stake with a thin payout is a chore.

**Q5 — DONE LOOKS LIKE.** In plain words, what counts as finished? If you can't describe done, it's a standing flag, not a quest.

**Q6 — WHAT WAKES IT (triggers).** What date / place / person / flag brings it back? Every live quest MUST carry at least one working trigger the resolver can read (`_tools/threads_due.py`), in the Data block AND the `## Triggers` prose. Prefer a specific person-contact or place over a vague flag; at least one trigger should be able to bring the quest TO the party (a clock-fill, a world-move, a letter/messenger), not only wait for them to wander in.

**Q7 — WHO MOVES IT, AND WHAT GOES WRONG.** *Who moves it:* **the party moves it** → no clock. **the world moves it** → a clock on `DM_GUIDE.md ## watch-clocks`. **it moves on its own feeling** (personal thread) → no clock, no schedule. *What goes wrong:* trouble comes from something already named in the story, never invented to raise stakes; costs are real but bounded (bruises, not amputations — table-adjustable).

## Where quest ideas come from (look here before inventing)
Player table-talk and stated goals; promises already made; questions the files already ask ("Unknown to the Party"); the world's own patterns extended; real trades/crafts learned properly; the campaign's own past (dropped threads); what the NPCs are already doing off-screen (the clocks pace exactly this). Published DM craft advice worth a web-search at design time: "secrets and clues" prep (any three of five clues is enough), the Three Clue Rule (every conclusion findable three ways), and "draw maps, leave blanks". The ladder to keep in view: **rumor → investigation → confrontation → consequence.**

## The `## Data` Block · naming · finishing steps

- `id` is `quest:<slug>` (filename minus `quest-` and `.md`). Quest fields: `quest_type`, `quest_status`, the `triggers` array (REQUIRED for live quests), optional `pull` array. Update in the same edit as the prose.
- File naming: `quests/quest-qNN-<short-label>.md`.
- Finishing steps (same sitting): add to `quests/_questindex.md` (bullet + table); cross-link involved npc/faction/location files; safe python write with both markers; run `python3 _tools/graph_extract.py` (no orphan); write the clock decision down either way; record the new quest in the session brief. On finish: flip `quest_status` AND record the closing session edge (the checker verifies the pair).
- Forward-state (live quests) — kept current at every close the quest is mentioned: the player-safe `NEXT (player-safe):` lead in `## Leads`, AND the `NEXT BEAT (seed):` entailment in `## DM Reserve`.

## File Integrity
Open with FILE-START, close with FILE-END; bump both stamps every edit; FILE-END is the genuine last line — append progress ABOVE it.

## Quest File Template
Sections marked ★ are REQUIRED and carry the bar's answers onto the page.

````markdown
<!-- FILE-START · last-write S{N} · {date} · INTEGRITY MARKER ... -->

# <Quest Title>
*<type> · <status>*

## Data
*Structured record for the object graph. See `../_schema.md`. The prose below is the human source of truth; this block mirrors its key facts.*

```json
{
  "id": "quest:<slug>",
  "name": "<Quest Title>",
  "kind": "quest",
  "type": ["quest"],
  "quest_type": "<main | side | faction | personal | antagonist>",
  "quest_status": "<live | long-range | dormant | resolved>",
  "status": "<live | long-range | dormant | resolved>",
  "last_confirmed": "S<N>",
  "tags": [],
  "dm_reserve": false,
  "relationships": [
    { "type": "features", "target": "npc:<slug>" }
  ],
  "triggers": [
    { "on": "<date|location|npc-contact|flag>", "value": "<...>", "fires": "<player-safe note>" }
  ],
  "file": "quest-<slug>.md"
}
```

## The Stake — why they care  ★ REQUIRED (the gate)
*What's at risk that the party/PC would hate to lose or want badly. If this can't be filled honestly, the quest should not exist. (Personal/downtime threads: write "carve-out: personal thread; the goal/bond is the point.")*

## Hook / How It Opened  ★ REQUIRED
## Current Objective
*The single most useful line in the file — what they're trying to do now, plain.*

## Paths — how it can go  ★ REQUIRED
*Two–three genuinely different roads, each with its cost (talk · sneak · fight). No single point of failure.*

## Reward — what finishing it gives  ★ REQUIRED
*Named up front: material / strategic / relational / knowledge / world-state.*

## The Clock / What Worsens  *(only if the world moves it)*
*Visible escalation steps as the clock fills — first sign, worse, worst, in order.*

## Status & Progress
## Key NPCs / Locations / Factions
- [Name](../npc/npc-<name>.md) — role

## Triggers (read this file WHEN)  ★ REQUIRED for live quests
*Mirror of the Data-block triggers, in plain words. At least one should be able to bring it TO the party.*

## Leads / Open Threads
*For a LIVE quest the FIRST line is the player-safe NEXT lead, kept current at every close it's mentioned:*
*`NEXT (player-safe): WHEN <trigger> -> <safe next-step the party can act on>.` The prepared scene itself is a spoiler — it lives in DM Reserve.*

## Resolution
*(only when resolved)*
## Canon
## Notes
*Render-discipline, pacing, the clock decision ("clocked" / "not clocked because…").*
## DM Reserve
*The DM reads; the players do not. The hidden incentive, endpoints, reveal-triggers.*

[DM-RESERVE-START]
*NEXT BEAT (seed) — kept current at every close it's mentioned:*
*`NEXT BEAT (seed): WHEN <trigger> -> <what the WORLD does / the prepared next scene, 1-3 lines>.` Divertible by play, NEVER the party's choices, never a railroad. For a SEALED quest the WHOLE next lives here and stays off every player-facing board.*
*(rest to be populated)*
[DM-RESERVE-END]

<!-- FILE-END · last-write S{N} · {date} · INTEGRITY MARKER ... -->
````

*This template is instructions for the DM — no session-close stamp unless the structure changes.*

## Report-discipline — SEALED quests are INVISIBLE to the players
When composing ANY player-facing quest board / list / brief / report, OMIT sealed (`quest_status: sealed`) and `dm-only` quests ENTIRELY — **not even the name.** Stricter than sentinel-13: for a sealed quest, even its existence does not appear in front of the players. The live/non-sealed board is fine to show.

<!-- FILE-END · S0 · 2026-11-29 -->

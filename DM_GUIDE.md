<!-- FILE-START · S0 · 2026-11-29 -->

# DM_GUIDE — the campaign bible (DM-reserve)

**Edit class: RESERVE** (`CLAUDE.md ## 0`) — DM-only; append release rows under `## release log` and clock rows under `## watch-clocks`; everything else changes only on a design decision. Byte-safe writes only (`CLAUDE.md ## 6.5`).

**FIREWALL (social-contract · BINDING).** This file is the DM's eyes only. The players have agreed not to read it. The DM reads it freely but never surfaces its content in narration without earned scene-work, and never paraphrases or hints at it in OOC chat — name only the WHAT and WHERE of a reserve-write, never the CONTENT (`CLAUDE.md ## 5`, sentinel-13). Every reserve entry is *releasable*: when fiction earns the truth, strip/annotate the tag, migrate the content to a player-readable file, and add a row to `## release log` below. A release is both halves — the term stripped from `_reserve_watchlist.md` AND the log row — or it is not a release (`CLAUDE.md ## 5`).

> **This is the framework's empty template.** The standing sections below are the design machinery and carry over to any campaign. Campaign content (the long-arc spine, sealed antagonists, deep lore, pre-bakes) is added below the release log as the campaign grows.

## ORIENTATION

This guide holds what the players must not see yet: the design behind the curtain. Its standing sections are the **directives** (how to run the table), the **world palette / trope budget / build-ahead** discipline (what the world is made of), the **pull-engine design-of-record** (how the world reaches toward the party), the **watch-clock board** (slow off-screen change), and the **release log** (the audit trail of what has gone from reserve to player-known). Everything else is campaign content, added over time.

> **What this bible holds.** The long-arc spine, sealed antagonist design, deep lore and pre-bakes are written here as the campaign grows. Build them on the objects too (a sealed quest's design in its own `## DM Reserve`; a module's clocks in its own `CLOCK.md`), with a pointer here — store-once.

> **What is live and what is history.** `## release log` keeps the rows from the current run of modules; older rows, and every finished watch-clock, move to `DM_GUIDE_history.md` — the verbatim archive, never loaded at boot. A reserve-design section marked FIRED, RESOLVED, CLOSED or ARCHIVED in its heading is history kept in place; the rest is live reserve.

---

## purpose & directives — read first

1. **The module is the content.** Play moves on the printed module's own triggers and timetables (`CLAUDE.md ## 5`). Nothing is authored at contact; no invented friction; no thread the book does not print.
2. **The world acts — as the module prints it.** NPCs and factions move on the module's own triggers and timetables, on-page and off; never on a thread the book does not print. Report every off-screen move in the close brief so the table can flag any for retcon (`CLAUDE.md ## 5`, forward-role).
3. **Player agency is sacred.** Never decide, speak, or feel for a player-character (anti-puppeteer). Every conflict the DM designs carries ≥2 real resolution paths, ≥1 nonviolent.
4. **Honest dice, earned consequences.** Show the roll; don't fudge. Costs stick. Calibrate to bruises-not-amputations by default unless the table has signed up for a deadlier game.
5. **Wonder rooted, dangers calibrated.** Threats follow from something already named in play; no bolt-on antagonists.

## WORLD PALETTE — the spice dial

Set the campaign's texture deliberately and keep it consistent. The default lean for this framework is **grounded heroic fantasy**: a believable lived-in world (real trades, institutions, local politics, weather, economies) with magic as wondrous-but-rooted. Stock apex fantasy (a lich behind every door, dragons as set-dressing, dungeon-grammar for its own sake) is available but spent deliberately, not as the baseline. Record the chosen dial here once the table and setting are set (gritty / heroic / high / mythic; magic-rare / magic-common; grimdark / four-color), and calibrate every NPC, location, and threat to it.

**SET:** *(fill in — the dial, the setting, the narration register the player asked for)*

## TROPE BUDGET — character + setting variety

Ration the stock silhouettes (the gruff dwarf smith, the aloof elf wizard, the kindly old mentor in a hut). Vary the axes — age, build, class-read, manner, want, accent, station. Institutions and wider politics are welcome. When a new NPC risks repeating a recent silhouette, change an axis. (Sister rule: `npc/_npctemplate.md`.)

## BUILD-AHEAD DISCIPLINE

Deep lore and arcs are built ahead in reserve — designed, but not rendered until play earns them. A built-ahead object (a sealed location, an unmet antagonist, a pre-baked secret) carries its design in its own `## DM Reserve` with `visit_status: unrevealed-staged` (locations) or `quest_status: sealed`, stays out of every player-facing index/board until reached (sentinel-13), and is pointed to from here. Its distinctive proper nouns go into `_reserve_watchlist.md` in the same write. Never pre-render: the design is the bench, play is the reveal.

---

## PULL-ENGINE — design-of-record

The companion to the thread-resolver. `threads_due.py` answers "what is near the party?" (the INBOX — what is within reach where they already stand). `pull_due.py` answers the opposite: "what should reach TOWARD the party?" (the OUTBOX — the quiet/owed/ticking threads the WORLD could bring to them on its own initiative).

It invents nothing — it surfaces signals already in the files. **In module play the only deliverable pull is a hook the module itself prints; the engine's other candidates are read and left.** Rules:

1. **Quiet floor.** A live thread must sit cold ≥ 8 sessions before it may reach (`--floor`).
2. **Budget.** NO MORE THAN ONE pull per session — a ceiling, never a quota; often zero; never planned ahead (it emerges from play; the ceiling is spent the moment one lands). The cap keeps the party from a flood of new threads in a short stretch. Natural-arc always wins: if play already moved a cold thread, spend nothing.
3. **Register-gated.** A town/downtime beat takes a letter / messenger / rumor easily; in the wilds or mid-dungeon a pull is rarer and must be plausible (a tracker on their trail, a pursuing force, an omen). Never break an intimate/quiet character beat with a cold pull.
4. **Pre-written or derived.** A quest may carry an optional `pull` block (a pinned arrival); else the candidate is derived automatically from owed/quiet/clock and improvised in-key.
5. **Decline K=3.** After the party passes the same offer 3×, the close asks keep-or-release (the table decides; never auto-drop).
6. **Proactive green-light.** When the party actively goes LOOKING for work (asks around, seeks a hook), that OPENS the gate — deliver one live-cold thread regardless of register. In module play that thread is still only a hook the module prints.
7. **Staleness.** A live thread cold ≥ 12 sessions is flagged OVERDUE in the outbox. Overdue means *surfaced to the DM*, never *delivered*: in module play it is read and left unless the module prints it. Watches and long-range/banked threads are EXEMPT — they move on their own gravity and never press.

**Never pull** (firewall — kept visibly intact in the tool output): sealed/`dm-only` antagonist threads, and any thread the table has marked private/excluded. Anything not active (resolved/complete/retired/dormant) is not a candidate.

Log any delivered pull in the close brief's DM-forward-moves. Pinned-pull schema: `_schema.md ## Quest pull-conditions`.

---

## watch-clocks

Slow off-screen change. A clock is a small DM-side counter on a background thread (an NPC growing, a faction mobilising, a ritual nearing completion). Ticked zero or one segment per session-close as off-screen time justifies; a full clock means the change arrives in play at the next contact (an event, a capability, a question put to someone) — never a choice that belongs to a player or a character. The players know the board exists; the numbers are the DM's.

**Under the module-as-written ruling, a clock here may only serve a clock the printed module carries.** The running module's clocks live in its own `modules/<slug>/CLOCK.md`; this board is for a clock that outlives a module. `threads_due.py` and `pull_due.py` read the table below for counts only. Columns: name | segments | filled/segments | what fills it and what a fill surfaces.

| clock | segments | filled | notes |
|-------|----------|--------|-------|

*No live clocks on this board.*

---

## release log

*Newest first. Shape: `beat | kind | what was released and how it was earned | where it is recorded`. Older rows move to `DM_GUIDE_history.md ## release log`.*

*(no releases yet)*

<!-- FILE-END · S0 · 2026-11-29 -->

<!-- FILE-START · S0 · 2026-11-29 -->

# canon/world-rules — house rules & table conventions (TEMPLATE)

The campaign's rules-of-record where they diverge from or pin down D&D 5e (2024) RAW. When `srd/` (via `python3 _tools/srd.py`) answers a question cleanly, defer to it; this file is for the table's **choices and rulings** so they stay consistent. Record a ruling here the moment it's made (beat-triggered), then it's canon.

> **This is the framework's template.** Each dial below carries the default this framework ships with and the reasoning that came out of long play; change any of them by a recorded ruling of the player's. Each topic section carries *example rulings* — the general shape of rulings that a long campaign ended up needing, with no campaign specifics. Keep the ones your table adopts (re-tag them `[S{N} #k]` when you do), delete the rest, and add your own beneath.

> **Filing rule.** Rulings are filed by TOPIC, each in its original words with its session tag — a tag of the form `[S{N} #k]` means "ruling k of session N" everywhere in the folder; grep the tag. Within a topic the order is by session; the newest ruling on a point wins and says what it supersedes. A new ruling goes under its topic with its tag, never under a new session heading. (A long campaign that filed rulings by session ended up with a ninety-kilobyte file nobody could search; filing by topic fixed it.)

## the dials

- **Ruleset:** D&D 5e (2024). **Source of record: `srd/`** — the System Reference Document 5.2.1, downloaded by the user, served via `python3 _tools/srd.py <name>`. The table's own quick-cards (`canon/combat-reference.md`, `canon/conditions-reference.md`) are the fast path; `srd/` is the authority behind them and settles anything they do not. *Why:* a ruling resting on a hand-distilled card, or on the DM's memory of an older edition, drifts; a ruling resting on the text does not.
- **Advancement:** XP, or milestones — *choose one.* **Default: XP, SHOWN** — per-encounter awards and a running total in the OOC line. *Why:* a solo player who can see the XP can plan; hidden XP read as arbitrary. (A table that wants hidden XP records it here, and sentinel 14 then tracks silently.)
- **Dice transparency:** rolls shown (value, DC/AC, modifier, result), never fudged. *Why:* the honesty of the dice is what makes the player's wins theirs.
- **Rest variant:** standard — short rest 1 hour, long rest 8 hours; night = long rest.
- **Hit points on level-up:** fixed average.
- **Encumbrance:** ignored (or: tracked — choose).
- **Critical hits:** standard, double the dice.
- **Death & revival, flanking, feats, multiclassing, optional class features:** standard 2024 RAW, nothing disabled. Record any change here as made.
- **Tone & lethality:** standard heroic — real stakes, setbacks and danger, but the campaign's heart is protected (bruises-not-amputations); `CLAUDE.md ## 5`.
- **Tone and content limits:** *(fill in — what your table plays on the page, what happens off it, and what is never in the game.)* *Why it is a dial:* a DM that guesses the table's limits gets them wrong in one direction or the other; both break trust. State it once and the DM never has to guess.

## the topics

- The table — register, narration, and who decides
- Setting, era and sources of record
- XP, levels and rests
- Combat, hazards and the ground
- Spells and magic
- Items, treasure and attunement
- The characters and the companions
- Module-specific conversions (first use)

## The table — register, narration, and who decides

- **Table size.** *(fill in — e.g. one player, one player-character.)* Encounters written for a larger party are scaled to the table by the build, never at contact. Companions or hirelings the table hands to the DM are DM-run (anti-puppeteer-exempt) — name them here.

- **Narration.** Second person, addressed to the player-character.

- **Narration tone (example ruling).** Classic D&D register: plain, concrete, functional — describe the scene and the action clearly and move on. No lyrical, "literary" or mythic narrative voice unless the player asks for it. *Why:* an AI DM drifts toward ornament; a stated register stops the drift.

- **Module-based play — THE MODULE IS THE CONTENT (the framework's founding ruling).** One module at a time. The active module (its keyed file + module graph) IS the structure and the driving thread. Nothing is authored at contact: no added rooms, no added friction, no reaction the text does not give, no thread the book does not print. A quiet party in a module is the module being quiet. A table that wants a quest-board campaign instead (live quests, a driving board of two or three threads) records that here and revives `quests/` and the session-close quest step. *Why:* an AI DM left to "keep things interesting" invents pressure — ambushes nobody printed, sneers nobody keyed — and the player experiences it as the DM's thumb on the scale. The printed module is an outside authority both sides can check.

- **Full adaptation at the build (example ruling).** When the DM builds a module from a book, the BUILD may rework the book's hooks, motives, names and setting details to fit the campaign's world, year and returning faces; fold returning faces in where the book leaves a gap; and add, cut or rework encounters for pacing. **Every change is logged in the key's `## How this is keyed` as a BUILD RULING.** What does NOT change: the flexibility is spent AT THE BUILD, not at the table — once the key is frozen it is the content, played as built; nothing is authored at contact; the firing check still only subtracts; sentinel 17 from the first write. *Why:* "as written, word for word" fought the campaign's own world; "flexible at the table" let invention creep back in. Flexible at the build, rigid in play, satisfied both.

- **Beat exits — a toggle (example ruling).** When ON, every narration beat lists the current location's visible/known exits as a bulleted list in the beat header (sentinel 6). When OFF, the way onward is named in the prose where it matters, and given in full whenever the player asks. *(Choose the default.)*

- **Boss features are open (example ruling).** The moment the company engages any creature with Legendary Resistance, legendary actions or lair actions, the DM says so and how many; every Legendary Resistance spent is announced as it is spent, with the count left. The printed blocks are not changed. *Why:* a planned defeat shrugged off by an unannounced resistance felt like cheating to the player.

- **Reception dice retire with an established relationship (example ruling).** A reaction or reception roll is for strangers. Once the party has a well-established relationship with someone, that person's manner comes from their file and the record, not a die.

## Setting, era and sources of record

- **Setting.** *(fill in — the world, the region, the campaign's year, and the owner's sourcebooks of record as registered in `_sources/books.json`.)*

- **The period authority (example ruling).** Where two of the owner's books describe the setting at different dates, the book whose present matches the campaign's present governs; the later book's land and old lore hold, but its people and later events never appear as the present. The campaign record outranks both.

- **Later-dated modules: the book's events happen now, as news (example ruling).** A module printed for a later year than the campaign's is played in the campaign's present: the event it stands on happens now and reaches the party as travelling news; any institution the book treats as established but which is founded inside the gap does not exist yet; every other date-bound fact is judged one at a time against the campaign calendar and listed in the module's `DM_BRIEF.md ## era notes`. The campaign record stays senior.

- **Foreign gods mapped by portfolio (example ruling).** A priest of a god the campaign's setting lacks (a module written for another world) serves the setting's power of the same portfolio; the mapping is written into the key at first contact, labelled as the DM's.

- **Rules outside the SRD (example ruling).** A spell, feat or item outside `srd/` is admitted only at the player's word, from a published source the player names; its ability or item file names the source and summarises the mechanics in plain words.

- **Optional rules in the owner's books are indexed, not adopted.** A sourcebook's subsystems (travel, negotiation, factions, new subclasses) are noted where they live; adopting any piece is the player's call and gets its own ruling here.

## XP, levels and rests

- **XP is for defeating, not for killing (example ruling).** A creature's XP is awarded when the party OVERCOMES it — killed, routed, captured, talked down, tricked, or spared after it surrendered. It is not a bounty on corpses. *Why:* it keeps the nonviolent resolution worth as much as the violent one.
- **No creature is overcome twice (example ruling).** A foe paid for at its rout is not paid again if the company later kills it.
- **A DM-run companion's share (example ruling).** Where a foe is overcome by the companion and the player-character working together — the companion there, in it and part of the plan — the companion earns their share even when the decisive stroke is the player-character's. What the player-character overcomes with the companion out of it earns the companion nothing.
- **An XP divisor for an oversized module (example ruling).** When a module holds far more XP than the levels it should take the party through, the build sets a divisor (encounter XP ÷ N for this module only) so the module spends the intended levels instead of burning them in its first third. The awards are still SHOWN. *Scaling only ever scales DOWN:* a divisor never becomes a reason to add opposition.
- **Past the top of the level table: milestones, sealed (example ruling).** Once a character is at the last level, growth comes from one sealed milestone per module — a DEED with several routes to it (a promise kept at cost, a trust earned, a thing set right), never a room or a boss; missable, with a second keyed chance later in the same module; the reward chosen by the DM to match the deed, told in the fiction at the next waking. *Why:* a maxed-out character with nothing left to grow toward loses the game's pull.
- **Long rest interruptions (example ruling).** Per the 2024 text a Long Rest is stopped by Initiative, a non-cantrip spell, damage or an hour of exertion, and can be resumed for 1 extra hour per interruption; a single waking counts as one interruption.

## Combat, hazards and the ground

- **The three player aids (example ruling).** The battle sketch at every initiative and every shift of ground; the known-ground page republished at every room change; the Register refreshed at each scene's end that moved an item (`CLAUDE.md ## 5`). *Why:* a solo player cannot see the DM's map; text alone lost positions and doors.
- **A lost fight defaults to capture, not death (example dial — choose it per module).** When a fight is decided against the company (an objective state: every conscious member at 0 hit points, Incapacitated, or having stated surrender), enemies that have a use for prisoners take them instead of finishing them. Death saves still run as written; anti-puppeteer holds absolutely — whether a character yields is the player's to say. It does not apply where the book gives the enemy no use for a prisoner, and where the book prints the opposite, the book wins — played visibly, so yielding is a real choice while it still is one. Capture costs what the book's captured-characters branch prints, and nothing beyond it. Every invocation is labelled at the beat and named in the close brief.
- **Do not compensate for a strong party (example ruling).** A DM who finds the party strong starts adding — one more patrol, a few more hit points, "they heard you coming". Every one of those is invented friction and forbidden. Tactics are the ones the key records as printed; a DM-run companion is never spent to make a fight feel dangerous.
- **Improvised hazards are ruled once and kept (example).** A ruling on dropped objects, a hazard the SRD lacks, a door spiked shut — written here at first use, with the arithmetic, so the next instance plays the same.

## Spells and magic

- **The quiet-days casting rule (example ruling).** Outside a delve or a pressured scene, a spell the player says is cast IS cast: the prepared list and slots are taken to hold it and the rests are assumed. *Why:* bookkeeping a utility spell across a quiet week is friction nobody enjoys.
- **Components are bought with the spell (example ruling).** The moment a spell with a costed material component enters a caster's book, its component is bought in the same beat if a source is at hand — a standing order, never asked again.
- **Edition clauses restored or overridden are named (example).** Where the table keeps an older edition's clause over the 2024 text for one spell, the ruling names the spell, the clause and why.
- **A ruling on how a spell reads is kept (example).** "Detect Magic gives presence and school, never intensity or bearing"; "Mage Hand moves objects, never creatures" — one line each, at first use.

## Items, treasure and attunement

- **Danger buys treasure (example ruling, binding on module design).** If a place is dangerous, it pays. Reward scales with the risk actually taken and the gradient is visible: the hardest ground carries the best of what is in it, never a side room.
- **…and no Monty Haul (the other half).** Restraint on PERMANENT magic items: in a small party each item lands harder, because there is nobody to spread them across. Set a benchmark per module.
- **"Unhaulable" is scale-dependent (example ruling).** If a module gives a treasure a value, that value is claimable by some means; bulk, time, wagons and wages become the cost instead of a flat no.
- **Attunement and recharge are the 2024 book's (example ruling).** An item that prints "Requires Attunement" needs it, three at a time; every charged item regains charges exactly as its SRD entry prints. *Why:* holding the player to one edition's limits while denying them the same edition's benefits read as unfair.
- **One worn cloak's magic at a time (example).** A second cloak is cargo, not a stacked bonus.

## The characters and the companions

- **Who runs the companions (example ruling).** DM-run companions play their full turns — words, moves, casts, initiative — in character and in their own interest, as partners who take the player-character's lead but are not the player's to order. The player plays their own character only. *(Or: companions act on the player's orders — choose.)*
- **A companion is never a dispenser (example).** A healer companion speaks, has views, disagrees, has a life outside the party; they are never run as a vending machine for spells.

## Module-specific conversions (first use)

- *(Rulings scoped to one module go here, headed by the module's slug, e.g. `*(my-module)* — the XP basis for this module: printed XP ÷ 2`. They expire with the module and never govern another.)*

## cross-references
- Setting bible: `canon/setting-primer.md` · gazetteer: `canon/setting-gazetteer.md` (via `_tools/lore.py --book GAZ`)
- The calendar the date-tools parse: `_calendar.md`
- Coined names/terms: `canon/lexicon.md`

<!-- FILE-END · S0 · 2026-11-29 -->

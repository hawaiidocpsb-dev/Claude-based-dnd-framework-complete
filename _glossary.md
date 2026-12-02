<!-- FILE-START · S0 · 2026-11-29 -->

# _glossary — plain words for the rule-file jargon

**Edit class: RULE** (`CLAUDE.md ## 0`) — reference; add a line when a rule file coins a term, never during play.

This file is a DM-aid: one plain sentence per working term used by `CLAUDE.md` and the other rule and procedure files. It is NOT story canon — the game's coined names live in `canon/lexicon.md`. If an instruction term reads ambiguous, check here before guessing.

## the game loop
- **session** — one sitting at the table, boot to close.
- **scene** — one continuous stretch of story (one place, one company, one mode); a new scene opens on a location change, a real time skip, a major arrival or departure, or an explicit cut.
- **beat** — one turn of play; numbered S{session}.{count}, counting up on every narration turn, never reused.

## files and state
- **object file** — one Markdown file per thing in the world (PC, NPC, place, item, quest, faction, creature, race, ability); the prose is the truth and the Data block mirrors it.
- **Data block** — the JSON block in every object file that the tools read; it must match the prose around it.
- **the graph** (the CAMPAIGN graph) — `_tools/graph.json`, built by `graph_extract.py` from every Data block; used to find what is connected to the current scene. Not the module graph (below).
- **the item inventory** — `state/inventory.json`, the one place that says where every item is, edited only through `python3 _tools/inventory.py`; the markdown table in `items/_itemindex.md` and the Register are rendered from it.
- **status card vs stat card** — the *status card* is `_RESUME.md` (where the party is, the next beat, the mechanics snapshot); a *stat card* is one character's player-safe page, `_art/player/statcard-<slug>.html`, from `sheet.py card`.
- **the company ledger** — `state/company_ledger.md`: the COIN book — sales, splits, the fund, what each partner is owed. Not items. "Ledger" alone means this file; the item side is **the inventory** (the two were renamed apart to end a collision).
- **the sheet data** — `state/sheets/sheet-<slug>.json`, one per character: the one place the numbers live (hp, slots, XP, resources, prepared list, running effects), edited through `python3 _tools/sheet.py`; the markdown sheet's numbers block, `_RESUME.md`'s mechanics block and the per-character stat card page (`sheet.py card`) are rendered from it.
- **the party ledger** — `state/char.md`: the at-a-glance party-level record (roster, levels, treasury, marching order, milestone/XP). Each PC's full sheet lives in its own `pc/pc-<name>.md`.
- **store-once** — record a fact in exactly one authoritative place and point at it from everywhere else, so copies cannot drift.
- **history file / rotation** — when a live file accretes too many old per-session sections, the older ones move to a companion `*_history.md` (pulled on demand only); nothing is deleted.
- **integrity markers** — the FILE-START first line and FILE-END last line in every file; if either is missing or cut short the file was truncated. A `.md` marker line must END with its closing `-->`.
- **byte-safe write** — editing campaign files via bash python (exact-match replace with a uniqueness assert; verify markers and zero null bytes after every write); some agent edit tools can corrupt these non-ASCII files.
- **manifest / snapshot** — a record of every file's size and hash taken at session close; verified at boot to catch files that shrank between sessions.
- **load-check** — the discipline of identifying and loading every file a scene needs BEFORE writing the scene; logged to `scratch/_dm_load_check.md`.
- **warm load / candidate set** — loading the opening scene's likely files in one batch at boot (warm), chosen from the graph's neighbours of the scene (the candidate set).
- **anchor_date** — the current in-world calendar date, kept machine-readable in `state/scene.md` for the date-trigger tools.
- **brief** — `sessions/s{N}_brief.md`, the one-page canonical record of a finished session. Three things carry the word: this session brief (a RECORD), the DM brief below (a module's INSTRUCTIONS), and the ingest briefs in `_tools/ingest/` (PROMPTS handed to subagents). Unqualified, "the brief" means the session brief.
- **load-bearing** — a fact or rule other things depend on; breaking it breaks more than itself.
- **the boot set** — the six files read at every session start (`_RESUME.md`, `CLAUDE.md`, `_INDEX.md`, `_schema.md`, `DM_GUIDE.md`, `_glossary.md`), checked together by `_tools/boot_check.py` against `_tools/boot_manifest.json`.
- **edit class** — what kind of file it is and who may change it (`CLAUDE.md ## 0`): RULE (reference, changed only on a ruling), CARD (rewritten by the close), CONTRACT (extend-only), RESERVE (DM-only, append rows).
- **status token** — the bracketed word at the head of every standing-flag line: `[STANDING]` (true until changed), `[LIVE]` (moving now), `[SEALED]` (DM-reserve), `[VERIFY]` (check before relying on it).
- **open call / C-S{N}-{M}** — a numbered row in `state/open_calls.md`: an order not yet carried out, a debt or promise in the story, a forward-move the DM owes, or the player's real decision; OPEN until a beat stamps it DONE. Its *touched* stamp is the last session it was acted on; five sessions untouched fails the close (the age gate).
- **standing order** — one line in `state/standing_orders.md`: a rule the player set that holds until they change it (it keeps its C- id); not pending business, so it never ages.
- **the Register** — the player-facing page of everything the company owns, rendered from the inventory by `inventory.py register`.
- **one body** — the single file section where a rule is stated in full; every other mention is a one-line pointer (`_schema.md ## Field discipline`).

## play discipline
- **sentinels** — the numbered pre-send checklist in `CLAUDE.md` section 4, actually run before every narration turn.
- **anti-puppeteer** — never decide, speak, act, or feel for a player's character; render only the world's response.
- **forward-role** — the matching duty: everything that is NOT a player-character is the DM's to move, on its own clock, including off-page.
- **render / pre-render** — render = write into the live story; pre-render = deciding an open outcome before play reaches it, which is forbidden.
- **canon / coining** — canon: a fact established in play and recorded; coining: a newly minted in-fiction name, logged in `canon/lexicon.md`.
- **bruises-not-amputations** — danger calibration: consequences hurt and heal; they do not gratuitously maim the campaign's core people, bonds, or places (table-adjustable for a deadlier game).
- **bolt-on antagonist** — a threat invented from nowhere for pressure; avoid — threats should follow from something already named in play.
- **firing check** — before a keyed conflict beat fires, ask whether the person still wants it given what play has done; if the motive is gone the beat is subtracted, never added to (`CLAUDE.md ## 5`).
- **the bands** — the outcome bands written down BEFORE a die is cast: what each result range will mean, so the roll is never read backwards; kept in `scratch/_bands_<beat>.md`.
- **Luck pause** — on any d20 of the player's that matters, stop before telling the outcome so they can spend a Luck point (or any reroll feature).
- **event dice** — the campaign's random-encounter rolls for roads and open country; never rolled inside a keyed site, where the key places every encounter.
- **keyed conflict** — a friction beat the module's key prints (a sneer, a refusal, a demand, a test), as opposed to one the DM would invent.
- **montage** — a stretch of time played in summary at the player's request; the one case where the DM may narrate a player-character's routine actions.

## DM machinery
- **DM-reserve / the firewall** — content the players have agreed not to read (`DM_GUIDE.md`, the `[DM-RESERVE]` blocks); it surfaces in play only when the story earns it, and is then formally released (tag stripped; release-log row added). The sealed TERMS live in one file the firewall and the sentinel script both read: `_reserve_watchlist.md`.
- **standing flag** — a one-line entry in `state/standing_flags.md` marking something true across sessions (an active arc, a faction state, a party reputation).
- **thread / quest** — a tracked storyline in `quests/` carrying typed triggers (date, location, npc-contact, flag) the resolver can match.
- **watch-clock** — a DM-side counter on a slow background thread, ticked at each close; a full clock means the thread is ripe — fire it or consciously re-hold it ("fire-or-rehold").
- **pull / the pull-engine** — a thread the world brings TO the party (a letter, a messenger, a rumor, an ambush) instead of waiting for them to walk into it; `_tools/pull_due.py` lists the candidates (the OUTBOX). In module play only a hook the module prints may be delivered.
- **pinned pull** — a pull written in advance on a quest file (who arrives, how, on what condition) rather than improvised.
- **register-gated** — a pull is delivered only where it fits: a town/downtime beat takes letters and messengers easily; in the wilds or a dungeon a pull is rarer and must be plausible (a tracker, an omen, a pursuing force).
- **natural-arc-first** — if the session's own story is already moving, deliver no pull at all; at most one per session even when things are quiet.
- **decline-window (K=3)** — after the party lets the same offered pull pass three times, the close asks whether to keep or release that thread.
- **release** — the two-part act of letting a sealed term go player-known once play earns it: the line stripped from `_reserve_watchlist.md` AND a row added to `DM_GUIDE.md ## release log`; one without the other is not a release.
- **the close** — the end-of-session procedure in `canon/session-close.md`: write everything, walk the flags and calls, refresh the graph, run the checks, git-commit, report (zip, manifest and bundle every fifth close).
- **module as written** — the table's founding ruling (`canon/world-rules.md ## The table`): the printed module is the content; nothing is authored at contact; no invented friction.
- **keyed file** — a module's DM key, `modules/<slug>/<slug>-keyed.md`: every area with its read-aloud, description, EXITS, creatures, treasure and status; the sole authority in play, loaded by section.
- **module graph** — `modules/<slug>/<slug>-graph.json`: the module's sites and areas as nodes, its exits as edges with a confidence tag; the EXITS authority, its `status` updated as rooms are seen and entered. Each node also carries an `art` list — the plates and maps that show it (`{file, shows, spoiler, release}`); `release` is `seen`, `explored` or `never` (DM-only), and `explore.py` puts a released plate on the player page the beat its node reaches that status.
- **DM brief** — `modules/<slug>/DM_BRIEF.md`: the module's instructions to the DM indexed by when they fire, plus its timetables, era notes and open table questions; read at every session-open while the module runs.


## sourcebooks
- **period authority** — when two of the owner's books describe the setting at different dates, the one whose present matches the campaign's present; where they disagree about the present, it governs (`canon/world-rules.md`).
- **future history** — what a later-set book says happens after the campaign's present: DM-reserve, never narrated as the present, never steered toward.
- **later-book only** — a place only the later book describes and the period book neither names nor maps: not confirmed for the campaign's present, so no file and nothing stated as fact until play approaches and the DM rules.
- **lore lookup** — `python3 _tools/lore.py <name>`: one section of a sourcebook archive (or of the campaign gazetteer, `--book GAZ`), by heading, page or text; the archives are never loaded whole. Books are registered in `_sources/books.json`.
- **stale file** — an object file that a session brief features later than the file's own `last_confirmed`; `_tools/stale_check.py` lists them at every close, and the close brings each one current.

<!-- FILE-END · S0 · 2026-11-29 -->

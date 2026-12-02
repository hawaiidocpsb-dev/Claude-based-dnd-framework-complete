<!-- FILE-START · S0 · 2026-11-29 -->

# _INDEX — slim trigger table (non-graph files)

**Edit class: RULE** (`CLAUDE.md ## 0`) — reference; changed only when a file is added, retired or its trigger changes. Byte-safe writes only.

Object files (pc / npc / location / item / quest / faction / creature / race / ability) are **not** listed here — they load via the graph (`CLAUDE.md ## 2`, mechanism a). This table is only for files that are *not* graph nodes: rule canon, voice exemplars, procedures and firewalled DM-reserve. Per-folder object indexes (`npc/_npcindex.md` and the like) exist for at-a-glance lookup but are not auto-loaded.

**Layout:** modules under `modules/<slug>/`; PDFs under `_sources/pdf/`; sourcebook archives under `_sources/text/`; retired material under `_archive/` — `CLAUDE.md ## 6.7`.

## always-loaded (session start) — the order is `CLAUDE.md ## 1`

1. `_RESUME.md` — the status card, first.
2. `state/scene.md` — the live scene.
3. `state/char.md` — the party ledger, plus the sheets of those in the scene (`python3 _tools/sheet.py show <who>`).
4. `state/standing_flags.md`, `state/open_calls.md` (the live ledger) and `state/standing_orders.md` (the standing orders).
5. While a module runs: `modules/<slug>/DM_BRIEF.md` and `modules/<slug>/CLOCK.md` (the module is named in `_RESUME.md`).
6. The integrity gate (`_tools/boot_check.py`, the marker sweep, `_tools/manifest_check.py verify`), then `_tools/threads_due.py` and `_tools/pull_due.py`.
7. The opening scene's warm batch.

Nothing below auto-loads; each line names its trigger.

## rule-canon — load WHEN the trigger fires

- **`canon/world-rules.md`** — house rules, table conventions, and every campaign-specific ruling that diverges from or pins down the 5e 2024 rules (rest variant, encumbrance, the crit rule, dice transparency, the module-as-written ruling under `## The table`, the sources of record under `## Setting, era and sources of record`). Load when adjudicating anything the rules text does not settle cleanly.
- **`canon/combat-reference.md`** — the table's own 2024 combat quick-card, written in your own words from `srd/` (turn and action economy, attack rolls, damage and crits, cover, death saves, grapple and shove). Load when initiative is rolled.
- **`canon/conditions-reference.md`** — the table's conditions card, from `srd/`. Load when a condition lands on anyone in a scene.
- **`srd/` + `_tools/srd.py` — THE RULES SOURCE OF RECORD.** The 2024 System Reference Document 5.2.1 as markdown (the user downloads it; it does not ship with the framework), served one entry at a time: `python3 _tools/srd.py <name>`; `--kind spell|monster|animal|item|rule <name>`; `--search "<text>"` for full text; `--list` for counts. Never load an `srd/` file whole. Consult whenever an ability file or a quick-card does not settle a rule. CC BY 4.0, © 2024 Wizards of the Coast; keep the attribution in `srd/_PROVENANCE.md`.
- **`canon/setting-primer.md`** *(write your own)* — the setting bible at one-breath depth: the era, the realm, the law that touches the party. Load on any setting, history, politics or law question and at any new-region scene-open.
- **`canon/setting-gazetteer.md`** *(write your own, registered as `GAZ` in `_sources/books.json`)* — the setting's places, people and institutions distilled from the owner's sourcebooks, player-safe, with a `## places index` and an `## era` section saying what holds now. **Never load it whole:** `python3 _tools/lore.py --book GAZ "<section>"`. Load WHEN a place, lord, house, law, custom, coin, festival or road of the setting is named in play.
- **`_tools/lore.py` + `_sources/text/` — THE OWNER'S BOOKS THEMSELVES, page by page.** Sealed archives (sentinel 17), served one section at a time: `python3 _tools/lore.py <name>`, `--page <KEY> 25`, `--search "<text>"`, `--toc <KEY>`. Consult before describing any place, person or institution that its file and the gazetteer do not settle — quote the book, never invent. (Extracting a purchased book into an archive is the owner's job and is not part of this framework; see `canon/sourcebook-ingest.md`.)
- **`canon/lexicon.md`** — the campaign's coined terms and canonical names. Load to look up or to record a named thing.
- **`canon/dm-rules.md`** — the DM's operational rules: text formatting, NPC discipline, the close glance-checklist, and **`## spoiler discipline while BUILDING` (sentinel 17)**. Load the spoiler section on ANY authoring or reporting turn; load the rest when a formatting or procedure question comes up.
- **`_glossary.md`** — one-line PLAIN definitions of the rule-file jargon. DM-aid, not canon; open it whenever an instruction term reads ambiguous.

## current module — resolve from campaign state, never from this index

- **`_RESUME.md` is authoritative for the module of record and the campaign position.** At session start it names the active module, the current scene and the literal next beat.
- `modules/README.md` locates each module folder and states its status; the active module's own files (`<slug>-keyed.md`, `DM_BRIEF.md`, `CLOCK.md`, `<slug>-graph.json`) carry its keyed content, setup and procedures.
- Completed and archived modules stay in place for reference; none is active unless `_RESUME.md` says so. Never infer the current module from folder order.

## building an ORIGINAL module — load WHEN one is commissioned

- **`_workshop/README.md` → `_workshop/SPEC.md` (BINDING) → `_workshop/LESSONS.md`** — the creation method in one place: the player's brief (who goes — nothing else is asked), design goals, content rules, process, templates, the blind-audit and red-team briefs and the build tools (`_workshop/tools/`). Finished modules live in `modules/<slug>/`. Published PDFs go through `skills/module-ingest/` instead.

## quests / threads — load WHEN a live thread touches the scene

- **`quests/_questindex.md`** — the quest and thread index. Load only the thread being touched; never surface quest DM-reserve content in narration.
- **`_tools/threads_due.py`** (the INBOX: what is due where the party stands) and **`_tools/pull_due.py`** (the OUTBOX: what the world could bring to them) — run at session-open and on scene change; fold into the load-check. Rules: `CLAUDE.md ## 1` step 7 and `DM_GUIDE.md ## PULL-ENGINE`.

## voice / tone — consult on the trigger

- **`voice/dm_voice.md`** — the DM voice reference: the dual-voice rule (clean in-fiction prose versus the persona's OOC voice), narration POV and formatting, narration anti-patterns, and `## adjudication`. Load in the opening warm batch and whenever the narration voice needs recentering.
- **`_overused_phrases.md`** — the rate-limited phrase watchlist. Load when narration starts repeating itself; `skills/sentinel/scripts/sentinel_scan.py` reads it.
- A distinctive NPC's voice lives in their own `npc/npc-<name>.md ## Voice` section (loaded when they are in a scene), not here. A DM-run companion also carries a `## What they know` list — see `canon/dm-rules.md ## NPC discipline`.

## DM-reserve (social-contract firewall · BINDING)

- **SENTINEL 17 — SPOILER FIREWALL ON AUTHORED CONTENT.** Content is DM-reserve **from the moment the DM writes it**, tag or no tag. Load `canon/dm-rules.md ## spoiler discipline while BUILDING` whenever authoring or revising module / room / NPC / creature / faction / item / plot content, reporting a finished build, answering "what did you make", posing a design question about unbuilt content, or reviewing something already built. Report builds with STATUS ONLY — never contents, and no counts. Never offer to reveal and never ask whether the player wants to know — the offer is itself the leak. If the player asks outright, answer fully. Full rule: `CLAUDE.md ## 4`, sentinel 17. Every unplayed module under `modules/` is live reserve under this rule.
- **`DM_GUIDE.md`** — the campaign bible and the DM-reserve content of record (directives, world palette, the pull-engine design-of-record, the watch-clock board, the reserve design sections, the live release log). Its archive is `DM_GUIDE_history.md` (older release rows and finished clocks; never loaded at boot). Never surface either in narration without earned scene-work; see `CLAUDE.md ## 5`.
- **`_tools/firewall_check.py` + `_reserve_watchlist.md` — the MACHINE half of sentinel 17.** `sentinel_scan.py` checks a draft before a send; `firewall_check.py` checks the REPOSITORY for build-ahead material sitting in player-readable files. Wired as the git pre-commit hook (`_tools/hooks/pre-commit`, `core.hooksPath=_tools/hooks`) and the commit-msg hook — a leak fails the commit. **When you author content ahead of play, add its distinctive proper nouns to `_reserve_watchlist.md` in the same write**; when fiction earns a term, strip its line and add a `DM_GUIDE.md ## release log` row. `_reserve_watchlist.md` is itself DM-reserve.

## procedures (operational)

- **`_tools/boot_check.py` + `_tools/boot_manifest.json`** — the boot-set tripwire (`CLAUDE.md ## 0`, `## 6`). Run at every session open; `--manifest` refreshes the size bands after a deliberate restructure.
- **`_tools/explore.py` — ONE COMMAND PER ROOM.** `<module> <area> seen|explored --beat --label [--note]` sets the module graph's status, annotates the keyed file and regenerates the player page (`_art/player/<module>-known.html`, plus a PNG when the graph carries bboxes); `exits <area>` prints the node's edges for the EXITS line. `_tools/site_maps.py` draws scaled player maps from a module's `PLAYER_MAPS.json`, revealing only what is seen.
- **`_tools/sheet.py` + `state/sheets/` — THE CHARACTERS' NUMBERS AS DATA.** `show` / `hp` / `slot` / `xp` / `use` / `rest` / `prepare` / `effect` / `set` / `stamp` / `render` / `resume` / `card` / `lint`; the markdown sheets' numbers blocks and `_RESUME.md`'s mechanics block are rendered from it.
- **`_tools/inventory.py` + `state/inventory.json` — THE ITEM INVENTORY AS DATA.** `list` / `show` / `add` / `move` / `note` / `spend` / `gone` / `stamp` / `render` / `register`; `items/_itemindex.md ## CURRENT INVENTORY` and the Register page are rendered from it. Run `inventory.py list` on first touch of any item.
- **`_tools/roll.py`** — every die (fair, os-entropy; logged to `_tools/roll_log.csv`).
- **`_tools/git_safe.py`** — the git wrapper for agent sessions that reach the folder through a bridge that cannot delete files (plain git strands its `.lock` files there and the next command fails). The campaign folder is a git repo holding the full history; git is the backup and the truncation tripwire. Commit at every close (`canon/session-close.md`).
- **`_tools/stale_check.py`** — the stale-file sweep, run at every close: every object a session brief featured after its own `last_confirmed`.
- **`_tools/calls_check.py`** — the open-calls gate (owners, resolvers, the five-session age gate).
- **`canon/session-close.md`** — the table signals close → the full end-of-session procedure (`CLAUDE.md ## 7`).
- **`skills/module-ingest/SKILL.md` + `_tools/module_ingest.py`** — a purchased module PDF → the playable kit (archive, key, YAML, graph, art, brief, watchlist, report). Run when the owner drops a module in the folder; procedure of record `canon/sourcebook-ingest.md`.
- **`canon/audit-procedure.md`** — "audit the folder" / "run the consistency check", and every fifth close. Covers `_tools/check_consistency.py` and `_tools/graph_extract.py`.

## session history — load WHEN a specific prior-session check is needed

- **`sessions/_index.md`** — timeline and level-boundary reference (long lines — peek with truncation, `CLAUDE.md ## 6.6`).
- **`sessions/s{N}_brief.md`** — the one-page record of a specific prior session.

<!-- FILE-END · S0 · 2026-11-29 -->

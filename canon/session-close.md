<!-- FILE-START · S0 · 2026-11-29 -->

# canon/session-close — end-of-session procedure (CHECKLIST)

<!--
WHAT: The end-of-session procedure for the graph architecture. A literal checklist the DM follows step-by-step at session-close.
WHY: Without a structured close, sessions leave drift behind (stale flags, stale _RESUME, a stale graph). This is the canonical close-checklist; the `close` skill references it as its operational spec.
LOAD-TRIGGER: WHEN the table signals session close. The short glance-checklist in canon/dm-rules.md ## close-of-session points here.
-->

Trigger phrases: *"let's close"*, *"session over"*, *"end the session"*, *"we're done for the night"*, *"let's wrap"*, *"save the session"*, *"stopping here"*, *"/close"*, or equivalent. Distinct from PAUSE (mid-scene stop). This file is the canonical step-by-step; the `close` skill is the invokable wrapper.

---

## PREFLIGHT — before step 1

- ⚠⚠ **[ ] DO NOT PROPOSE A CLOSE ON BEAT COUNT OR ON TIDINESS (the player's binding rule).** The player closes when the DM's context has grown too large to run well — usually fifty to sixty beats in, or when the conversation-compaction warning appears. Until then a rich context is an asset: closing early throws away exactly the context that makes that part of the game run well.
  - **THE TRIGGER IS CONTEXT PRESSURE, NOT ARC SHAPE.** The close signal is the conversation-compaction warning, or roughly fifty to sixty beats — whichever comes first. **The player watches for it and the player calls it.**
  - **THE DM DOES NOT VOLUNTEER A CLOSE BEFORE THAT.** A finished fight, a long rest, a completed arc-beat, a full ledger — none of these is a reason to offer the close, and offering repeatedly is the defect this rule names. **The worked example: in one session the close was recommended five times, and every one of them was wrong.**
  - **WHAT REPLACES IT:** end each beat on the beat's own one decision. If the fiction has genuinely run out of next beats, say so and ask what the player wants to do — do not package it as a close.
  - **STILL BINDING IN THE OTHER DIRECTION:** when the player calls the close, run this checklist in full, and the natural-close judgment clause below applies only on his signal, never as an opening bid.

- **[ ] Confirm CLOSE, not PAUSE.** A close needs the table's session-end signal AND a rest-beat the fiction can hold on. If close is called mid-beat, ask OOC: *"Land the beat first, or treat this as a hard-cut pause?"*
- **[ ] Confirm the signal** (the table's phrase, or a natural-close judgment — a long rest closes with no next-beat queued; a major arc-beat closed and the table stepped OOC). On a natural-close judgment, confirm OOC first.
- **[ ] Collect final OOC calibration** — any direction the table gave at the close-beat the writes must honor (XP/milestone intent, coinings to capture, OPEN-items to track).
- **[ ] Note the session number `{N}` and the date.**

---

## THE PROCEDURE — ordered, cheapest/most-authoritative first

### [ ] 1. Land the scene
Close the beat in fiction (with the table's assent) or mark it mid-scene in `state/scene.md`.

### [ ] 2. Mechanics — the sheet data + the party ledger
Source of truth; everything else derives from it. **The numbers live in `state/sheets/sheet-<slug>.json`: confirm each touched character's hp, slots, resources, XP and running effects there (`python3 _tools/sheet.py show <who>`), stamp them (`sheet.py stamp all "S{N} close, <time>, <date>"`), and let `sheet.py render` / `sheet.py resume` regenerate the markdown blocks and the `_RESUME.md` mechanics block.** Prose changes (features, kit, story) still go in the markdown. Update each touched character's `pc/pc-<name>.md` sheet (HP delta, slots spent + long-rest restorations, resources, conditions, items gained/lost, level-up picks) AND the party-level `state/char.md` (treasury, shared inventory, marching order, party level/XP). **XP handling: per the table's XP dial in `canon/world-rules.md` (the ONE canonical body for this rule) — where XP is SHOWN, list per-kill awards + running total.** List the session's awards in the brief's mechanical_log; if milestone, note the milestone. Level-landed events → the character's `## level-up log` entry; refresh `class[].level`.

### [ ] 3. `state/scene.md` — next-session open-anchor
Rewrite the top block to the S{N} close-state / S{N+1} open-anchor: location, time-of-day, the parseable `anchor_date: D Monthname YYYY` line (without it, every `on:"date"` quest-trigger is mechanically dead — `threads_due.py` reads this field), who's present, mechanics-at-close, live tension-axes, and `the_next_beat`. **Keep scene.md SLIM:** the new top block + at most ONE prior close-state as restart-fallback. Move older close-states down into `state/scene_history.md` (NOT loaded at boot).

### [ ] 4. `state/standing_flags.md` — WALK EVERY `[LIVE]` LINE
The old step said *"update any flag that moved"* — and a flag discharged in play but not noticed at that moment stayed open for twenty sessions. So:
- **Walk every `[LIVE]` line.** Touched this session → update it in place. Finished → stamp `[DONE S{N}.{M} — what]`.
- **Untouched for five sessions →** check it against the session that would have discharged it. Settled → stamp it. Can't tell → stamp `[VERIFY]` and name it in the brief.
- **Move every `[DONE …]` line to the bottom of `state/standing_flags_history.md`** under this session's heading. The live file carries only what is still true.
- **Never restate a flag forward** (no "surviving canon, restated" blocks — that is how one spent ritual rode forward for nineteen sessions). Change its token where it stands.
- **New flags get a token from their first write.** Orders and debts go to `state/open_calls.md`, not here.

### [ ] 5. Object `## Data` blocks — graph integrity (verification-mostly)
For every object touched this session (pc, npc, location, item, quest, faction, ability, race, creature — the nine `_schema.md` world+party kinds): confirm its file's prose AND its `## Data` block are both current — `status`, `relationships`, `last_confirmed: S{N}` — updated in the same edit. Per `CLAUDE.md ## 3` this is beat-triggered, so at close it is verification-mostly.

- Predicates come only from the closed vocabulary in `_schema.md`. Never coin a relationship type ad hoc.
- **ITEMS — THE INVENTORY, NOT FILES (BINDING).** Every item found, identified, bought, sold, given, lent, spent or moved this session has its row in `state/inventory.json`, **at its current place** (written through `_tools/inventory.py` at the beat), and `python3 _tools/inventory.py stamp S{N}` has been run after the DM re-read `inventory.py list` at this close (the markdown section re-renders itself). A file is optional; a row is not. `[VERIFY]` rows the session touched are stamped settled or carried with a reason. `_tools/inventory_check.py` gates this at step 10.
- **New object surfaced without a file?** *(Items excepted — see the next line.)* Create it from the matching template (`pc/_pctemplate.md`, `npc/_npctemplate.md`, `locations/_locationtemplate.md`, `items/_itemtemplate.md`, `quests/_questtemplate.md`, `factions/_factiontemplate.md`, `abilities/_abilitytemplate.md`, `races/_racetemplate.md`, `creatures/_creaturetemplate.md`). Data block + markers from the first write.
- **New object completeness (ALL kinds):** (a) file with a valid `## Data` block + both markers; (b) a row added to the matching per-folder index; (c) parent containers updated (a new site added to its parent location's `## Sites`; a new NPC cross-referenced on its location); (d) the object resolves in `graph.json` after step 10 (0 unresolved targets); (e) if world-paced, the clock-wiring per the template's watch-clock section.

### [ ] 6. `sessions/s{N}_brief.md` — the fact-sheet (NEW file, drafted INLINE)
Single-file fact-sheet. Draft inline from main-conversation context (no subagent — the just-closed session is already loaded). YAML frontmatter + terse sections.

**ROBUST, not thin:** the brief + the `_RESUME.md` recap together must be SELF-SUFFICIENT — enough that the next session boots fully oriented with no back-reading: every load-bearing beat, the full state snapshot, every live/woken thread + open hook, the relationships moved, the mechanical deltas, and the literal next-beat. Err toward MORE coverage; "scannable" governs the FORM (terse lines, pointers not paragraphs), never the COVERAGE.

- **`## Data` block (REQUIRED)** — a `session` node so the timeline joins the graph (`_schema.md ## session`). `kind:"session"`, `id:"session:{N}"`, the scalar fields, and temporal edges: **`introduced`** every object first filed this session, **`advanced`** every quest moved, **`resolved`** every quest CLOSED (and flip that quest's `quest_status` to resolved in the SAME close — `check_consistency.py` cross-validates the pair), **`featured`** the entities the session centered on, and **`follows` `session:{N-1}`** only if the prior brief has a node. **Wire EVERY quest the session touched** — a `featured`/`advanced`/`resolved` edge for each.
- **scenes** — one line per scene-pivot, in order (`S{N}.M`).
- **canon_deltas** — new facts fiction committed; cross-reference the target file.
- **load_bearing_moments** — beats the next session must remember; brief why.
- **open_threads_updated** — what closed / opened / advanced.
- **mechanical_log** — dice (what/DC/result), resource spends, level/XP-or-milestone award-of-record (lives here, not in chat); party mechanics at close.
- **DM-forward-moves** — any non-player beat advanced off-screen (an NPC's choice, a date-tick, a hook fired). Per `CLAUDE.md ## 5`. **Includes the WATCH-CLOCK tick pass:** tick 0–1 segments per watch on the board at `DM_GUIDE.md ## watch-clocks`; report that ticks happened (never values). A clock that FILLS converts IN THIS SAME CLOSE per its FIRE RULE (a ripened-thread line into `state/standing_flags.md` + a live candidate into `state/scene.md`). **Includes the PULL-ENGINE pass:** run `python3 _tools/pull_due.py`; record any pull DELIVERED, note any pull ARMED for next session, advance the DECLINE count on any pull passed (after the same offer passes 3×, ask keep-or-release HERE). Deliver ≤1/session, often none; natural-arc always wins. **In module play a pull or a clock may only be one the module itself prints.**
- **render-discipline notes** — any drift/correction/OPEN-item the next open should know.
- **THEN ROTATE THE RAW LOG:** once the brief is written, this session's per-beat sections in `state/char.md` (`## S{N}.M …` and `## S{N} CLOSE …`) and any per-session sections on the character sheets move VERBATIM to their `_history.md` files under a dated heading. The brief is the record; git holds the raw. `close_sweep.py` fails the close if a boot file is over its cap (char.md 80 KB; the sheets 60–70 KB). **Object files and the calls ledger:** `python3 _tools/rotate_logs.py --all --calls --apply` — every dated `## S{N}…` section on a live npc / location / faction / creature / item file goes verbatim to its `_history` twin (a one- or two-line section is re-homed as a bullet in the living field instead), each file goes back in template order with one reserve block last, and `state/open_calls.md`'s DONE rows older than the two most recent sessions go to `state/open_calls_history.md` — so write a session's beats as bullets under `## Relationship with the Party` (the living field: current state first, then the beats that matter) and never as a new dated section; the DM Reserve is for secrets, not for played beats. A `## Stat block` only ever holds the rendered numbers block and the non-SRD rulings; the numbers live in `state/sheets/`.

### [ ] 7. `sessions/_index.md` — Current-line + level-table
Update the `**Current:**` line to S{N}-CLOSED with a canon-summary; **move the outgoing Current line, verbatim, to the top of `sessions/_index_history.md`** (the index keeps ONE Current line; the history file holds the rest). Add a level/milestone-table row if this session crossed one.

### [ ] 8. Canon deltas — lexicon (verification-mostly)
Beat-triggered during play; verify at close:
- New coined term / named place / canonical phrase → `canon/lexicon.md ## S{N} canon-coinings` (one-line gloss each). Rotation: coining-sections older than ~6 sessions rotate verbatim to `canon/lexicon_history.md` (create on first rotation); grep the history before coining anew.
- Quest/thread movement → `quests/quest-qNN-*.md` + `quests/_questindex.md`.
- A cluster that crystallized into a new named domain with no home → create the canon-file (skeleton + `_INDEX.md` row if trigger-loaded + cross-refs).

### [ ] 8b. Quest next-beat refresh — forward-state currency (BINDING while a quest board is live; a table playing module-as-written may retire the board, and then this step is skipped until the player revives it)
For EVERY quest the session **mentioned** — not only those it advanced — leave it with current forward-state so the board self-documents:
- **Wire it into the brief (step 6)** — a `featured` edge at minimum, so the firing-audit (step 10) sees it.
- **Player-safe NEXT lead** → the quest's `## Leads` first line: `NEXT (player-safe): WHEN <trigger> → <safe next-step the party can act on>.`
- **DM-Reserve NEXT BEAT seed** → inside the quest's `## DM Reserve`: `NEXT BEAT (seed): WHEN <trigger> → <the prepared next scene / the world's move>.` Divertible by play, never a railroad, never the party's choices.
- **Refresh `triggers` + `last_confirmed: S{N}`** in the Data block, same byte-safe edit.
- **A genuinely at-rest quest** still gets an honest line — `NEXT: none pending — waits on <condition>`. `quest_audit.py` soft-flags any live quest left without a NEXT-beat seed.

### [ ] 9. DM-reserve promotions + release-log
For each `[DM-RESERVE]` block whose content fiction earned this session: strip the tag or annotate `RELEASED-S{N}.{M}`, migrate to the player-readable file, and add a row to `DM_GUIDE.md ## release log` (newest at top: `S{N}.{M} | type | scope | description | affected files`). Partial reveal → split the block. Reserve-state-transition is beat-triggered; this is the catch-missed step.

### [ ] 10. Refresh the graph + run the checks — `python3 _tools/close_checks.py --session {N}`
**Four gates must PASS: graph_extract · check_consistency · `inventory_check` (every item file mapped in the CURRENT INVENTORY, and its `inventory_stamp:` re-stamped S{N} — which means the DM re-read the ledger this close) · `calls_check` (every OPEN line in `state/open_calls.md` has an owner, a resolver and a touched session; NO row untouched for five sessions - the age gate).** The Player-owned OPEN calls it prints go into the brief's open list; the DM-owned ones are acted on now or carried with a one-line reason. **An AGED row is acted on, settled in the background (`CLAUDE.md ## 5`), or put to the player one at a time, and its touched stamp updated; every row reviewed this session gets touched S{N}. Then the DONE rows move verbatim to `state/open_calls_history.md`; trivia settled in the background is named in the brief's forward-moves.** The `[VERIFY]` rows it prints go into the brief too.
**Critical for the next boot.** Any file whose `## Data` block changed this session left `_tools/graph.json` stale; the next session-open load-check reads the graph, so regenerate now.

- **Bundled runner:** `python3 _tools/close_checks.py` runs graph_extract + check_consistency + quest_audit + rotation_audit in order and PASS/FAILs them (add `--with-pull` to fold in the pull_due OUTBOX read). On any FAIL, fix and re-run until clean.
- `graph_extract.py` must report **0 problems** (0 duplicate ids, 0 unknown predicates, 0 missing targets).
- `check_consistency.py` must report **0 errors** (markers / dangling-refs / predicates / enum drift + the resolution drift-check: a session edge `resolved → quest:X` whose quest still reads non-resolved).
- **`stale_check.py --since {N}` (the stale-file sweep)** — step 5's `last_confirmed` check by machine: it must list NOTHING featured this session whose `last_confirmed` is older than S{N}. A hit means its file was not brought current (prose AND `## Data`) - fix it now. The older backlog (`python3 _tools/stale_check.py`, no flag) is worked down a few files each close, worst gap first.
- `quest_audit.py` — confirm no live quest is silently STALE (not fired in ≥ 5 sessions) or never-wired without a real reason (a genuinely cold thread is fine — note it in the brief; a wiring-gap is a step-6 miss to fix now).

### [ ] 11. Audit — EVERY 5TH CLOSE ONLY (S{N} a multiple of 5)
At S5, S10, … run the full audit; at every other close **skip** and note `step 11 skipped — audit-cadence; next full audit S{next-multiple-of-5}` in the brief. The every-5th sweep catches the four intervening closes' drift; beat-triggered discipline + the step-13 sweeps carry the load between. When it runs: the graph self-check (step 10), the fast marker-sweep, and one Explore subagent per the `## AUDIT SUBAGENT TEMPLATE` below.

### [ ] 12. `_RESUME.md` — thin refresh
`_RESUME.md` is a thin pointer, not a log. Refresh: the where-we-are one-liner (scene now), company, and the literal next beat; the mechanics snapshot re-derived from the pc/ sheets + party ledger (those win on any conflict); the time/anchor line and any non-blocking OPEN player-picks. Do NOT migrate the brief's canon-summary into `_RESUME.md`.

### [ ] 13. Consolidated sweep — sentinels + firewall + housekeeping + markers, then COMMIT — `python3 _tools/close_sweep.py --session {N}` then `python3 _tools/git_safe.py`
One pass across all close-artifacts (`sessions/s{N}_brief.md`, `sessions/_index.md` Current-line, `DM_GUIDE.md` release-log rows, `_RESUME.md`, `state/scene.md`, `state/standing_flags.md`):

- **Bundled runner:** `python3 _tools/close_sweep.py --session {N} --git` runs the sentinel greps (scope-disciplined; DM_GUIDE exempt as DM-only), the repo firewall, the marker+null sweep, then (only when clean) the git commit. **Every 5th close add `--manifest --backup --bundle`** (the manifest snapshot, the zip, the git bundle — the cadence body is the two DEMOTED bullets below). On any FAIL, repair and re-run. **If the pre-commit hook cannot finish inside the agent's command time limit, run `firewall_check.py --quiet` and `firewall_check.py --msg <file>` by hand, read both exit codes, and only then commit with `--no-verify` — say so in the brief.**
- **[ ] Sentinel-15** (deferral) — grep for `admin pass`, `next craft-pass`, etc. Match → commit-now or convert to a named OPEN-question.
- **[ ] Sentinel-13** (reserve-tag leak) — grep close-artifacts for `[DM-RESERVE`, `## ADDENDUM SESSION`, `RELEASED-S` in player-readable text. Match → scrub or release-log.
- **[ ] DM-reserve firewall eyes-on** — did anything you just wrote leak reserve content not release-logged? Scrub or release-log.
- **[ ] Optional layer-2 script** — `python3 skills/sentinel/scripts/sentinel_scan.py --draft <artifact> --workspace .` for literal-string scans. Also `python3 _tools/state_lint.py` for the state-file structural lint.
- **[ ] Load-check housekeeping** — rotate `scratch/_dm_load_check.md` to `_archive/scratch/` if it is over ~700 lines.
- **[ ] File-integrity marker pass (EVERY close)** — bump the `last-write S{N} · {date}` stamp on BOTH markers of every file written this session; confirm each still ends with FILE-END as the genuine last line (appends go ABOVE the footer). Then the fast marker-sweep (the byte-safe python sweep per `CLAUDE.md ## 6`); the two marker-sets must match. **Also confirm 0 null bytes** in every file written this session.
- **[ ] Manifest snapshot — the every-5th audit only.** `python3 _tools/manifest_check.py write`. Git now detects mid-body corruption far better than a size+hash manifest ever did (a `git diff` shows the exact bytes that changed), so the manifest is a redundant second opinion, not a close-gate. Refresh it at the audit close so it does not drift into uselessness.
- **[ ] GIT COMMIT (EVERY close, LAST) — the versioned snapshot.** Once the sweep is clean:

    ```
    python3 _tools/git_safe.py add -A
    python3 _tools/git_safe.py commit -m "S{N} close — {one-line session headline}"
    ```

  Go through **`_tools/git_safe.py`**, never bare `git`, when committing from an agent session over a bridge that cannot delete files: plain git leaves its `.lock` files behind there and the NEXT git command fails. The wrapper renames stale locks into `.git/_stale/` first. (A person running git directly needs no wrapper.) Commit message shape: subject `S{N} close — headline`; body = what moved in play, new objects, any firewall/drift repair. **The commit IS the backup and IS the truncation tripwire** — a cut file shows up in `git diff` as a wall of red.
- **[ ] Zip snapshot — EVERY 5TH close** (alongside the audit) — `python3 _tools/backup_campaign.py --keep 5`. Git holds the granular history; the zip's only remaining job is a single-file, self-contained copy that also carries the gitignored reference PDFs. A zip at every close is tens of megabytes of near-duplicate for nothing.

### [ ] 14. Close-report — SILENT BY DEFAULT
- **Clean close (default):** one brief OOC line — close confirmed + S{N+1} open-anchor. E.g. *"S{N} closed clean. S{N+1} opens at {next-beat one-liner}. Rest well."* No step-table, no XP, no canon-debt list.
- **Problem-close (report only when triggered):** a sentinel-violation needing mid-render remediation; a drift-correction needing the table's input; missing canon; an audit finding; a firewall near-breach; a graph-refresh that wouldn't come clean; any hard step-failure. Report shape: *"## S{N} CLOSE — problem(s) flagged"* → what needs attention → *"otherwise closed clean; S{N+1} opens at …"*.

Never quote DM-reserve content in the report (name only WHAT and WHERE).

---

## POST-FLIGHT
- **[ ] `_RESUME.md` is ready** to drive a clean S{N+1} open with no manual intervention.
- **[ ] `_tools/graph.json` is fresh** (step 10 ran).
- **[ ] Version record written** — the step-13 git commit exists; the bundle, the zip and the manifest only on every-5th closes, per step 13. 
- **[ ] Any post-close items the table names** get tracked as named OPEN-items with owner + timeline.

---

## AUDIT SUBAGENT TEMPLATE
Operational spec for the optional Explore subagent at step 11 (every-5th close). Dispatch with a thin pointer: *"Read `canon/session-close.md ## AUDIT SUBAGENT TEMPLATE`, set N={session}, run it, report per the format."*

**Task:** end-of-session audit sweep for the campaign at this workspace for session S{N}. Return a punch-list (do not fix — report only).

**Checks:**
1. **Graph self-check:** `python3 _tools/graph_extract.py` — 0 problems; note node/edge counts.
2. **Numeric parity** — `_RESUME.md` mechanics vs the pc/ sheets + `state/char.md` party ledger. Check resources after any multi-day montage (close-state = post-final-long-rest).
3. **Graph coverage** — every object file under `pc/ npc/ locations/ items/ quests/ factions/ abilities/ races/ creatures/` carries a `## Data` block; ids resolve; no `unresolved_targets` in `graph.json`.
4. **Index parity (ALL kinds) — and for ITEMS, the CURRENT INVENTORY, because an item with no file is invisible to a file check.** (a) Each per-folder index against its files. (b) **Every item named in this session's `state/char.md` beats as found, identified, bought, sold, given, lent, spent or moved has a row in `items/_itemindex.md ## CURRENT INVENTORY` at its current place.** (c) The ledger's ON THE PERSON rows against the sheets' kit and attunement lines and `_RESUME.md`. (d) Any list shown to the player this session as "everything the company owns" was generated from the ledger. *(One close passed a files-only parity check in the same session four found items went unrecorded.)*
5. **Canon coverage** — `canon/lexicon.md ## S{N} canon-coinings` captures the session's coinings.
6. **DM-reserve sweep** — any `[DM-RESERVE]` block that surfaced in fiction still tagged without `RELEASED-S{N}.{M}`.
7. **File-integrity markers** — Grep `FILE-START` and `FILE-END` across `**/*.md` + `**/*.py`; the two result-sets must be identical. Session-written files carry current `S{N}` stamps.

**Report (under 400 words):** one line per drift item — file path (+line), description, severity (minor/moderate/major). If clean: *"audit clean; no drift."*

---

## SEE ALSO
- `CLAUDE.md ## 3` (beat-triggered writes), `## 5` (hard rules), `## 6 / 6.5` (markers, byte-safe)
- `_schema.md` — the `## Data` block contract + closed predicate vocabulary
- `canon/dm-rules.md ## close-of-session` — the glance-checklist that points here
- `canon/audit-procedure.md` — reconciling audit drift
- `_tools/close_checks.py`, `_tools/close_sweep.py` — the bundled runners
- `skills/close/SKILL.md` — the invokable wrapper

## Report-discipline — SEALED quests off the brief (BINDING)
The session-close brief, the board, and any player-facing list show ONLY non-sealed quests. SEALED + `dm-only` quests are OMITTED ENTIRELY from anything the players read — not even the name. (Mirror of `quests/_questtemplate.md ## Report-discipline`.)

<!-- FILE-END · S0 · 2026-11-29 -->

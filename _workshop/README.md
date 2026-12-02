<!-- FILE-START · S0 · 2026-11-29 -->

# _workshop — where the table's original modules are made

This folder holds **the method, not the products.** Each module is built and kept in `modules/<slug>/`, where the play tools (`explore.py`, the firewall, the session briefs) expect it.

## When a module is commissioned, read in this order
1. **`SPEC.md` — the creation rules (binding).** The player's brief, the profile of the character it is built for, the design goals, the content rules, the process, the spoiler discipline, and the files every module carries.
2. **`LESSONS.md`** — what play has taught your table (empty at the start; filled after each module). Read it whole before the first draft.
   - **`ideas/`** *(optional, DM-side)* — seeds for future builds, cast dossiers for the companions, the household's routine, other DMs' advice filtered for this table. The player does not read it; keep it on the firewall's EXEMPT list if it names anything sealed.
3. **`templates/`** — the skeleton of every file a module carries: the key, the graph, and the supporting files (reskin ledger, clock, balance worksheet, DM brief, build report).
4. **`AUDIT_BRIEF.md`** — the blind auditor's instructions, used word for word on every run; and the setting-fit brief.
   - **`REDTEAM_BRIEF.md`** — the creative-player red team's instructions, used word for word (SPEC §4 step 8c).
   - **`PLAYBOOK.md`** — how the player actually plays; the red team's script. Refresh it after every module.
5. **`tools/`:**
   - `audit_packet.py <slug>` — builds the blind-audit packet in `packets/<slug>/`, with the back-story withheld.
   - `exits_check.py <slug>` — checks every keyed Exits line against the graph's edges.
   - `balance_calc.py` — hit and save chances, the 2024 XP budget for any party, and a one-round kill simulation.
   - `stat_blocks.py write|verify <slug>` — writes `STAT_BLOCKS.md` straight from the SRD, and verifies it word for word.
6. **`packets/`** — audit copies. These are DM-side, so this folder is on the firewall's EXEMPT list.

**Everything else in this folder is player-safe** and is scanned like any other file the player could read. The spec must never hold a sealed term. If a lesson can't be told without one, it waits until play has released the term.

## What is not here
- **The ingest pipeline for published modules** (a bought PDF turned into a key, a graph and art) lives in `skills/module-ingest/` and `_tools/module_ingest.py`. That is a different job.
- **The rules for running a module at the table** live in `CLAUDE.md`, `canon/world-rules.md` and `canon/dm-rules.md`.

<!-- FILE-END · S0 · 2026-11-29 -->

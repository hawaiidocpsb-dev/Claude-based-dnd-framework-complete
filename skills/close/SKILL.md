---
name: close
description: Run the D&D campaign session-close procedure. Use when the table signals session close — "let's wrap", "session close", "let's close it out", "save the session", "we're done for the night", "stopping here", "/close", or equivalent. Never offered on the DM's own judgment: the player calls the close on context pressure. Thin wrapper: runs the canonical procedure in canon/session-close.md — state writes, object Data-block verification, the INLINE brief, graph refresh + checks, the consolidated sentinel sweep + file-integrity markers + manifest + backup, and a silent-close-by-default report.
---

# close — D&D session-close skill (thin wrapper)

## what this skill is

The invokable wrapper around **`canon/session-close.md`** — the canon-of-record close procedure. The procedure file is the operational spec; this skill is how the DM runs it cleanly, in order, without skipping steps. **`canon/session-close.md` supersedes this skill on any conflict.** Read the steps from the canon file each run; this skill does not duplicate the step-bodies.

## when to run
**Explicit:** *"let's wrap"*, *"session close"*, *"let's close it out"*, *"save the session"*, *"we're done for the night"*, *"stopping here"*, *"/close"*, *"end the session"*, or equivalent.
**Never on the DM's own judgment (the player's binding rule — `canon/session-close.md ## PREFLIGHT`):** the close trigger is context pressure (the compaction warning, or roughly fifty to sixty beats) and the player calls it. A finished fight, a long rest, a full ledger or a tidy arc-beat is never a reason to offer the close.

## how to run
1. **Preflight** per `canon/session-close.md ## PREFLIGHT` — confirm CLOSE not PAUSE; confirm the signal; collect final OOC calibration; note `{N}` and the date.
2. **Run the procedure** in `canon/session-close.md ## THE PROCEDURE`, steps 1–14, in order. Honor the ordering invariants: the pc/ sheets + party ledger (2) before `_RESUME.md` (12); the graph refresh + checks (10) before the close completes; audit drift (11, every-5th close) resolved before the `_RESUME.md` refresh (12); the consolidated sweep (13) after everything is written; close-report (14) last.
3. **Two things easy to forget under this architecture:**
   - **Step 5 — object `## Data` blocks.** Every pc/npc/location/item/quest/faction/ability/race/creature touched this session must have prose AND Data block current. Beat-triggered; verify at close.
   - **Step 10 — refresh the graph + run the checks.** `python3 _tools/close_checks.py --session {N}` (graph_extract → check_consistency → inventory_check → sheet lint → calls_check → quest_audit → rotation_audit), then `python3 _tools/stale_check.py --since {N}` (the stale-file sweep). A stale graph silently under-loads the next session-open.
4. **The brief (step 6) is INLINE** — draft it directly from main-conversation context; no subagent. Include the **`## DM-forward-moves`** section (forward-role reporting per `CLAUDE.md ## 5`).
5. **The sweep (step 13)** — `python3 _tools/close_sweep.py --session {N} --git` (add `--manifest --backup --bundle` only on every-5th closes — canon step 13 is the one body for cadence) runs the sentinel greps, the marker+null sweep, then (only when clean) the manifest write and the versioned backup.

## silent-close-by-default (step 14) — the one player-facing discipline
- **Clean close (default):** one OOC line, nothing more — e.g. *"S{N} closed clean. S{N+1} opens at {next-beat one-liner}. Rest well."* No step-table, no XP, no canon-debt list.
- **Problem-close (verbose; exception only):** fires only on a problem the table should know or act on — a sentinel-violation needing mid-render remediation; a drift needing the table's input; missing canon; an audit finding; a firewall near-breach; a graph-refresh that wouldn't come clean; a hard step-failure. Drift caught-and-resolved in-procedure does NOT fire a problem-close.

DM-reserve content never surfaces in the report (sentinel-13: name WHAT and WHERE, never CONTENT). XP follows the table's XP dial in `canon/world-rules.md` (that ruling is the one body).

## anti-patterns
- **NEVER** silently skip a step — mark it N/A with a reason in the brief.
- **NEVER** use *"defer to next admin pass"* / *"next craft-pass"* shelving (sentinel-15).
- **NEVER** use "pending ratification" framing in the close-report. (XP: per the `canon/world-rules.md` dial.)
- **NEVER** default-fire the verbose report on a clean close.
- **NEVER** draft the brief via subagent (inline only).
- **NEVER** skip the graph refresh (step 10).

## see also
- `canon/session-close.md` — the canonical procedure; **supersedes this skill on any conflict**
- `canon/session-close.md ## AUDIT SUBAGENT TEMPLATE` — step-11 audit spec (every-5th close)
- `_schema.md` — the `## Data` block contract
- `_tools/close_checks.py`, `_tools/close_sweep.py` — the bundled runners

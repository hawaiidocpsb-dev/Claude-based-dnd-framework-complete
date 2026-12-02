<!-- FILE-START · S0 · 2026-11-29 -->

# canon/audit-procedure — folder integrity checks

<!--
WHAT: The folder consistency-audit procedure. Covers the automated checks (check_consistency.py + graph_extract.py) and the manual stale-reserve / parity sweep.
WHY: The canonical audit playbook. Step 11 of session-close runs this every 5th close; the table can also invoke it on demand ("audit the folder", "run the consistency check").
LOAD-TRIGGER: WHEN the table requests an audit, OR as the every-5th-close step.
-->

## quick-run (the minimum)
```
python3 _tools/graph_extract.py          # rebuild the graph; must report 0 problems
python3 _tools/check_consistency.py       # structural gate (markers / dangling refs / predicates / enums / resolution) - authoritative
```
- `check_consistency.py` exits **0** = clean, **1** = ERROR-level findings. graph_extract prints a HEALTH block (0 of everything = clean).
- The bundled `python3 _tools/close_checks.py` runs both plus `inventory_check.py`, `calls_check.py`, `quest_audit.py` and `rotation_audit.py` with a PASS/FAIL summary. Then `python3 _tools/firewall_check.py --quiet` (sealed terms in player-readable files) and `python3 _tools/state_lint.py` (the state files' structure). Safe to re-run; they do not mutate files.

## what check_consistency.py verifies
- Every object's `## Data` block is valid JSON with a correct namespaced id.
- No duplicate ids; no dangling relationship targets; predicates all in the `_schema.md` vocabulary.
- id ↔ filename / domain match; `file` field matches the actual filename.
- FILE-START / FILE-END markers present and un-truncated (catches truncation).
- `last_confirmed` present (warns on null).
- Enum drift: per-domain status fields whose base token is outside the schema vocabulary.
- Resolution drift: a session edge `resolved → quest:X` whose quest still reads non-resolved (and the inverse warning).
- Graph staleness: any Data-bearing file newer than `graph.json`.

## manual sweep (run at the every-5th-close audit, or on demand)
Order matters: cheaper checks first.

1. **stale-DM-reserve sweep.** Grep the folder for `[DM-RESERVE`. For each block ask: has the party witnessed/heard/earned this in fiction through S{N}? If yes → strip the tag or annotate `RELEASED-S{N}.{M}`, migrate to a player-readable file, add a release-log row. Never silently delete — promotion-not-deletion preserves the audit trail.
2. **`state/open_calls.md` currency.** Every OPEN line has an owner and a resolver; anything discharged in play is stamped DONE (`calls_check.py`).
3. **_RESUME.md freshness.** The where-we-are line, company, and next-beat should describe the NEXT beat, not recap the last; mechanics re-derived from the pc/ sheets + party ledger.
4. **index parity (ALL kinds).** Each per-folder index vs its files: any row without a file, any file without a row, any recently-introduced object missing from its index or parent container.
5. **session brief / index parity.** For the latest closed session: `sessions/s{N}_brief.md` exists and `sessions/_index.md` has its Current-line.
6. **DM-reserve firewall re-verify.** Grep player-readable files for reserve leakage; confirm release-log rows match the actual tag-states (released items lost the tag; not-yet-released keep it).
7. **file-integrity marker pass.** One byte-safe python sweep (`CLAUDE.md ## 6`): `FILE-START` and `FILE-END` result-sets across `**/*.md` + `**/*.py` must be identical and cover every text file. A file in one set but not the other was truncated — repair before the audit closes.

## reconciling drift
When `_RESUME.md` and a pc/ sheet or the party ledger disagree on a number, the **pc/ sheet (for a character) / `state/char.md` (for party-level)** wins by default; promote the correct value and update `_RESUME.md`. Exception: if the sheet is demonstrably stale (a known post-close update missed), fix the sheet and cascade.

## logging findings
Write a one-line entry to `_tools/audit_log.md` (create it if absent):
```
S{N}-close · YYYY-MM-DD · check=PASS/FAIL · stale-reserve: M · drift items: K · notes: <short>
```
Note what was fixed and what is pending the table's adjudication. This log is the DM's institutional memory of the folder's health.

## on-demand audit trigger
The table may say *"audit the folder"*, *"run the consistency check"*, *"sweep for stale secrets"*, or similar. Default to the full sweep unless they scope it narrower.

<!-- FILE-END · S0 · 2026-11-29 -->

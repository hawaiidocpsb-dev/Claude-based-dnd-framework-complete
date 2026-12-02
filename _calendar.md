<!-- FILE-START · S0 · 2026-11-29 -->

# _calendar — the calendar REFERENCE (month names and date format)

The month names, festival days and the date format the tools parse — a reference, NOT a record. **The date authority is `state/scene.md anchor_date`** (the live parseable "today", refreshed at every close, read by `_tools/threads_due.py`); **the running day-record is `state/timeline.md`.** This file never carries the current date: a year written here once went stale for dozens of sessions unnoticed.

## the default calendar (swappable)

The framework ships with the **real-world month names** as a neutral default, counted by the tools as **12 months of 30 days** (they only need month + day + year to compute ordering). Most settings have their own calendar; swap it in before the first session.

Month order (index 0–11): January, February, March, April, May, June, July, August, September, October, November, December.

Date format the tools parse: `D Monthname YYYY` — e.g. `16 January 1001`. Use "the Nth of <month>" in prose, never a raw "Day N" count.

## swapping calendars

To use your setting's calendar:
1. Replace the 12 month names above (keep exactly 12, in order).
2. Update the `MONTHS` list at the top of `_tools/threads_due.py` to the same 12 names, same order.
3. Keep dates written as `D Monthname YYYY` so the parser still works. Intercalary festival days can sit between months in the fiction; the tools ignore them.

## the current date — NOT HERE

- **Live date:** `state/scene.md anchor_date`. **Day-record and travel anchors:** `state/timeline.md`. **Era rulings:** `canon/world-rules.md ## Setting, era and sources of record`.

## the running clock

- *(recurring in-world obligations with a period go here — a spell recast every tenth day, a rent due monthly — one line each, with the next due date)*
- A long rest / day-break advances the date by one day.
- On any in-world date reference an NPC gives, calibrate to it — don't fight it.
- At session close, set `state/scene.md anchor_date` to the best-estimate current date so date-triggers fire correctly next session.

<!-- FILE-END · S0 · 2026-11-29 -->

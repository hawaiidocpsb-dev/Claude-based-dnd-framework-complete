<!-- FILE-START · S0 · 2026-11-29 -->

# state/timeline — the in-world day record

The campaign's running clock: the in-world calendar date, day-counts, and travel/elapsed-time anchors. The live parseable "today" is `state/scene.md anchor_date` (read by `threads_due.py`); this file is the historical day-record and the place to reconcile elapsed time. `_tools/check_consistency.py` fails if `current_anchor` below and `anchor_date` disagree.

## convention
- The calendar is defined in `_calendar.md`.
- A long rest / day-break advances the date by one day; record milestones (seasons turning, a deadline, a festival) here.
- In-world prose may stay seasonal-folk ("late autumn", "first frost"); the exact date lives here and in scene.md for the date-tools.

## the anchor
```yaml
campaign_start: 1 January 1001   # Session 1 opening
current_anchor: 1 January 1001
```

## day / date log
- *(S1: <the first day>)*

<!-- FILE-END · S0 · 2026-11-29 -->

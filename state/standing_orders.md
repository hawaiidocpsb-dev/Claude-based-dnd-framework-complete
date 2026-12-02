<!-- FILE-START · S0 · 2026-11-29 -->

# state/standing_orders — the company's standing orders, one line each

**What this is.** The player's standing orders and the table's standing practice: rules that hold until the player changes them, not business waiting to be done. Read at every boot with `state/open_calls.md`. Each line keeps its call id, so older records still resolve.

**How it changes.** A new standing order is ONE line here, in the same beat-write, with its id (`- **C-S{N}-{k} · <short name>** - <the order>. *(S{N}.{M})*`); a change edits that line; an order lifted is struck from here and logged as DONE in `state/open_calls.md`. Nothing here ages — `_tools/calls_check.py` only checks that every line carries an id.

## The house and the household
*(none yet)*

## Magic, kit and the road
*(none yet)*

<!-- FILE-END · S0 · 2026-11-29 -->

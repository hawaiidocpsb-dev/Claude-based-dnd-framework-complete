<!-- FILE-START · S0 · 2026-11-29 -->

# state/open_calls — what the story still owes, until it is DONE

**What this is.** The live ledger: orders the player gave that are not yet carried out, debts and promises with people in the story, the forward-moves the DM owes, and the decisions that are truly the player's. It is read at every boot, so it holds ONLY what moves play. Standing orders live in `state/standing_orders.md`.

**THE RULES — BINDING (`CLAUDE.md ## 3` and `## 5`, `canon/session-close.md`):**
1. **Sort at the moment of writing.** Story (a debt, a promise, a forward-move, the player's real decision) gets a row here. A standing order gets ONE line in `state/standing_orders.md`. Trivia is settled at once in the background and never gets a row.
2. **A row says three things, short:** what is owed, to or by whom, and what closes it. Use the player's own words where they matter. History does not pile up in the row: when it moves, rewrite the row to its current state and send the old wording to `state/open_calls_history.md`.
3. **Every row names an owner** — **Player** (the player's decision) or **DM** (the DM must act) — and a **touched** session: the last session it was acted on or reviewed.
4. **The age gate.** At every close, `_tools/calls_check.py` fails on any row untouched for five sessions. Each such row is acted on, settled in the background, or put to the player — one at a time — and its touched stamp updated.
5. **A row is OPEN until a beat stamps it DONE** with what was done. Never delete a row: move it to DONE below, then out to the history file at the next close.
6. **Ids are `C-S{N}-{k}`** — the session it was logged and a counter.

## OPEN
| id | logged | the call | owner | resolved by | touched |
|---|---|---|---|---|---|

## DONE
| id | logged | the call | owner | resolved by |
|---|---|---|---|---|

<!-- FILE-END · S0 · 2026-11-29 -->

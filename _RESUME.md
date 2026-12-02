<!-- FILE-START · S0 · 2026-11-29 -->

# _RESUME — session bootstrap (status card)
## S1 STARTS HERE — <ONE LINE: WHERE THE FIRST SCENE OPENS, AND WHEN>
**Edit class: CARD** (`CLAUDE.md ## 0`) — rewritten by the close procedure (`canon/session-close.md` step 12) and by nothing else. A pointer, not a log; it holds no rules of its own.

**WHERE WE ARE:** *(the opening scene in one line — the place, with its file pointer, and who is there)*

**WHAT HAPPENED, IN ONE BREATH:** *(nothing yet — the campaign has not begun. After each close: three or four lines, the session's arc, pointing at `sessions/s{N}_brief.md`.)*

**MODULE OF RECORD:** *(none yet — or `modules/<slug>/`, with its `DM_BRIEF.md` and `CLOCK.md` read at every open while it runs)*

**THE LITERAL NEXT BEAT — the first beat of S1:** *(the first beat: where, when, what the player-character is doing, what the world offers)*

**DM DUTIES DUE:** *(none yet — anything the DM must do at the open: a module brief to read, a clock to check, a background order to settle)*

**WAITING ON THE PLAYER (none blocks the open):** *(none yet — the Player-owned rows of `state/open_calls.md`, one line each)*

**MECHANICS AT THE OPEN** *(rendered by `python3 _tools/sheet.py resume` from `state/sheets/`; the JSON wins on any conflict)*
*(run `python3 _tools/sheet.py resume` once the sheets exist, and paste its block here at every close)*

**CLOCKS:** *(running effects and their lapse times; none yet)*

**THE PLAYER-FACING PAGES:** the Register (`_art/player/company-register.html`, from `inventory.py register`) · the known-ground page (`_art/player/<module>-known.html`, from `explore.py`) — record their published links here once they exist.

## THE BINDING RULES — their one body is `CLAUDE.md ## 5`
This card restates none of them. Read `CLAUDE.md` second, every session.

## AUTHORITATIVE STATE FILES
- the live scene: `state/scene.md` · the party ledger: `state/char.md` · the numbers: `state/sheets/` (`python3 _tools/sheet.py show <who>`)
- the flags: `state/standing_flags.md` · the open calls: `state/open_calls.md` · the standing orders: `state/standing_orders.md`
- the inventory: `state/inventory.json` (`python3 _tools/inventory.py list`) · the day record: `state/timeline.md`
- the last session: `sessions/_index.md` (Current line) and its brief

<!-- FILE-END · S0 · 2026-11-29 -->

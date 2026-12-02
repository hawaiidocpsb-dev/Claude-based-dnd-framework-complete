<!-- FILE-START · S0 · 2026-11-29 -->

# state/ — index

| File | What it holds | Loaded |
|------|---------------|--------|
| `scene.md` | the live scene (top block = the contract the tools read) | every boot |
| `char.md` | the party ledger | every boot |
| `sheets/sheet-<slug>.json` | each character's numbers — the one body (`_tools/sheet.py`) | the sheets of those in the scene |
| `standing_flags.md` | what is true now, one tokened line each | every boot |
| `open_calls.md` | what the story still owes, until DONE | every boot |
| `standing_orders.md` | the player's standing orders | every boot |
| `inventory.json` | where every item is — the one body (`_tools/inventory.py`) | on first touch of an item |
| `timeline.md` | the in-world day record | on a date question |
| `*_history.md` | verbatim archives | never at boot |

<!-- FILE-END · S0 · 2026-11-29 -->

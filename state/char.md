<!-- FILE-START · S0 · 2026-11-29 -->

# state/char — the party ledger (party-level authority)

**What this is.** The at-a-glance party record: roster, companions, the CURRENT block, treasury pointer, marching order, advancement, reputation. Each character's NUMBERS live in `state/sheets/sheet-<slug>.json` (`python3 _tools/sheet.py`), each character's prose in `pc/pc-<slug>.md` or `npc/npc-<slug>.md`. **Store-once:** nothing here duplicates a sheet. Per-beat notes written here during a session rotate to `state/char_history.md` at the close (`canon/session-close.md` step 6); `_tools/close_sweep.py` fails the close if this file passes its size cap.

## Roster
| PC | Player | File | Sheet |
|----|--------|------|-------|
| *(example)* Example Hero | the player | `pc/pc-example-hero.md` | `state/sheets/sheet-example-hero.json` |

## Companions / partners (DM-run)
*(none yet — name each companion the table hands to the DM, with their file and sheet; `canon/world-rules.md ## The characters and the companions` says who runs them)*

## CURRENT — S0 (the campaign has not begun)
- *(where the party is, what they carry that matters, what they are doing — three to six lines)*

## Party level / advancement
- *(the XP dial from `canon/world-rules.md`; the party's level and XP live in the sheets)*

## Marching order / formation
- *(none yet)*

## Party reputation & standing
- *(none yet)*

## Notes
- *(none yet)*

<!-- FILE-END · S0 · 2026-11-29 -->

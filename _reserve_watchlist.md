<!-- FILE-START · S0 · 2026-11-29 -->

# _reserve_watchlist — sealed terms that must not appear in player-readable files (DM-reserve)

**FIREWALL (BINDING).** The DM's eyes only. This file is the machine-readable half of **sentinel-17**: the list of names, places and coinings that exist in the build but have NOT been earned in fiction yet. `_tools/firewall_check.py` reads it and fails the commit if any of them turns up in a player-readable file outside a `[DM-RESERVE]` block.

**The discipline this enforces:** when you author content ahead of play, add its distinctive proper nouns here in the same write. When the fiction earns a term, delete its line here and add a row to `DM_GUIDE.md ## release log`. A term's presence in this file is the machine's only way to know it is still secret.

**What belongs here:** distinctive proper nouns — invented place-names, character names, faction names, coined terms. Matching is **CASE-INSENSITIVE and whole-word** (a trailing *'s* or *s* is allowed). A case-sensitive matcher once let capitalised sealed names through for sessions; a case-insensitive substring matcher fired on ordinary words that contained a short term. Whole-word, case-insensitive fixes both. A term that genuinely collides with ordinary lower-case English goes in the `[CASE-SENSITIVE]` block below and is matched exactly as written.

**What does NOT belong here:** anything generic enough to appear in ordinary prose. "The Ledger" would fire on every mention of the party ledger; "Anchor" would fire on anchor_date. Pick the distinctive form or leave it out. A checker that cries wolf gets switched off, and then it protects nothing.

**Layout:** one term per line inside the block; `#` lines are section comments (one per build: `# --- <module slug> build (<date>) - sealed until play earns each`), never terms. A longer sealed term never catches a shorter one, so list the bare surname and the bare first name too where either could be spoken alone.

## sealed terms

[WATCHLIST-START]
# --- example (delete): one block per build ---
[WATCHLIST-END]

**Case-sensitive exceptions** (add a term here only if it collides with ordinary English; it is matched exactly as written):
[CASE-SENSITIVE-START]
[CASE-SENSITIVE-END]

## released NAMES whose content is still sealed

A place or person can be NAMED in play long before it is reached; list the name here so the staged-object check stops flagging it while its file stays staged.

[NAME-RELEASED-START]
[NAME-RELEASED-END]

## reserve-side files — exempt from the scan

Files and folders that are DM-side by nature (the scan skips them). A folder ends with `/`.

[EXEMPT-START]
DM_GUIDE.md
DM_GUIDE_history.md
_reserve_watchlist.md
_antagonist_roster.md
scratch/
skills/
_tools/
_workshop/packets/
_archive/
_sources/
srd/
filestodelete/
[EXEMPT-END]

## see also
- `CLAUDE.md ## 4` sentinel-17 (the binding rule) · `canon/dm-rules.md ## spoiler discipline while BUILDING` (the practical half)
- `DM_GUIDE.md ## release log` (the audit trail when a term is released)

<!-- FILE-END · S0 · 2026-11-29 -->

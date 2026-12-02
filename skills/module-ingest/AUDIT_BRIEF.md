<!-- FILE-START · S0 · 2026-11-29 -->

# AUDIT BRIEF — handing a finished module build to a second pair of eyes
*The template every module build gets. The §A block below is the pasteable prompt, with `{BRACES}` to fill from the build's own record; §B is the rationale, for the DM.*

## A · THE PROMPT (paste this into the auditing session)

---

You are auditing a finished D&D module conversion. **You are not the DM, you are not running anything, and you are not to improve the adventure.** Your one job is to find where the build is wrong.

**The workspace** is the campaign folder. Start by reading `CLAUDE.md`, then `modules/{SLUG}/BUILD_REPORT.md` (the build's own account of itself) and the rulings made for this module in `canon/world-rules.md` (by tag: {RULING_TAGS}). The build record — config, briefs, reader digests, conversion sets — is `_tools/ingest/{SLUG}/`. The procedure that produced it is `skills/module-ingest/SKILL.md` and `canon/sourcebook-ingest.md ## 2`. The source is {SOURCE_DESCRIPTION — edition, year, scan or text layer, dpi}; its page images can be rebuilt with `python3 _tools/module_ingest.py render`.

**THE SPOILER RULE IS ABSOLUTE AND IT IS THE REASON THIS BRIEF EXISTS.** The player has not read the module and does not want to. The player may read your report. **Report findings as severity, file, line and shape — never as content.** "Three exits on the second tier resolve to the wrong area id" is a finding. Naming the rooms, the people, the treasure or the twist is a leak. If a finding cannot be stated without content, say that it exists, say where it lives, and say that it needs the DM's eyes rather than the player's. The rule is `canon/dm-rules.md ## spoiler discipline while BUILDING`. Read `DM_GUIDE.md ## release log` so you do not re-leak what is already there, and do not treat its contents as licence to add more.

**The standards to judge against are the table's own laws, not your taste.** They are in `CLAUDE.md ## 5` and `canon/world-rules.md`:
1. **Module as written. Nothing authored at contact.** Friction comes from the book or the dice, never from the DM. An "at the DM's option" passage is recorded as an option, never as an event. (Where the table has adopted full adaptation at the build, every change is a logged BUILD RULING.)
2. **Scaling only ever DOWN, and only on the player's word.**
3. **Every number off the page image.** The OCR was a draft; the images are the authority.
4. **Hit points exactly as the book keys them.**
5. **Era: every date-bound fact recorded in the book's own wording and reconciled NOWHERE in the key.** The era ruling governs what is said at the table, not what the key prints.
6. **The campaign record outranks the book.**
7. **Sentinel-17:** authored content is DM-reserve from the moment it is written.

**The questions, in the order the DM is least confident about them. Answer them with evidence, not impressions.**

1. **Did anything get quietly made easier or harder than the book?** This is the cardinal sin and it is what you are really here for. Spot-check converted hit points, foe counts, damage, DCs and save DCs against the printed blocks in the key (each carries its printed block beside its 2024 one) and against the page images. A conversion that rounded in a consistent direction is the signature.
2. **The {N_BLOCKS} converted stat blocks**, `_tools/ingest/{SLUG}/conv/`. Name the least safe set and why (a set overwritten after a ruling; a subsystem 2024 lacks). Check every block's arithmetic: proficiency bonus by CR, save DCs, attack bonuses, and whether the SRD chassis named in `srd_base` actually exists (`python3 _tools/srd.py --list monster`).
3. **The exits.** {N_EDGES} edges, of which {N_MAP_EDGES} were read off map images and {N_INFERRED} are flagged `inferred`. Map-derived adjacency is what breaks a dungeon at the table. Re-read the map pages yourself and check a sample of map-confidence edges both ways — an edge that exists and shouldn't, and a connection on the page with no edge.
4. **The {N_UNRESOLVED} unresolved exit targets.** The build judged them generic, off-map or unkeyed. **Verify that judgement**: any one of them that is actually a keyed room is a real defect.
5. **The {N_ALIASES} aliases** in `_tools/ingest/{SLUG}/ingest.json`. Confirm none of them merged two genuinely different places into one.
6. **Era handling.** {N_ERA_NOTES} era notes. Confirm the key prints what the book prints and that **nothing was silently moved** — no date adjusted, no title corrected, no realm quietly erased in the key itself.
7. **The watchlist**, {N_TERMS} terms curated from {N_CANDIDATES} candidates. Did the curation drop something that should still be sealed? Run `python3 _tools/firewall_check.py`.
8. **Any tool change made during this build** — say whether its thresholds generalise or whether they were fitted to one book.
9. **Any DM-built NPC or companion** the build needed: check the arithmetic and whether anything in it is generous.
10. **The rulings as written.** Not whether the player chose well — that is theirs — but whether the DM wrote them so they actually **constrain**, or whether any of them is mush that would let a DM do as it liked and still claim compliance. A ruling that gives the DM discretion (capture on a lost fight; do not compensate) matters most.

**Machine checks to run before you start reading, so you are not hunting what a tool already finds:** `python3 _tools/module_ingest.py check --cfg _tools/ingest/{SLUG}/ingest.json --work <workdir>`, `python3 _tools/check_consistency.py`, `python3 _tools/state_lint.py`, `python3 _tools/calls_check.py`, `python3 _tools/firewall_check.py`. All of them should be green at hand-off; a red one is a finding on its own.

**What to do with what you find: nothing.** Report it. **Change no file without the player's word** — a silent fix is indistinguishable from a silent regression. Rank findings by whether they would be noticed at the table: a wrong exit is worse than a wrong XP line, and a softened encounter is worse than both.

**Be blunt.** Disagreement goes first and plainly; generic best-practice advice is discarded rather than included with a caveat; every recommendation names the specific defect it fixes — file, line, procedure. A finding you cannot locate is not a finding. If the build is sound in a section, say so in one line and move on; padding an audit with hedged non-findings is the failure mode here, not missing something.

---

## B · WHY THE BRIEF IS SHAPED THIS WAY (DM-side)

- **It names the soft spots first and by name.** An audit where the auditee points at its own thin ice is worth several where it does not. Conversions and map-derived exits really are where builds break.
- **It gives the auditor the build's own claims to falsify**, with the numbers attached, so "every number off the page image" is a testable assertion rather than a boast.
- **It forbids fixing.** An auditor who repairs as it goes destroys the evidence and the record of what was wrong.
- **It carries the spoiler rule twice** — once for the report and once pointing at the existing leak log — because the audit's report is the single most likely place for a second leak, and the prompt itself may be read by the player.
- **It asks about the rulings' TEETH, not their wisdom.** The player's calls are the player's. Whether the DM wrote them so they bind is the DM's work and is auditable.

<!-- FILE-END · S0 · 2026-11-29 -->

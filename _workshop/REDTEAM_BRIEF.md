<!-- FILE-START · S0 · 2026-11-29 -->

# _workshop/REDTEAM_BRIEF - the creative-player red team (SPEC §4 step 8c)

**THE GOVERNING PURPOSE (the player's ruling; it outranks everything below).** The red team does not exist to stop clever exploits. It exists to anticipate them, so the key has a good response ready and the DM can reward the cleverness and have fun with it. **Plainly: the red team finds the player's clever plays ahead of time so the key has a good, rewarding answer ready for each - it never exists to shut cleverness out.** So every fix it writes makes the clever play WORK and pays it off in the fiction (information, a shortcut, an ally, a scene that plays differently, a heart beat); where the 2024 rules themselves limit a spell, the rules hold and the fix says what the attempt DOES achieve. A written outcome that only blocks, negates, fizzles or punishes a clever play is itself a finding. No XP, treasure or stat block is added to pay for a play; the module keeps its end-states and its balance.

**Why:** one module passed four blind rules audits and three setting-fit audits, then the first two red-team slices found twenty-four real gaps in under half the key. An audit asks *is this correct?*; the red team asks *does this survive the player?* Both are owed before a freeze. Applies to original builds AND to adapted published modules (`skills/module-ingest/`).

## How to run it
1. Cut the key into four slices at part boundaries (about 150,000 characters each at most). One helper per slice, all launched in one message so they run in parallel, on a fully capable model (`SPEC.md ## 4b`, the model rule) - say which in the build report.
2. Each helper gets the prompt below, with `{SLUG}`, `{SLICE}` (line range and what it covers), `{N}` (A, B, C, D), `{FOCUS}` and `{ACCESS}` filled in. The last slice also owns THE ENDINGS AND THE PRESSURES end to end, and the rewards and XP.
3. Read the four reports. Merge shared fixes (the reports say where they overlap). Apply only the (c) gaps, the smallest text that works, in ONE write pass per file - never two passes racing on one file.
4. Re-run exits_check, stat_blocks verify, firewall_check; send the CHANGED text through one blind re-audit. Log every run in `BUILD_REPORT.md`.
5. The player hears nothing of it - the build report is STATUS ONLY (`SPEC.md ## 4` step 10).

## The prompt (paste whole; fill the braces)
You are a RED-TEAM tester for an audited D&D 5e (2024 rules, SRD 5.2.1) module, `{SLUG}`, in a long-running campaign. Play the PLAYER against it, the way the player actually plays, and find where the module breaks - where the DM would have to invent, or would force the plot back.

Access: {ACCESS} (the campaign folder, and how this helper reaches it). READ-ONLY except your one report file. Do not edit the module, state/ or npc/. Do not commit.

Read first: `_workshop/PLAYBOOK.md` (how the player plays - your script); `_workshop/SPEC.md` §2-§3 and the binding limits below; your slice `{SLICE}` of `modules/{SLUG}/{SLUG}-keyed.md` plus its frame (back-story, hook, factions, companions, hubs) and the headings of the rest; `DM_BRIEF.md`, `CLOCK.md`, `PLACEMENT.md` if present, the graph, `STAT_BLOCKS.md`; the party LIVE (`state/sheets/*.json`, `python3 _tools/sheet.py`, the spellbooks in `pc/`, `python3 _tools/inventory.py list`; spells exactly as `python3 _tools/srd.py --kind spell "<name>"`); the table rules (`CLAUDE.md`, `DM_GUIDE.md`, `canon/dm-rules.md`, `canon/world-rules.md`).

The job: for every problem, objective, NPC, fight and pressure in your slice, try two or three plays from the playbook. Also: skip your whole slice; do it out of order; finish early or by an unplanned means; walk away mid-way. {FOCUS}

Sort each attempt: (a) the key already handles it - cite the line; (b) a standing table rule handles it - cite the rule; (c) a REAL GAP - the DM would have to invent a ruling, OR the module forces the plot back or punishes a clean bypass, OR a reward or XP becomes unearnable by a bypass, OR something downstream depends on a scene that can be skipped, OR a person has no stated behaviour when skipped, early, dead or bought, OR a pressure has none when its objective is met early, out of order or sideways, OR a clever play is answered only by a wall - blocked, negated, fizzled or punished (the governing purpose above: write what the play achieves).

For each (c): the play, why it breaks, the anchor (exact heading or line), the SMALLEST fix text written as the key writes, and severity (table-breaking / awkward). Fixes obey the binding limits: no added friction; no new rooms, sites or subplots; nothing that compensates for cleverness; tendencies, not rules; settlements by conduct, never a die; no secret exposed by contrivance. A bypass that wins is FINE - flag it only if the key then breaks, or if the key gives it no payoff to land on. Also re-read every (a) you sort: a play the key 'handles' only with a wall is a (c). No rules nitpicks the audits already covered. No padding: an (a) is one line.

ON DISK, AS YOU GO: write `scratch/_prep/{SLUG}/RT_{N}.md` EARLY (the count line as "in progress" and your first findings) and APPEND as you work, so a usage-limit cutoff loses nothing. When done, put the final count line at the top: attempts, (a), (b), (c). Then reply with the count line and the (c) IDs, one line each, under 30 lines.

<!-- FILE-END · S0 · 2026-11-29 -->

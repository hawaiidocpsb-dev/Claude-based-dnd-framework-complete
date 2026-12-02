<!-- FILE-START · S0 · 2026-11-29 -->
# Ingesting a new book — the procedure of record

*Two pipelines: ADVENTURE (a module to be played) and SOURCEBOOK (reference to be drawn on). The framework never ships any book: the owner buys the PDF, and everything below happens inside the owner's own campaign folder, under the firewall, and never leaves it.*

## 0 · What the owner does
Buy the PDF and drop it in `_sources/pdf/` (git-ignored), or anywhere, saying where. Nothing else.

## 1 · Extract and verify (both pipelines)
- Extract the text into `_<slug>_text.md` — inside the module's folder for an adventure, under `_sources/text/` for a sourcebook. **Page numbers are kept** (`[[b.N]] *(PDF page M)*` markers) so every later line can cite `b.<page>`.
- Check the extraction against the PDF page count; note any pages that came out empty (scanned art pages) and render those instead.
- **Read every page.** Not a skim: the build report records "every line read", and that is what makes the key trustworthy.
- Register the archive in `_sources/books.json` so `_tools/lore.py` can serve it by section, page or text. Archives are never loaded whole.

## 2 · ADVENTURE pipeline (a module we will play)
The tool is `_tools/module_ingest.py` and the procedure `skills/module-ingest/SKILL.md`. Output lives in its own folder, `modules/<slug>/`:
- **`<slug>-keyed.md`** — the DM key and sole authority in play. Every keyed area as a node with the book's own numbers, the read-aloud verbatim, an EXITS block, the treasure as written, and the conversions (older-edition statistics → 2024 SRD) each labelled as a conversion. Module-as-written; nothing authored at contact.
- **`<slug>.yaml`** — the machine index of areas, encounters, NPCs, items.
- **`<slug>-graph.json`** — the areas as nodes, the exits as edges: the EXITS authority from the first session.
- **`DM_BRIEF.md`** — the module's instructions to the DM, indexed by when they fire, plus its timetables, era notes and open table questions; read at every session-open while the module runs.
- **`BUILD_REPORT.md`** — DM-side: counts, the scaling summary against this party's real strength, and the open questions the book leaves (never silently resolved). The player hears only that the build is ready.
- **`watchlist_terms.txt` → `_reserve_watchlist.md`** — every spoiler term (villain names, item names, secret places) sealed before play, released only by earned play with a row in `DM_GUIDE.md ## release log`.
- **`_art/<slug>/INDEX.md`** — maps and plates cut from the page images; DM-side and player-safe kept apart; each plate gets a depicts line and a moment-in-play trigger.
- **Scaling** — the 2024 encounter budget for THIS party, looked up rather than guessed, with every hot spot named and fixed only by fewer foes, lower hit points, or an ally the module itself provides. Scaling only ever scales DOWN.

## 3 · SOURCEBOOK pipeline (reference we draw on)
A sourcebook is not keyed like an adventure; it is **broken into the graph** so the right paragraph surfaces when play touches it. Output:
- **`canon/setting-gazetteer.md`** (or one gazetteer per region) — the book's regional spine: geography, roads, travel times, seasons, law, coin, heraldry, holidays, plus a `## places index` and an `## era` section.
- **`locations/<region>/location-<place>.md`** — one file per place the company can reach, each with its Data block (id, kind, visit_status, relationships), an Overview the party could learn, and a `## DM Reserve` for what it could not. Existing files are **amended, never overwritten** — play history wins over print.
- **`npc/npc-<name>.md`** — only for people the company can plausibly meet, with `party_knows` separated from reserve. The rest stay as lines in the gazetteer until they matter.
- **`factions/`** — the institutions, each with what they want and who speaks for them.
- **`canon/world-rules.md` / `canon/lexicon.md`** — any rule or coined term the book settles (prices, titles, the law on adventuring) goes in as a dated line with its page cite.
- **`_reserve_watchlist.md`** — sourcebooks carry secrets too. Anything the company has not earned is sealed on the same terms as a module's.
- **Then `python3 _tools/graph_extract.py`**, `state_lint.py`, `check_consistency.py`, `firewall_check.py`, and a commit — so the new nodes are in the graph and nothing broke.

## 4 · What it costs and what it buys
A sourcebook of sixty-odd pages is a session's worth of work off-table, mostly reading. What it buys in play: a named innkeeper instead of "an innkeeper", real travel times, real prices, the right title for the right noble, and the DM not inventing a kingdom that already exists on paper. **It never overrides what the company has already lived** — the campaign record is senior to any book.

## 5 · The one rule that outranks the rest
**Module and book as written; friction from the book or the dice, never invented.** Ingestion adds authority, not licence.

## 6 · What the runs taught (binding on the next)

**Extraction**
- **Plain `pdftotext` drops characters from old fonts** (curly quotes, apostrophes and dashes mapped to codes with no Unicode name: "It's" comes out "Its"). Use an extractor that restores them and marks headings from font size, so the lookup can cut the book by section. A two-column page with sidebars straddling the gutter needs column-aware ordering.
- **A storefront watermark is an adversary, not a nuisance.** A per-page purchase stamp can add a line of text and a one-pixel image to every page, which defeats both naive probes at once — a pure scan reads as having a text layer and the OCR stage writes watermark-only pages. A build that looks successful and contains nothing is the worst failure mode there is. Measure characters PER PAGE (median across the whole book, not the sparse front pages) and count only page-sized images; fall back to OCR page by page.
- **Render at 300 dpi even for a low-resolution scan.** The resample OCRs better than the native raster.
- **The text-masker for illustrations assumes a monochrome line drawing, and must say so.** On a full-page colour plate a darkness threshold keeps almost nothing and the painting is whitened to a ghost. Guard it by measurement and refuse the mask where it does not apply; check every crop on a contact sheet.

**Readers and the merge**
- **Readers are subagents working from one brief, each writing a structured digest.** Give each reader 10–22 pages. **Readers and converters write incrementally** — a valid file after each major section — because a rate-limit cut-off once killed two full reader passes before anything hit disk.
- **The brief carries an ID PLAN** (site ids, area-id shape, the NPC-id rule, creature-name normalisation, and the ids at each reader's boundary). With it, six readers merged with zero aliases; without it, the merge was the one problem seen. **Never seed the ID PLAN with a heading word you have not read** — one listed "name" turned out to be a creature kind, two readers followed it faithfully and the merge rewrote the id.
- **A dedicated map reader pays for itself.** One found a keyed area the running text never prints, and read a printed cross-section that settled which tier of a site sat above which.
- **An id lives in a trigger too.** An alias pass that rewrites areas and exits but not `on-arrival-at:<id>` leaves an arrival rule pointing at a dead id. Anywhere an id is stored, the alias pass must reach.
- **Edition and ID plan are config, not hand edits**, so the brief is regenerable from `ingest.json`. An older-edition book needs its own reading guide (descending AC, THAC0, HD, percentage magic resistance) and its own conversion brief; a subsystem 2024 lacks (psionics, say) needs a ruling before conversion, not during it.
- **Some books split every fight in two** (a keyed area plus a separate tactical-encounter spread). Give the tactical half its own id and let the area list it.
- **The player's conversion limits go into the conversion brief as named choices** (which stat-block chassis not to use, and why), then a grep after conversion checks every block for what was forbidden.

**Era and setting**
- **A book set in another year is split by era, fact by fact.** The book whose present matches the campaign's is the period authority; a later book gives only what is timeless (land, landmarks, customs, old history). Its people and later events are sealed as future history. A long gap produces a long list of era notes — the era question goes to the player first.
- **A place only the later book describes gets no file** until play approaches it — unless the period book names it in its text or on its maps. It is one line in the gazetteer's places index, marked unconfirmed.
- **Two books on one region make one gazetteer**, cited line by line — not one per book.
- **Readers seal as they read.** Every reader lists the distinctive names of secret and future material; each candidate is checked against every player-readable file before it goes on the watchlist (a name already used openly in play is not sealed).
- **Older-edition statlines stay out of player-readable lines**; the files point to the page.

**Housekeeping**
- **An agent bridge may refuse a very large commit.** Split a large tarball into parts, commit, rejoin and verify the hash; a tracked file that cannot be overwritten without delete permission is rewritten byte-safe.
- **Art-to-node links made by hand after compose are lost on a recompose** — record them in the ingest folder so they can be reapplied.

<!-- FILE-END · S0 · 2026-11-29 -->

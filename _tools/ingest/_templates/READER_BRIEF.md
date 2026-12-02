<!-- FILE-START · S0 · 2026-11-29 -->

# READER BRIEF — *{{title}}* ({{source}}) → a structured digest

You are one of several readers breaking a purchased D&D adventure module into structured data for a long-running campaign ({{setting}}). Your job is **careful reading of scanned pages and faithful extraction**. You write nothing into the campaign itself; the DM composes the campaign's key from all the digests.

## What you are given
- **Page images:** `{{work}}/pages/page-NNN.png` — NNN is the **PDF page** (001–NNN). The book's own printed page number is **PDF page − {{page_offset}}**. Cite everything by **book page: `b.12`**. (A scanned PDF has no text layer; the OCR is all there is.)
- **OCR text:** `{{work}}/ocr/page-NNN.txt` — the OCR (or text-layer) output for the same page. It is good but not trustworthy on numbers, names, italics, tables and stat blocks.
- **Read the book's table of contents first** so you know where your pages sit.

## The campaign (context you must hold)
{{campaign_context}}

## How to read — BINDING
1. **Open every page image in your range with the Read tool.** Not a skim: every number in a stat block, every treasure value, every DC, every room dimension is read off the page image and checked against the OCR. The campaign's rule is "every line read" and the DM will trust your numbers in play.
2. For each page, write a **cleaned page text** to `{{work}}/clean/page-NNN.md`: start from the OCR file, fix its errors (names, numbers, l/1 and O/0 swaps, broken italics, fused or split words, mangled tables), rejoin words hyphenated across lines, put every printed heading on its own line as a markdown heading (`##` chapter, `###` section, `####` sub-section, `#####` keyed area / encounter title), keep boxed read-aloud text as a blockquote (`> `), and keep stat blocks as fenced text blocks (```text … ```) with their exact printed lines. Drop the decorative running heads/footers and the page number. Keep everything else, in reading order (column one then column two; a sidebar goes where it sits). **Do not summarize — this file is the archive of the page.** A page that is only art or a map gets a one-line description in italics instead of text (e.g. `*[Full-page map: the city, overview. No text.]*`).
3. Then write **ONE digest JSON** for your whole range (schema below) to `{{work}}/digests/digest-R<N>.json`. **Write it incrementally (a standing rule): a valid JSON file after each major section — sites/areas, then encounters/npcs/creatures, then the rest — overwriting each time**, so a cut-off (a rate limit, a timeout) leaves a usable partial file. Two full reader passes were once lost before a single digest hit disk.
4. You may open pages outside your range to resolve a cross-reference (an area that continues onto the next reader's page; a stat block printed elsewhere), but your digest covers your assignment. If an area or encounter straddles the boundary into your range, include the part on your pages and say so in `notes`.

## The rules of extraction (binding)
1. **Never invent.** Every fact comes from the page and carries a cite (`b.N`). No setting knowledge from memory. If the book does not say, leave the field null.
2. **Numbers off the page image**, never off the OCR alone. When the image and OCR disagree, the image wins; note the correction in the cleaned page text silently (just write the right value).
3. **Mechanics as printed ({{edition}}), not converted.** Record every stat block verbatim into `stats_3e` (the field is named for the first book through this tool; it holds the **{{edition}}** block exactly as printed, as a single string with the printed lines). Suggest a 2024 SRD analog by name in `srd_2024_analog` only when the creature is an ordinary monster with the same name in the 5e SRD (goblin, ogre, hill giant, red dragon…); otherwise null. The DM converts.
4. **Read-aloud text is copied verbatim** (the boxed/italic text the DM is meant to read to players). Everything else is condensed but **complete on mechanics** — dimensions, light, doors, locks, DCs, traps, treasure counts and values, spell lists, tactics, timing, what happens if the PCs do X.
5. **DM instructions are their own category.** Anything that tells the DM *how to run* — pacing, options, "if the PCs do X", timelines, adventure paths, scaling, what to do if a plan fails, what NPCs know, background the players don't know — goes into `dm_instructions` with its cite. The DM must re-read these every session; be complete.
6. **Exits and adjacency are the most valuable thing you record.** For every keyed area (numbered, lettered or titled place the party can stand in) list every way in and out: door (type, locked?, DC), passage, stairs, secret door (DC), gate, portal, tunnel, and which area it leads to. If the map shows a connection the text doesn't mention, record it with `"confidence": "map"`; text-stated with `"confidence": "text"`; your inference with `"confidence": "inferred"`.
7. **Art.** For every illustration, map, diagram, handout or drawn plan on a page, record its bounding box as **fractions of the page image** `[x0, y0, x1, y1]` (0.0 = left/top edge, 1.0 = right/bottom edge), estimated from what the Read tool shows you (the tool tells you the display scale; fractions avoid the arithmetic). Be generous by ~1% on each side. **Not art:** the decorative knotwork page borders, running heads, drop capitals, the page number cartouche. A full-page map is `[0.0, 0.0, 1.0, 1.0]`. For each, say what it depicts, whether showing it to the players would spoil anything (`spoiler: "none" | "mild" | "hard"` and why), and the moment in play the DM should show it (`trigger`).
8. **Sealed terms.** List the distinctive proper nouns the players must not meet before play earns them: villains, secret places, hidden items, twists, the names of things in later chapters. NOT the setting's public names (the realm, its capital, its rulers, its gods, its well-known orders - whatever any traveller there would know) and not ordinary words.
9. **Concise where it can be, complete where it must be.** The cleaned page files hold the full text; the digest is the structured index the DM will run from. A keyed area's `description` may be 1–8 sentences; it must not omit a mechanic.

## Output
Write the cleaned page files and ONE JSON file (valid JSON, UTF-8) at the path in your assignment. Then reply with ONLY: the digest path, the list of cleaned page files written, and counts (sections / sites / areas / encounters / npcs / creatures / items / tables / dm_instructions / art / sealed_terms). **Do not paste digest content into your reply.**

```json
{
  "reader": "R1",
  "pdf_pages_read": [1, 2, 3],
  "sections": [
    {"heading": "as printed", "level": 2, "book_page": 3, "kind": "chapter|section|subsection|sidebar|appendix|table|map-page|art-page",
     "summary": "1–3 sentences, DM-facing, cited"}
  ],
  "sites": [
    {"id": "slug", "name": "as printed", "kind": "town|village|road|wilderness|mountain|cave|dungeon|city|district|building|demiplane|plane|other",
     "parent": "site id or null", "book_pages": [11, 12], "campaign_id": null,
     "public": "what a traveller could know, 1–4 sentences, cited",
     "dm": "what the DM knows that the players do not, cited",
     "maps": [{"pdf_page": 40, "label": "as printed"}]}
  ],
  "areas": [
    {"id": "site-slug/key", "site": "site id", "key": "the book's number/letter/heading for the area", "name": "as printed",
     "book_page": 36, "map_pdf_page": 37,
     "read_aloud": "verbatim boxed text or null",
     "description": "DM text condensed, complete on mechanics, cited",
     "dimensions_light": "e.g. 30 ft. by 40 ft., 10-ft. ceiling, dark",
     "exits": [{"to": "area id or name", "how": "door|double door|secret door|passage|stairs|ladder|shaft|gate|portal|tunnel|opening|bridge|water", "direction": "N|NE|E|…|up|down|null",
                "locked": false, "dc": null, "note": "…", "confidence": "text|map|inferred"}],
     "creatures": [{"name": "…", "count": "…", "stats_where": "b.N or 'appendix' or 'MM'"}],
     "npcs": ["npc id"],
     "treasure": [{"item": "…", "qty": 1, "value_gp": null, "where": "…", "note": "…"}],
     "traps_hazards": [{"name": "…", "mechanics": "…", "cite": "b.N"}],
     "events": "what happens here and when, cited",
     "dm_options": "choices the book gives the DM here, cited",
     "el_or_cr": "the printed Encounter Level or null",
     "cites": ["b.36"]}
  ],
  "encounters": [
    {"id": "slug", "name": "as printed", "book_page": 9, "where": "site or area id", "kind": "set|random|scripted|social|hazard|chase|siege",
     "trigger": "when/how it starts", "creatures": [{"name": "…", "count": "…", "stats_where": "…"}], "npcs": [],
     "tactics": "…", "development": "what happens after / on outcomes", "nonviolent_paths": "any the book gives, or null",
     "el": null, "cites": []}
  ],
  "npcs": [
    {"id": "slug", "name": "as printed", "aliases": [], "role": "…", "where": "site/area id", "campaign_id": null,
     "line_3e": "e.g. CG female human Wiz12/Ftr8", "stats_3e": "verbatim stat block or null", "book_page": 11,
     "wants": "…", "knows": "…", "secret": "…", "voice": "any printed spoken lines, verbatim", "relations": [{"to": "npc id", "how": "…"}],
     "cites": []}
  ],
  "creatures": [
    {"name": "as printed", "book_page": 86, "stats_3e": "verbatim", "srd_2024_analog": null, "used_at": ["area ids"], "notes": "…"}
  ],
  "items": [
    {"name": "…", "kind": "weapon|armor|wondrous|potion|scroll|wand|rod|ring|staff|gem|art|coin|mundane|other", "magic": true,
     "where": "area/npc id", "value_gp": null, "description": "…", "book_page": 93}
  ],
  "tables": [
    {"name": "as printed", "book_page": 63, "die": "d%", "rows": [{"roll": "01-05", "result": "…"}]}
  ],
  "rules_new": [{"name": "…", "kind": "spell|feat|template|race|domain|mechanic|pantheon", "book_page": 93, "summary": "…"}],
  "dm_instructions": [{"topic": "…", "text": "complete, cited", "book_page": 4, "when": "session-start|on-arrival-at:<site>|on-event:<…>|always"}],
  "timeline": [{"when": "…", "event": "…", "book_page": 30}],
  "era_notes": [{"text": "a date-bound fact the DM must reconcile with the campaign's present year", "book_page": 3}],
  "art": [
    {"pdf_page": 12, "bbox": [0.05, 0.10, 0.50, 0.45], "kind": "illustration|map|diagram|handout|plan|cover",
     "depicts": "…", "spoiler": "none|mild|hard", "why": "…", "trigger": "the moment in play to show it, or 'never'", "caption": "printed caption or null"}
  ],
  "sealed_terms": [{"term": "…", "why": "…", "book_page": 30}],
  "campaign_conflicts": [{"campaign_says": "…", "book_says": "…", "book_page": 11}],
  "notes": "extraction damage, ambiguities, pages that were images, anything straddling the boundary"
}
```
Empty arrays are fine. Omit nothing from your range that a DM running this module would need to find again.

<!-- FILE-END · S0 · 2026-11-29 -->

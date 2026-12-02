<!-- FILE-START · S0 · 2026-11-29 -->

# Example Hero
*Human Wizard 1 · played by the player · EXAMPLE — replace with your own character (copy `pc/_pctemplate.md`)*

## Data
*Structured record for the object graph. See `../_schema.md`. The prose below is the human source of truth; this block mirrors its key facts.*

```json
{
  "id": "pc:example-hero",
  "name": "Example Hero",
  "kind": "pc",
  "type": ["player-character"],
  "player": "the player",
  "species": "Human",
  "class": [ { "class": "Wizard", "subclass": null, "level": 1 } ],
  "status": "active",
  "last_confirmed": "S0",
  "tags": ["example"],
  "dm_reserve": false,
  "relationships": [],
  "file": "pc-example-hero.md"
}
```

## Sheet

<!-- SHEET-NUMBERS-START (rendered by _tools/sheet.py from state/sheets/ — do not hand-edit) -->

**Example Hero** · Wizard 1 · Human
**HP** 8/8 (hit dice 1d6, 1 left) · **AC** 12 (no armour, Dex) · **Speed** 30 · **Initiative** +2 · **Prof** +2
**STR** 8 **DEX** 14 **CON** 14 **INT** 16 **WIS** 12 **CHA** 10
**Saves** STR -1 DEX +2 CON +2 INT +5 WIS +3 CHA +0 — proficient: Int, Wis
**Skills** Arcana +5, Investigation +5 · passive Perception 11
**XP** 0 (next level at 300)
**Spellcasting** (INT) DC 13, +5 to hit · **slots LEFT 2 of 2** · prepared: 
  - prepared now (4): Mage Armor, Magic Missile, Shield, Sleep
  - cantrips: Fire Bolt, Light, Mage Hand
  - free rituals: Detect Magic, Find Familiar
**Resources** Arcane Recovery 1/1 (long)
**Attacks** Dagger +4, 1d4+2 piercing — finesse, light, thrown 20/60
**Attuned (0 of 3)** 
*As of S0 (example). Edit with `_tools/sheet.py`; never by hand.*

<!-- SHEET-NUMBERS-END -->
*The numbers are rendered below from `state/sheets/sheet-example-hero.json` by `python3 _tools/sheet.py render example-hero`; never hand-edit the block.*

## Equipment & Wealth
*Carried gear and attuned items live in the inventory (`python3 _tools/inventory.py list`).*

## Background & Personality
*(origin, background, bond / ideal / flaw, manner)*

## Voice
*(how they sound when quoted in recap; the player drives live speech)*

## Relationships
*(none yet)*

## Notes
*(none yet)*

<!-- FILE-END · S0 · 2026-11-29 -->
